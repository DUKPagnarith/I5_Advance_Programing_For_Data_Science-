---
pipeline_tag: text-to-speech
tags:
  - khmer
  - speech-generation
  - spark-tts
---

# Khmer Spark-TTS fine-tuned checkpoint

This is a fine-tuned Spark-TTS model for generating speech from Khmer text. It was prepared for local CPU inference using the Docker app in the accompanying GitHub repository.

This repository currently contains model information only. The fine-tuned checkpoint weights and tokenizer files have not been uploaded yet; they will be added separately. After those files are available, download them with:

```bash
hf download rith2005/khmer-sparktts --local-dir khmer_sparktts_final
```

The Docker app downloads the Spark-TTS BiCodec audio decoder separately from `unsloth/Spark-TTS-0.5B`.

## Local inference

See the deployment instructions in the [GitHub Docker folder](https://github.com/DUKPagnarith/I5_Advance_Programing_For_Data_Science-/tree/codex/khmer-sparktts-docker/Docker). The app was smoke-checked on an Apple M4 MacBook Air with 16 GB RAM and produced 16 kHz mono WAV audio.

This model card does not make claims about benchmark quality or general-purpose Khmer coverage. Evaluation details can be added as they become available.
