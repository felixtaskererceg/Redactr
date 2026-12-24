# 0002. Rebuild every exported page from pixels

Status: proposed, 24 December 2026

## Context

Famous redaction failures left live text, metadata or earlier versions inside the file. Removing content from the original PDF means finding every place it might hide.

## Decision

- Draw each page as a picture once, and store that picture. It is the one people review, and it is never drawn again.
- Fill the approved boxes in it, and create a new PDF that contains only pictures. Copy nothing else from the original.
- Write the file with a small in-house writer that can produce only pages and images.

## Why

- It removes every kind of hidden content by construction, instead of by a list of things to clean.
- The UK National Archives recommends the same image round trip, and Dangerzone uses it for untrusted files.
- The result has so few parts that a strict check of its structure is practical.

## Rejected

- **Editing the original PDF.** Published research found redaction tools that remove text this way still leaked the width and position of what was removed. One missed structure leaks everything.
- **PyMuPDF's redaction feature.** It is AGPL or paid.
- **Writing with pikepdf.** It works, but the checker also uses pikepdf, and the two should not share code.

## Consequences

- **Lost:** search, links, bookmarks, signatures and accessibility. Search returns in a later step ([0012](0012-searchable-output-later.md)).
- **Larger files.** Clean text runs about 50 to 110 KB a page and noisy scans several hundred. The format is chosen once per page and kept from storage to export.
- **It does not fix everything.** Box width, traces beside a box and missed names all survive. See [0006](0006-box-geometry.md).
- **Disk space.** Stored pictures need roughly 1 to 18 GB for 20,000 pages, depending on how noisy the scans are. The program checks for space before it starts.
- A page that fails to draw comes out blank, and a damaged picture can come out half missing, both without an error. The program must look for these itself.

## Revisit if

A court or customer requires original text quality that a picture cannot give.
