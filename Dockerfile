FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    EASYOCR_MODULE_PATH=/opt/easyocr

RUN apt-get update \
    && apt-get install -y --no-install-recommends libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1000 ocr \
    && mkdir -p /opt/easyocr \
    && chown ocr /opt/easyocr

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py extract.py images.py ocr.py ./
COPY templates/ templates/
COPY static/ static/

USER ocr
RUN python -c "from ocr import LANGUAGES, get_reader; [get_reader(mode) for mode in LANGUAGES]"

EXPOSE 7860
CMD ["gunicorn", "--bind", "0.0.0.0:7860", "--workers", "1", "--threads", "2", "--timeout", "120", "app:app"]
