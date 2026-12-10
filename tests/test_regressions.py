import unittest
from io import BytesIO

from PIL import Image

from app import app
from extract import extract_entities
from images import prepare_image
from ocr import arrange_lines


class RecognitionRegressions(unittest.TestCase):
    def test_domain_dot_lost_by_ocr(self):
        result = extract_entities("Почта team@example org\nПочта staff@example.net")
        self.assertEqual(result["emails"], ["team@example.org", "staff@example.net"])

    def test_incomplete_amount_is_not_exported(self):
        result = extract_entities("Total $1_\n,275.40\nActual $250.00\nFee 750 руб.")
        self.assertEqual(result["amounts"], ["250.00 USD", "750.00 RUB"])

    def test_ocr_boxes_are_sorted_into_rows(self):
        text = arrange_lines([
            ([[10, 10], [55, 10], [55, 25], [10, 25]], "Total", 0.9),
            ([[5, 40], [50, 40], [50, 55], [5, 55]], "Contact", 0.9),
            ([[64, 11], [104, 11], [104, 24], [64, 24]], "19 EUR", 0.9),
        ])
        self.assertEqual(text, "Total 19 EUR\nContact")
        self.assertEqual(extract_entities(text)["amounts"], ["19.00 EUR"])

    def test_transparent_png_keeps_black_text(self):
        image = Image.new("RGBA", (30, 30))
        image.putpixel((15, 15), (0, 0, 0, 255))
        original = BytesIO()
        image.save(original, format="PNG")
        with Image.open(BytesIO(prepare_image(original.getvalue()))) as output:
            self.assertGreater(output.getpixel((0, 0))[0], 240)
            self.assertLess(output.getpixel((15, 15))[0], 30)

    def test_unreadable_upload_returns_bad_request(self):
        with app.test_client() as client:
            response = client.post(
                "/api/recognize",
                data={"image": (BytesIO(b"bad file"), "broken.jpg"), "mode": "ru_en"},
            )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Не удалось открыть", response.json["error"])


if __name__ == "__main__":
    unittest.main()
