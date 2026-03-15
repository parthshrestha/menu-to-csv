from pathlib import Path
from menu_parser import (
    load_paddle_json,
    normalize_ocr_result,
    group_blocks_into_lines,
    print_lines,
)

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "output" / "tiffins1_res.json"

page_json = load_paddle_json(JSON_PATH)
blocks = normalize_ocr_result(page_json)
lines = group_blocks_into_lines(blocks)

print_lines(lines)