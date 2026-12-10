from io import BytesIO

from PIL import Image, ImageFilter, ImageOps, UnidentifiedImageError

FORMATS = {"JPEG", "PNG"}
MAX_PIXELS = 20_000_000
MAX_EDGE = 2200


def prepare_image(raw):
    try:
        with Image.open(BytesIO(raw)) as uploaded:
            if uploaded.format not in FORMATS:
                raise ValueError("Загрузите изображение в формате JPG или PNG.")
            if uploaded.width * uploaded.height > MAX_PIXELS:
                raise ValueError("Разрешение изображения превышает 20 мегапикселей.")
            image = ImageOps.exif_transpose(uploaded).convert("RGBA")
            background = Image.new("RGBA", image.size, "white")
            image = Image.alpha_composite(background, image).convert("RGB")
            image.thumbnail((MAX_EDGE, MAX_EDGE))
            gray = image.convert("L")
            dark, light = gray.getextrema()
            if 0 < light - dark < 128:
                image = ImageOps.autocontrast(gray, cutoff=1)
                if max(image.size) < 800:
                    dimensions = (image.width * 2, image.height * 2)
                    image = image.resize(dimensions, Image.Resampling.LANCZOS)
                    image = image.filter(ImageFilter.UnsharpMask(radius=1, percent=140, threshold=2))
            buffer = BytesIO()
            image.save(buffer, format="JPEG", quality=94)
            return buffer.getvalue()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValueError("Не удалось открыть изображение. Проверьте файл.") from error
