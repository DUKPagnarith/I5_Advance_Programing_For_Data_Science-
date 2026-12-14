---
pipeline_tag: text-to-speech
tags:
  - khmer
  - speech-generation
  - spark-tts
---

# Khmer Spark-TTS fine-tuned checkpoint

This repository contains a fine-tuned Spark-TTS checkpoint and its tokenizer for generating speech from Khmer text. It was prepared for local CPU inference using the Docker app in the accompanying GitHub repository.

The checkpoint includes the fine-tuned language model, configuration, and tokenizer. The Spark-TTS BiCodec audio decoder is downloaded separately by the Docker app from `unsloth/Spark-TTS-0.5B`.

## Local inference

See the deployment instructions in the [GitHub Docker folder](https://github.com/DUKPagnarith/I5_Advance_Programing_For_Data_Science-/tree/codex/khmer-sparktts-docker/Docker). The app was smoke-checked on an Apple M4 MacBook Air with 16 GB RAM and produced 16 kHz mono WAV audio.

This model card does not make claims about benchmark quality or general-purpose Khmer coverage. Add the applicable license and evaluation details before making the repository public.
