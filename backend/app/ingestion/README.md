# app/ingestion — document to text

Converts an uploaded PDF, `.eml` email or pasted text into plain text for the AI pipeline. Parsers share one contract and are selected by file extension through a factory.

## Files

| File | Tag | Responsibility |
|---|---|---|
| `base.py` | `[core]` | `DocumentParser` ABC and the `ParsedDocument` value object. |
| `text_parser.py` | `[adapter]` | UTF-8 text / pasted text. |
| `pdf_parser.py` | `[adapter]` | PDF text layer via PyMuPDF; rejects scans with no text. |
| `email_parser.py` | `[adapter]` | `.eml` headers + plain/HTML body. |
| `parser_factory.py` | `[core]` | Extension → parser registry (`ParserFactory`). |

## Depends on

- `app.exceptions` — `DocumentParseError`, `UnsupportedDocumentError`.
