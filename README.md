# PDF to Kindle

A portable Agent Skill for turning illustrated PDF books into reflowable EPUBs. Body text resizes, illustrations stay near the passages they explain, and the final text is compared with the source. Each book gets its own layout analysis and extraction rules.

## Install in your agent

The [Agent Skills format](https://agentskills.io/specification) lets compatible tools use the same `SKILL.md` and Python helpers. From the root of your local workspace, clone this repository into the directory your agent scans.

| Agent | Project install command |
| --- | --- |
| [OpenAI Codex](https://developers.openai.com/api/reference/cli) | `git clone https://github.com/wstaszczyk/pdf-to-kindle.git .agents/skills/pdf-to-kindle` |
| [Claude Code](https://code.claude.com/docs/en/skills#choose-where-skills-load) | `git clone https://github.com/wstaszczyk/pdf-to-kindle.git .claude/skills/pdf-to-kindle` |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `git clone https://github.com/wstaszczyk/pdf-to-kindle.git .agents/skills/pdf-to-kindle` |

Codex and Antigravity can share one install in the same workspace. For another Agent Skills-compatible tool, use its documented skills directory. The agent needs access to the source PDF, a writable workspace, and the local command-line tools listed below.

Open a new session in that workspace and attach the PDF or provide its local path. Use this prompt with any of the agents above.

> Use the pdf-to-kindle skill to convert this PDF for my Paperwhite. Check text completeness, illustrations, navigation, and pagination at two font sizes. Give me the EPUB and the validation results.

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
