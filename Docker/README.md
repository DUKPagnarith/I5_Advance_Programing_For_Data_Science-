# Khmer Spark-TTS in Docker

This runs the fine-tuned Khmer Spark-TTS checkpoint in a local browser app. Training stays in the Colab notebook; the container performs inference on your Mac's CPU.

## What is already here

`khmer_sparktts_final/` is the checkpoint copied from Google Drive. It contains the model weights, configuration, and tokenizer. Keep that folder in place; Compose mounts it into the container as read-only.

The fine-tuned checkpoint is published at [rith2005/khmer-sparktts](https://huggingface.co/rith2005/khmer-sparktts). From this directory, download it with:

```bash
hf download rith2005/khmer-sparktts --local-dir khmer_sparktts_final
```

On the first start, the app downloads the Spark-TTS configuration and BiCodec decoder weights from Hugging Face into `.model-cache/`. The base language model and Wav2Vec model are not downloaded because the fine-tuned checkpoint provides the language model and this text-to-audio path only needs the decoder.

## Start the app

Open Terminal and run:

```bash
cd /Users/dukpagnarith/Documents/I5_ADP/Docker
docker compose up --build
```

The first build installs the Python packages and can take a few minutes. The first app start also downloads the audio decoder. Watch the terminal until it says `Models loaded`; then open [http://localhost:7860](http://localhost:7860).

Enter a short Khmer sentence, leave **Maximum audio tokens** at 512, and click **Generate speech**. Generated WAV files are saved in `Docker/outputs/`.

Stop the app with `Control+C`, or run `docker compose down` in another Terminal window. The checkpoint, downloaded decoder cache, and generated WAV files remain on the Mac.

## Logs and common fixes

Follow app logs with:

```bash
docker compose logs -f app
```

- If Docker says a checkpoint file is missing, confirm the model folder contains its config and tokenizer, plus either `model.safetensors` or `model.safetensors.index.json` with all referenced weight shards.
- If the first decoder download fails, check the internet connection and run `docker compose up` again; Hugging Face resumes cached downloads.
- If generation fails to produce audio, try a shorter Khmer phrase and leave the token limit at 512.

If Hugging Face requests a token, create a local `Docker/.env` file with `HF_TOKEN=your_token`. Do not commit or share that file.
