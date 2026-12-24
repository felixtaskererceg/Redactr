# Research notes

Background and sources for the main documents, gathered on 24 December 2026.

**These are working notes, not decisions.** AI research assistants wrote them from public sources. The claims the design depends on were then checked at source or tested. The rest were not re-checked one by one. Where a note differs from the documents in `docs/`, follow those documents.

| Note | Covers |
|---|---|
| [competitors.md](competitors.md) | Redaction products and New Zealand evidence |
| [ocr_engines.md](ocr_engines.md) | OCR engines, model licences, handwriting |
| [pdf_redaction_security.md](pdf_redaction_security.md) | PDF libraries, how redaction fails, how to check output |
| [pii_detection.md](pii_detection.md) | Finding names and identifiers, test data, re-identification |
| [nz_formats_and_law.md](nz_formats_and_law.md) | New Zealand identifiers, suppression, disclosure, court rules |
| [windows_security.md](windows_security.md) | Sandboxing, key protection, ways data can leak from Windows |
| [desktop_stack.md](desktop_stack.md) | Python or .NET, Qt licensing, packaging, signing, supply chain |
| [confidential_computing.md](confidential_computing.md) | Apple's approach, attested cloud services, future options |

## What the tags mean

| Tag | Meaning |
|---|---|
| [V] | The author opened the primary source |
| [S] | Second-hand: vendor marketing, news, or a search extract of a page that could not be opened |
| [S†] | An official page that blocks automated reading, seen only through a search extract. **Check the live wording before relying on it.** Most legislation is in this group |
| [U] | Not verified, or from memory |
| [M], [C], [L] | Measured or checked during this research |

## What later checks changed

| Note | What it says | What is now known |
|---|---|---|
| ocr_engines.md | Suggests PP-OCRv6 small as the default | The tiny detector with the small recogniser did better in our trials |
| desktop_stack.md | Recommends `PySide6-Essentials`, because the larger package brings in GPL-only Qt modules | Essentials contains 24 files from such modules too. The build must use an approved list |
| pii_detection.md | A second health number format from July 2026 | Moved to 1 July 2027 |
| pdf_redaction_security.md | Suggests JPEG for colour pages, without naming a colour setting | Ordinary 4:2:0 colour never gives exact black. Full colour (4:4:4) does, when boxes follow its blocks |
