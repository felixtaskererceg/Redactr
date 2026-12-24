# 0010. Locked, delayed, permissively licensed dependencies

Status: proposed, 24 December 2026

## Context

At least five compromised releases reached Python's package index between December 2024 and December 2026, the latest two days before this was written. Where the time is known, each was live for under four hours. At least one passed provenance checks.

## Decision

- Lock every package, direct and indirect, by version and hash with uv. Install prebuilt wheels only.
- Wait 14 days after a release before using it, except for a reviewed urgent security fix.
- Keep `requirements` small. Each new package needs a stated purpose, licence and alternative.
- Allow permissive licences and MPL-2.0. Allow LGPL only as a separate, replaceable file, with approval. Never ship AGPL. Never ship GPL unless it carries an exception made for closed-source programs.
- Check the files inside packages, not only their labels, and fail the build on anything unexpected.
- Pin model files by hash, accept only ONNX or safetensors, and check each model's character list.
- Treat downloading packages and models as a separate setup step. The running program never downloads.
- Produce a list of all components (SBOM) for each build, and check it for known vulnerabilities.

## Why

Labels mislead. Inside packages with other labels we found a 41 MB LGPL video library (OpenCV), the LGPL library GEOS (Shapely), LGPL iconv (lxml), and 24 files from GPL-only Qt modules (`PySide6-Essentials`, labelled LGPL). Trials ran without three of them. The fourth, GEOS, goes when our own OCR runner replaces RapidOCR. See [DEPENDENCY_LICENSES.md](../DEPENDENCY_LICENSES.md).

## Consequences

- PDFium fixes cannot wait for a normal release. In late 2026 its Python package brought in a new PDFium only every 33 to 52 days, so the build must be able to swap one in sooner.
- Some updates arrive two weeks later than they could.

## Revisit if

The delay blocks an urgent fix more than once.
