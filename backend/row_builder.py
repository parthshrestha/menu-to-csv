import re

PRICE_RE = re.compile(r"\$?\d+(?:\.\d{2})?")
NOISE_PREFIXES = (
    "allergy disclaimer",
    "contains",
    "consuming raw",
)


def extract_price(line_text: str) -> str:
    """
    Return the first price-like value found in a line, or empty string.
    """
    match = PRICE_RE.search(line_text)
    return match.group(0) if match else ""


def remove_noise_tokens(text: str) -> str:
    """
    Remove decorative/menu noise that should not be part of final fields.
    """
    cleaned = text.replace("★", " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def line_is_noise(line: dict) -> bool:
    text = line["text"].strip()
    lower = text.lower()

    if not text:
        return True

    if lower.startswith(NOISE_PREFIXES):
        return True

    if "disclaimer" in lower:
        return True

    if line["y1"] < 90 and not extract_price(text):
        return True

    if re.fullmatch(r"[^\w$]+", text):
        return True

    return False


def line_is_category(line: dict) -> bool:
    text = remove_noise_tokens(line["text"])
    price = extract_price(text)

    if price:
        return False

    word_count = len(text.split())

    if word_count == 0:
        return False

    if word_count <= 4:
        return True

    return False


def split_item_and_price(line: dict) -> tuple[str, str]:
    text = remove_noise_tokens(line["text"])
    price = extract_price(text)

    if not price:
        return text, ""

    item_name = text.replace(price, "").strip()
    item_name = re.sub(r"\s+", " ", item_name)

    return item_name, price


def line_looks_like_description(line: dict) -> bool:
    text = line["text"].strip()

    if not text:
        return False

    if extract_price(text):
        return False

    if line_is_noise(line):
        return False

    if len(text.split()) >= 4:
        return True

    return False


def build_menu_rows(lines: list[dict]) -> list[dict]:
    rows = []
    current_category = ""
    last_item_row = None

    for line in lines:
        text = line["text"].strip()

        if line_is_noise(line):
            continue

        if line_is_category(line):
            current_category = remove_noise_tokens(text)
            last_item_row = None
            continue

        price = extract_price(text)

        if price:
            item_name, price = split_item_and_price(line)

            row = {
                "category": current_category,
                "item_name": item_name,
                "description": "",
                "price": price,
            }

            rows.append(row)
            last_item_row = row
            continue

        if last_item_row and line_looks_like_description(line):
            description = remove_noise_tokens(text)

            if last_item_row["description"]:
                last_item_row["description"] += " " + description
            else:
                last_item_row["description"] = description

    return rows


def print_menu_rows(rows: list[dict]) -> None:
    print("\n--- PARSED MENU ROWS ---\n")
    for i, row in enumerate(rows, start=1):
        print(f"Row {i:02d}")
        print(f"  Category    : {row['category']}")
        print(f"  Item Name   : {row['item_name']}")
        print(f"  Description : {row['description']}")
        print(f"  Price       : {row['price']}")
        print()