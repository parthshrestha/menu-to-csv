from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import json
import shutil

from fastapi import FastAPI, File, HTTPException, UploadFile
from paddleocr import PaddleOCR

app = FastAPI(title="Menu OCR API")

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ocr/image")
async def ocr_image(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only .jpg, .jpeg, and .png are supported right now.",
        )

    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        temp_image_path = tmp.name

    try:
        with TemporaryDirectory() as outdir:
            results = ocr.predict(temp_image_path)

            for res in results:
                res.save_to_json(outdir)

            json_files = sorted(Path(outdir).glob("*.json"))

            pages = []
            for json_file in json_files:
                with open(json_file, "r", encoding="utf-8") as f:
                    pages.append(json.load(f))

        return {
            "filename": file.filename,
            "pages": pages,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        Path(temp_image_path).unlink(missing_ok=True)