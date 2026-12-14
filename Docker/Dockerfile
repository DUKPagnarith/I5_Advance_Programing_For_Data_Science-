FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HOME=/model-cache/huggingface \
    PYTHONPATH=/opt/Spark-TTS

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates git libgomp1 libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN python -m pip install --no-cache-dir --timeout 120 --retries 10 -r /app/requirements.txt
# Gradio 5.18's schema helper is incompatible with newer Pydantic JSON schemas.
RUN python -m pip install --no-cache-dir --timeout 120 --retries 10 "pydantic==2.10.6"

# Use the same Spark-TTS source revision referenced by the training notebook.
ARG SPARK_TTS_COMMIT=2f1ea9082400547242641f5271b6f941c9f439d1
RUN git init /opt/Spark-TTS \
    && git -C /opt/Spark-TTS remote add origin https://github.com/SparkAudio/Spark-TTS.git \
    && git -C /opt/Spark-TTS fetch --depth=1 origin "${SPARK_TTS_COMMIT}" \
    && git -C /opt/Spark-TTS checkout --detach FETCH_HEAD \
    && rm -rf /opt/Spark-TTS/.git

COPY app.py /app/app.py

EXPOSE 7860

CMD ["python", "/app/app.py"]
