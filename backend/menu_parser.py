import json
from pathlib import Path


def load_paddle_json(json_path: str | Path) -> dict:
    """
    Load one PaddleOCR JSON result file.
    """
    json_path = Path(json_path)
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_ocr_result(page_json: dict) -> list[dict]:
    """
    Convert PaddleOCR JSON into a simpler list of text blocks.
    """
    texts = page_json.get("rec_texts", [])
    boxes = page_json.get("rec_boxes", [])
    scores = page_json.get("rec_scores", [])

    blocks = []

    for text, box, score in zip(texts, boxes, scores):
        if not text or not str(text).strip():
            continue

        x1, y1, x2, y2 = box
        width = x2 - x1
        height = y2 - y1
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2

        blocks.append(
            {
                "text": str(text).strip(),
                "score": float(score),
                "x1": float(x1),
                "y1": float(y1),
                "x2": float(x2),
                "y2": float(y2),
                "width": float(width),
                "height": float(height),
                "cx": float(cx),
                "cy": float(cy),
            }
        )

    blocks.sort(key=lambda b: (b["cy"], b["x1"]))
    return blocks


def vertical_overlap_ratio(a: dict, b: dict) -> float:
    overlap_top = max(a["y1"], b["y1"])
    overlap_bottom = min(a["y2"], b["y2"])
    overlap = max(0.0, overlap_bottom - overlap_top)

    min_height = max(1.0, min(a["height"], b["height"]))
    return overlap / min_height


def belongs_to_line(block: dict, line: dict, y_tolerance_ratio: float = 0.6) -> bool:
    line_center_y = line["cy"]
    line_avg_height = line["avg_height"]

    cy_close = abs(block["cy"] - line_center_y) <= max(6.0, line_avg_height * y_tolerance_ratio)

    reference_block = line["blocks"][0]
    overlap_ok = vertical_overlap_ratio(block, reference_block) >= 0.35

    return cy_close or overlap_ok


def group_blocks_into_lines(blocks: list[dict]) -> list[dict]:
    """
    Group OCR blocks into visual lines.
    """
    lines: list[dict] = []

    for block in blocks:
        matched_line = None

        for line in lines:
            if belongs_to_line(block, line):
                matched_line = line
                break

        if matched_line is None:
            lines.append(
                {
                    "blocks": [block],
                    "cy": block["cy"],
                    "avg_height": block["height"],
                }
            )
        else:
            matched_line["blocks"].append(block)
            matched_line["cy"] = sum(b["cy"] for b in matched_line["blocks"]) / len(matched_line["blocks"])
            matched_line["avg_height"] = sum(b["height"] for b in matched_line["blocks"]) / len(matched_line["blocks"])

    for line in lines:
        line["blocks"].sort(key=lambda b: b["x1"])
        line["text"] = " ".join(b["text"] for b in line["blocks"])
        line["x1"] = min(b["x1"] for b in line["blocks"])
        line["y1"] = min(b["y1"] for b in line["blocks"])
        line["x2"] = max(b["x2"] for b in line["blocks"])
        line["y2"] = max(b["y2"] for b in line["blocks"])

    lines.sort(key=lambda line: line["cy"])
    return lines


def print_lines(lines: list[dict]) -> None:
    print("\n--- GROUPED LINES ---\n")
    for i, line in enumerate(lines, start=1):
        print(f"Line {i:02d}: {line['text']}")
        print(f"  box=({line['x1']:.0f}, {line['y1']:.0f}) -> ({line['x2']:.0f}, {line['y2']:.0f})")
        for block in line["blocks"]:
            print(
                f"    - '{block['text']}' "
                f"[{block['x1']:.0f}, {block['y1']:.0f}, {block['x2']:.0f}, {block['y2']:.0f}] "
                f"score={block['score']:.3f}"
            )
        print()