from functools import lru_cache
from statistics import median
from threading import Lock

LANGUAGES = {
    "ru_en": ("Русский + английский", ("ru", "en")),
    "en": ("Английский", ("en",)),
}
ocr_lock = Lock()


@lru_cache(maxsize=len(LANGUAGES))
def get_reader(mode):
    import easyocr
    import torch

    torch.set_num_threads(2)
    return easyocr.Reader(list(LANGUAGES[mode][1]), gpu=False, verbose=False)


def arrange_lines(blocks):
    """Use OCR coordinates to keep pieces of a tilted line together."""
    if not blocks:
        return ""
    slopes = []
    for (top_left, top_right, _, _), _, _ in blocks:
        width = top_right[0] - top_left[0]
        if width > 10:
            slopes.append((top_right[1] - top_left[1]) / width)
    slope = median(slopes) if slopes else 0
    pieces = []
    for box, text, _ in blocks:
        center_x = sum(point[0] for point in box) / 4
        center_y = sum(point[1] for point in box) / 4
        height = (abs(box[3][1] - box[0][1]) + abs(box[2][1] - box[1][1])) / 2
        pieces.append((center_y - slope * center_x, min(point[0] for point in box), height, text))

    lines = []
    for piece in sorted(pieces):
        if not lines or abs(piece[0] - median(part[0] for part in lines[-1])) > piece[2] * 0.6:
            lines.append([])
        lines[-1].append(piece)
    return "\n".join(
        " ".join(part[3] for part in sorted(line, key=lambda part: part[1]))
        for line in lines
    )


def recognize_text(image, mode):
    with ocr_lock:
        blocks = get_reader(mode).readtext(image, detail=1, paragraph=False)
    return arrange_lines(blocks)
