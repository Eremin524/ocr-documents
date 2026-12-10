from flask import Flask, jsonify, render_template, request

from extract import LABELS, extract_entities
from images import prepare_image
from ocr import LANGUAGES, recognize_text

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024


@app.get("/")
def index():
    return render_template("index.html", labels=LABELS, languages=LANGUAGES)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/recognize")
def recognize():
    image = request.files.get("image")
    mode = request.form.get("mode", "ru_en")
    if mode not in LANGUAGES:
        return jsonify(error="Выберите доступный язык."), 400
    if not image or not image.filename:
        return jsonify(error="Выберите изображение."), 400
    try:
        prepared = prepare_image(image.read())
    except ValueError as error:
        return jsonify(error=str(error)), 400
    try:
        text = recognize_text(prepared, mode)
    except (RuntimeError, OSError, ImportError):
        app.logger.exception("Ошибка EasyOCR")
        return jsonify(error="Распознавание временно недоступно. Попробуйте позже."), 503
    return jsonify(text=text, entities=extract_entities(text))


@app.errorhandler(413)
def image_too_large(_error):
    return jsonify(error="Размер запроса превышает 8 МБ."), 413
