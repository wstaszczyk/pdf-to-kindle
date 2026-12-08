"""Write a local layout inventory for a PDF-to-EPUB extraction adapter."""
import argparse
import json
from pathlib import Path

import pymupdf


def inventory(source):
    with pymupdf.open(source) as book:
        if book.needs_pass:
            raise ValueError("Provide an accessible source PDF.")
        pages = []
        for page in book:
            blocks = page.get_text("dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)["blocks"]
            pages.append({
                "page": page.number + 1,
                "size": list(page.rect),
                "text_blocks": blocks,
                "placed_images": [{key: value for key, value in image.items() if key in ("bbox", "width", "height", "transform")} for image in page.get_image_info()],
                "vector_path_count": len(page.get_drawings()),
                "links": [{"bbox": list(link["from"]), "uri": link.get("uri"), "page_index": link.get("page")} for link in page.get_links()],
            })
        return {"metadata": book.metadata, "outline": book.get_toc(), "pages": pages}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    with args.inventory.open("x", encoding="utf-8") as file:
        json.dump(inventory(args.source), file, ensure_ascii=False)
