"""Compare a reviewed UTF-8 transcription to the reading-order text in an EPUB."""
import argparse
import difflib
import posixpath
import sys
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def normalized(text):
    return unicodedata.normalize("NFKC", text).replace("\u00ad", "").split()


def read_book(path, skip):
    paragraphs = []
    with ZipFile(path) as book:
        container = ET.fromstring(book.read("META-INF/container.xml"))
        package = container.find(".//{*}rootfile").get("full-path")
        opf = ET.fromstring(book.read(package))
        hrefs = {i.get("id"): i.get("href") for i in opf.findall(".//{*}manifest/{*}item")}
        for ref in opf.findall(".//{*}spine/{*}itemref"):
            href = hrefs[ref.get("idref")]
            if href in skip:
                continue
            doc = ET.fromstring(book.read(posixpath.join(posixpath.dirname(package), href)))
            body = doc.find("{*}body")
            for node in body.iter():
                if node.tag.rsplit("}", 1)[-1] in {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "figcaption", "div", "blockquote", "pre", "td", "th", "section", "article", "aside", "br"}:
                    node.text = " " + (node.text or "")
                    node.tail = " " + (node.tail or "")
            paragraphs.append("".join(body.itertext()))
    return "\n".join(paragraphs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("epub", type=Path)
    parser.add_argument("--skip", action="append", default=[], help="OPF-relative spine href, e.g. nav.xhtml")
    args = parser.parse_args()
    expected = normalized(args.reference.read_text(encoding="utf-8"))
    actual = normalized(read_book(args.epub, args.skip))
    if actual != expected:
        for line in difflib.unified_diff(expected, actual, fromfile="source", tofile="epub", n=4, lineterm=""):
            print(line)
        sys.exit(1)
    print(f"Matched {len(actual)} normalized reading-order tokens.")
