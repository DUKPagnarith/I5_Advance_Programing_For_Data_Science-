"""Local Gradio app for the Khmer Spark-TTS fine-tuned checkpoint."""

from __future__ import annotations

import os
import re
import uuid
from pathlib import Path

import gradio as gr
import numpy as np
import soundfile as sf
import torch
from huggingface_hub import snapshot_download
from omegaconf import OmegaConf
from transformers import AutoModelForCausalLM, AutoTokenizer

from sparktts.models.bicodec import BiCodec


CHECKPOINT_DIR = Path(os.getenv("CHECKPOINT_DIR", "/models/khmer_sparktts_final"))
BASE_MODEL_DIR = Path(os.getenv("BASE_MODEL_DIR", "/model-cache/Spark-TTS-0.5B"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "/outputs"))
BASE_MODEL_ID = os.getenv("BASE_MODEL_ID", "unsloth/Spark-TTS-0.5B")
HF_TOKEN = os.getenv("HF_TOKEN") or None
TORCH_THREADS = int(os.getenv("TORCH_NUM_THREADS", "4"))
DEVICE = torch.device("cpu")
EXPECTED_GLOBAL_TOKENS = 32
MAX_GENERATION_ATTEMPTS = 5

torch.set_num_threads(TORCH_THREADS)
torch.set_num_interop_threads(1)


def check_checkpoint() -> None:
    """Give a clear error if the fine-tuned folder is not mounted correctly."""
    required_files = [
        CHECKPOINT_DIR / "config.json",
        CHECKPOINT_DIR / "tokenizer.json",
    ]
    missing_files = [path.name for path in required_files if not path.is_file()]
    has_single_weights = (CHECKPOINT_DIR / "model.safetensors").is_file()
    has_sharded_weights = (CHECKPOINT_DIR / "model.safetensors.index.json").is_file()
    if not has_single_weights and not has_sharded_weights:
        missing_files.append("model.safetensors or model.safetensors.index.json")
    if missing_files:
        missing = ", ".join(missing_files)
        raise FileNotFoundError(
            f"Checkpoint files are missing from {CHECKPOINT_DIR}: {missing}. "
            "Check that Docker mounts Docker/khmer_sparktts_final."
        )


def ensure_bicodec_files() -> Path:
    """Download only the audio decoder assets, not the base language model."""
    required_files = [
        BASE_MODEL_DIR / "config.yaml",
        BASE_MODEL_DIR / "BiCodec" / "config.yaml",
        BASE_MODEL_DIR / "BiCodec" / "model.safetensors",
    ]
    if all(path.is_file() for path in required_files):
        return BASE_MODEL_DIR

    print(
        f"Downloading the Spark-TTS BiCodec decoder to {BASE_MODEL_DIR}...",
        flush=True,
    )
    snapshot_download(
        repo_id=BASE_MODEL_ID,
        local_dir=BASE_MODEL_DIR,
        allow_patterns=["config.yaml", "BiCodec/**"],
        token=HF_TOKEN,
    )

    missing_files = [path for path in required_files if not path.is_file()]
    if missing_files:
        missing = ", ".join(str(path) for path in missing_files)
        raise FileNotFoundError(
            f"The model repository did not provide the expected decoder files: {missing}"
        )
    return BASE_MODEL_DIR


def load_models():
    """Load the fine-tuned language model and the audio decoder once."""
    check_checkpoint()
    base_model_dir = ensure_bicodec_files()

    print(f"Loading the fine-tuned model from {CHECKPOINT_DIR}...", flush=True)
    tokenizer = AutoTokenizer.from_pretrained(
        CHECKPOINT_DIR,
        local_files_only=True,
    )
    model = AutoModelForCausalLM.from_pretrained(
        CHECKPOINT_DIR,
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True,
        local_files_only=True,
    )
    model.to(DEVICE)
    model.eval()

    print("Loading the Spark-TTS BiCodec decoder...", flush=True)
    codec = BiCodec.load_from_checkpoint(base_model_dir / "BiCodec").to(DEVICE)
    codec.eval()
    config = OmegaConf.load(base_model_dir / "config.yaml")
    sample_rate = int(config["sample_rate"])

    print(f"Models loaded on {DEVICE}; audio sample rate is {sample_rate} Hz.", flush=True)
    return model, tokenizer, codec, sample_rate


MODEL, TOKENIZER, CODEC, SAMPLE_RATE = load_models()


def generate_audio(text: str, max_new_tokens: int) -> str:
    """Generate a WAV file from Khmer text and return its local path."""
    cleaned_text = (text or "").strip()
    if not cleaned_text:
        raise gr.Error("Enter some Khmer text first.")

    prompt = (
        "<|task_tts|>"
        "<|start_content|>"
        f"{cleaned_text}"
        "<|end_content|>"
        "<|start_global_token|>"
    )
    model_inputs = TOKENIZER([prompt], return_tensors="pt").to(DEVICE)
    pad_token_id = TOKENIZER.pad_token_id
    if pad_token_id is None:
        pad_token_id = TOKENIZER.eos_token_id

    last_global_count = 0
    last_semantic_count = 0

    for attempt in range(1, MAX_GENERATION_ATTEMPTS + 1):
        print(
            f"Generating audio tokens (attempt {attempt}/{MAX_GENERATION_ATTEMPTS})...",
            flush=True,
        )
        with torch.inference_mode():
            generated_ids = MODEL.generate(
                **model_inputs,
                max_new_tokens=int(max_new_tokens),
                do_sample=True,
                temperature=0.8,
                top_k=50,
                top_p=1.0,
                eos_token_id=TOKENIZER.eos_token_id,
                pad_token_id=pad_token_id,
            )

        new_ids = generated_ids[0, model_inputs.input_ids.shape[1] :]
        generated_text = TOKENIZER.decode(new_ids, skip_special_tokens=False)
        global_ids = [
            int(token_id)
            for token_id in re.findall(r"<\|bicodec_global_(\d+)\|>", generated_text)
        ]
        semantic_ids = [
            int(token_id)
            for token_id in re.findall(r"<\|bicodec_semantic_(\d+)\|>", generated_text)
        ]
        last_global_count = len(global_ids)
        last_semantic_count = len(semantic_ids)

        if len(global_ids) != EXPECTED_GLOBAL_TOKENS or not semantic_ids:
            continue

        # BiCodec expects global tokens shaped as (batch, 1, token_count).
        global_tensor = torch.tensor(global_ids, dtype=torch.long).reshape(1, 1, -1)
        semantic_tensor = torch.tensor(semantic_ids, dtype=torch.long).unsqueeze(0)
        with torch.inference_mode():
            waveform = CODEC.detokenize(semantic_tensor, global_tensor)

        waveform = waveform.detach().squeeze().to(torch.float32).cpu().numpy()
        waveform = np.nan_to_num(waveform)
        if waveform.size == 0:
            raise gr.Error("The model returned an empty audio signal. Try a shorter phrase.")

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        output_path = OUTPUT_DIR / f"khmer_speech_{uuid.uuid4().hex[:12]}.wav"
        sf.write(output_path, waveform, SAMPLE_RATE, subtype="PCM_16")
        return str(output_path)

    raise gr.Error(
        "The model did not return a usable token sequence after "
        f"{MAX_GENERATION_ATTEMPTS} attempts "
        f"(global tokens: {last_global_count}, semantic tokens: {last_semantic_count}). "
        "Try a shorter phrase."
    )


with gr.Blocks(title="Khmer Spark-TTS") as demo:
    gr.Markdown(
        "# Khmer Spark-TTS\n"
        "Enter Khmer text and generate speech with your fine-tuned model. "
        "The first launch downloads the audio decoder files."
    )
    text_input = gr.Textbox(
        label="Khmer text",
        placeholder="Type a short Khmer sentence…",
        lines=3,
    )
    max_new_tokens = gr.Slider(
        minimum=128,
        maximum=2048,
        value=512,
        step=128,
        label="Maximum audio tokens",
    )
    generate_button = gr.Button("Generate speech", variant="primary")
    audio_output = gr.Audio(label="Generated speech", type="filepath")

    generate_button.click(
        fn=generate_audio,
        inputs=[text_input, max_new_tokens],
        outputs=audio_output,
        concurrency_limit=1,
    )


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    demo.queue(default_concurrency_limit=1).launch(
        server_name="0.0.0.0",
        server_port=7860,
        allowed_paths=[str(OUTPUT_DIR)],
        show_error=True,
    )
