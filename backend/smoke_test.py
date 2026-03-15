from pathlib import Path
from paddleocr import PaddleOCR

BASE_DIR = Path(__file__).resolve().parent
IMAGE_PATH = BASE_DIR / "tiffins1.jpg"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
)

results = ocr.predict(str(IMAGE_PATH))

for res in results:
    res.print()
    res.save_to_json(str(OUTPUT_DIR))
    res.save_to_img(str(OUTPUT_DIR))