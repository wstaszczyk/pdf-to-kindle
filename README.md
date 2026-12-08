# PDF to Kindle

A Codex skill for turning illustrated PDF books into reflowable EPUBs. Body text resizes, illustrations stay near the passages they explain, and the final text is compared with the source. It runs locally. Each book gets its own layout analysis and extraction rules.

## Use with Codex

Clone this repository into your personal skills directory on macOS or Linux.

```sh
git clone https://github.com/wstaszczyk/pdf-to-kindle.git "${CODEX_HOME:-$HOME/.codex}/skills/pdf-to-kindle"
```

Open a new Codex chat, attach a PDF, and ask:

> Use $pdf-to-kindle to convert this book for my Paperwhite. Check text completeness, illustrations, navigation, and pagination at two font sizes. Give me the EPUB and the validation results.

Upload the resulting EPUB through [Send to Kindle](https://www.amazon.com/sendtokindle).

## Tools

Use Python 3.9 or newer. The inventory helper requires PyMuPDF. The packaging and text-comparison helpers use the standard library. Poppler supplies independent text extraction and page rendering. Install EPUBCheck and Amazon Kindle Previewer for their respective validation stages.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install pymupdf
.venv/bin/python scripts/inspect_pdf.py source.pdf inventory.json
```

The inventory contains source text and layout data. Keep it with the private conversion workspace. The agent uses it and rendered pages to create XHTML and assets appropriate to the book. Scans require OCR and comparison against visible pages. Multi-column text, mathematical notation, and diagrams may need manual reading-order or figure review.

## Package and verify a book

Place a UTF-8 manifest beside the prepared files. Use OPF-relative paths for all entries. Supply an EPUB navigation document as the nav file, and list the XHTML documents in reading order in the spine. The cover image is optional.

```json
{
  "title": "Example Book",
  "creator": "Example Author",
  "language": "en",
  "nav": "contents.xhtml",
  "spine": ["contents.xhtml", "chapter.xhtml"],
  "assets": ["book.css", "images/figure.png"]
}
```

```sh
python3 scripts/package_epub.py manifest.json book.epub
epubcheck book.epub
python3 scripts/check_text.py reference.txt book.epub --skip contents.xhtml
```

Build the reference text independently from the PDF, checking reading order and recording exclusions. The comparison normalizes whitespace, soft hyphens, and Unicode compatibility forms. A mismatch produces a token diff and a failing exit status. Check skipped contents entries, figure labels, and image-only pages separately. A clean text comparison cannot establish that an image is complete or that a page fits a small screen.

The [skill workflow](SKILL.md) includes the reading tests and repair loop. See the [Kindle Previewer guide](https://kdp.amazon.com/en_US/help/topic/G202131170) for visual review. The code and instructions are available under the [MIT License](LICENSE).
