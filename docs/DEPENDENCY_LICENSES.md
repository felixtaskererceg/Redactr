# Dependencies and licences

Status: **proposed** (24 December 2026). Nothing listed here has been approved or shipped. This is an engineer's reading of the licences, not legal advice. Section 9 lists what a lawyer should confirm.

## 1. Summary

- **The planned product contains nothing under the AGPL, and two small parts under the GPL.** Both carry an exception written for closed-source programs: a compiler library inside NumPy, and PyInstaller's start-up code. The product would ship 24 Python packages, Python itself and a small set of model files. Nearly all are MIT, BSD or Apache-2.0.
- **The only LGPL component is Qt,** which draws the window. The owner must choose how to license it (section 3).
- **Package labels cannot be trusted.** Reading the files inside the packages turned up four LGPL or GPL-only parts that the labels do not mention (section 4). The build must check files, not labels.
- **Several popular tools are ruled out,** mainly for AGPL licences or for terms that bar larger firms (section 7).

Versions are those installed and tested on 24 December 2026. **They are not final.** Several were only days old, including pypdfium2 and pikepdf, and our own rule is to wait 14 days. Slice 0 chooses versions again under the rules in [ADR 0010](adr/0010-dependency-policy.md).

## 2. What would ship

### Python packages

| Package | Version | Licence | Used for | If we had to replace it |
|---|---|---|---|---|
| pypdfium2 (with PDFium) | 5.16.0 | BSD-3, Apache-2.0 | Drawing PDF pages and reading their text | PDF.js, with a very different design |
| pikepdf (with qpdf) | 10.19.0 | MPL-2.0; qpdf Apache-2.0 | Checking the structure of exported files | pypdf |
| onnxruntime | 1.32.0 | MIT | Running the OCR models | OpenVINO |
| opencv-python-headless | 5.1.0.95 | Apache-2.0 | Image cleaning, straightening, search for unread marks | NumPy and Pillow, with more code |
| numpy | 2.5.5 | BSD-3 and others | Image arrays | None practical |
| pillow | 13.0.0 | MIT-CMU | Writing JPEG and G4 images, drawing labels | OpenCV for most of it |
| pyclipper | 1.4.0 | MIT | Shaping OCR text regions | Own code |
| cryptography | 51.0.1 | Apache-2.0 or BSD-3 | All encryption and key wrapping | Windows' own cryptography |
| apsw-sqlite3mc | 3.54.1.1 | Any OSI-approved licence | Encrypted case database | An SQLCipher package |
| pydantic | 2.14.4 | MIT | Checking messages between programs | msgspec |
| RapidFuzz | 4.0.1 | MIT | Tolerant name matching | Own code |
| pyahocorasick | 2.3.1 | BSD-3 | Searching for many names at once | Own code |
| google-re2 | 1.1.20261208 | BSD-3 | User-written search patterns that cannot hang | None as safe |
| PySide6-Essentials, shiboken6 | 6.12.1 | LGPL-3.0, GPL or paid | The window | WPF |

**Pulled in by the packages above (9):** annotated-types, typing-inspection and pydantic_core (MIT), cffi (MIT-0), typing_extensions (PSF-2.0), pycparser and protobuf (BSD-3), flatbuffers (Apache-2.0), packaging (Apache-2.0 or BSD-2).

### Python itself

Python 3.14 is under the PSF licence, which is permissive. Its Windows build adds one duty: our customer terms must protect Microsoft's runtime files at least as strongly as Microsoft's own terms do.

### Model files

| Model | Size | Licence | Role |
|---|---|---|---|
| PP-OCRv6 detectors: tiny, small, medium | 1.8, 9.9, 62.1 MB | Apache-2.0 | Finding text. Tiny is the default, the others are for doubtful regions |
| PP-OCRv6 recognisers: small, medium | 21.2, 76.6 MB | Apache-2.0 | Reading text. Small is the default |
| PP-OCRv5 Latin recogniser, Baidu's current file | 8.0 MB | Apache-2.0 | Second reader, for checking exports |
| Name model | Undecided | See section 6 | Suggesting names nobody listed |

- Baidu states Apache-2.0 as a tag on each model page, without a licence file. RapidOCR separately states that every PP-OCR model it lists is Apache-2.0. **Baidu does not say what the models were trained on.**
- Models are pinned by hash. The Latin file must be the one whose SHA-256 begins `7888113072263cb4`, because an older file with the same name cannot write most macrons.

### Still to choose

A font for drawing pseudonym labels. It should be under the SIL Open Font Licence and include macrons.

## 3. Qt: a choice for the owner

| | LGPL version (free) | Qt small business (€546 a year) | WPF instead (free) |
|---|---|---|---|
| Who qualifies | Anyone | Up to €1 million revenue or funding, and three licences | Anyone |
| Main duties | Ship notices and licence texts, offer Qt's source, keep Qt files replaceable, allow reverse engineering for debugging those changes | Pay each year. List price applies once the company outgrows the limit | None significant |
| Security fixes | Must follow every Qt release | Long-term fixes to 2031 | With Windows and .NET |
| Effect on security | The program cannot refuse to start when a Qt file has been changed | Every file can be verified | Every file can be verified |

The two Qt options cannot be mixed in one project, so the choice must come before window code is written. The engine and command line do not use Qt.

**Recommendation:** if the company qualifies, pay for the small-business licence. Being able to verify every file matters more to this product than the fee.

## 4. What the labels did not say

| Package (label) | What is inside | Treatment |
|---|---|---|
| OpenCV (Apache-2.0) | FFmpeg video library, 41 MB, LGPL-2.1 | Delete the file. The trial worker passed every check without it |
| Shapely (BSD-3) | GEOS, LGPL-2.1 | Not shipped. It is only needed by RapidOCR |
| lxml (BSD-3) | GNU iconv, LGPL-2.1, linked into its main file | Not shipped. pikepdf did the checker's work without it |
| `PySide6-Essentials` (LGPL-3.0) | 24 files from modules Qt offers only under GPL-3.0 or a paid licence: Virtual Keyboard, Lottie, Quick Timeline, QML Compiler and a Quick 3D tool | Ship an approved list of Qt files only. The trial window contained none of the 24 |

These looked alarming but do not appear to be a problem:

- **NumPy** includes a compiler library under GPL-3.0, with an exception that permits this use.
- **Pillow's** licence file mentions the GPL because it covers scripts that are not in the package. Its FreeType component offers a choice, and we take the permissive one, which requires a credit in our documentation.

## 5. Used only to build and test

These never reach a customer, except for PyInstaller's start-up code. Some are planned and not yet in use.

| Tool | Licence | Note |
|---|---|---|
| uv | MIT or Apache-2.0 | Locks packages by hash |
| pytest, pytest-qt, ruff, mypy, pip-licenses | MIT | |
| Hypothesis | MPL-2.0 | |
| import-linter | BSD-2 | Stops the window importing document code |
| pip-audit, cyclonedx-bom | Apache-2.0 | Vulnerability check and component list |
| RapidOCR and its 12 other packages | Apache-2.0, MIT, BSD, MPL-2.0; Shapely as above | Reference for our own OCR runner |
| Tesseract with English and Māori data | Apache-2.0 | Comparison reader |
| Augraphy | MIT | Damaging synthetic pages |
| reportlab | BSD | Making synthetic PDFs |
| PyInstaller | GPL-2.0 or later, with an exception for bundled programs | Its start-up code goes into every build. The exception lets that build be closed source |
| WiX | Source is open. Using its ready-made tools costs US$120 a year once revenue reaches US$10,000 | Builds the installer |

## 6. Optional name model

The model is only an assistant ([ADR 0005](adr/0005-register-first-detection.md)), so its cost in extra packages counts.

| Option | Extra packages | Model licence | Trial result (very small test) |
|---|---|---|---|
| spaCy with its large English model | 32, including two web clients | MIT. Trained partly on licensed OntoNotes data, for which the publisher says it holds a commercial licence | 82% of name words |
| GLiNER PII edge, run through ONNX Runtime | 1, the `tokenizers` package | Apache-2.0 | 65% of name words |

GLiNER is preferred for its much smaller footprint, provided testing shows that it helps reviewers at all. If neither earns its place, the product ships without one.

## 7. Ruled out

| Item | Reason |
|---|---|
| PyMuPDF, Ghostscript, iText, borb, PDFsharp from version 6.5 | AGPL, or a paid licence |
| Poppler | GPL |
| doc_redaction, Dangerzone | AGPL. Their ideas were studied. No code was copied |
| x-ray | Requires PyMuPDF |
| pdfminer.six, pdfplumber | Four security flaws published in December 2026, with no fixed release |
| Nuitka from version 4 | AGPL, with an exception that adds conditions |
| PyQt6 | GPL, or a paid licence on top of Qt's own |
| Levenshtein, Unidecode, fuzzywuzzy, abydos | GPL |
| python-stdnum | LGPL, and its IRD number limit is out of date |
| Surya, Chandra, OCRia and the default Indra model | Model licences bar firms above US$2 million or US$5 million in revenue, and competing products |
| dots.ocr | Terms restrict processing sensitive personal data and images of crimes |
| HunyuanOCR, MinerU2.5, Nanonets-OCR2-3B | Regional limits, AGPL, and a non-commercial base model |
| PaddleOCR-VL 1.8 | Its licence line still says "TODO" |
| EasyOCR | No clear licence for its models |
| AlbumentationsX | AGPL, or a paid licence |
| Piiranha, GLiNER versions 0 and 1 | Non-commercial |
| Test data: IAM, CVL, IMGUR5K, RIMES, FUNSD, ai4privacy | Non-commercial, so not usable even for testing a commercial product |

## 8. Known vulnerabilities

A check of 58 installed packages with pip-audit found one: Pillow 13.0.0, CVE-2026-137940 (moderate). It is a crash in a feature called ImageMath, and there is no fixed release yet. We do not use that feature, and the build will leave its file out.

**This check does not see inside packages.** PDFium, qpdf, OpenSSL and OpenCV are C and C++ libraries bundled in Python packages, so their security notices must be followed separately. PDFium matters most: 34 flaws naming it were recorded in 2026, and in the last months of the year its Python package brought in a new PDFium only every 33 to 52 days.

## 9. What a lawyer should confirm

1. Which Qt licence fits, and whether our file verification is compatible with the LGPL if that is the choice.
2. That relying on Baidu's licence tag and RapidOCR's statement is enough for the OCR models, given their undisclosed training data.
3. Wording in the customer terms for Microsoft's runtime files, Qt and open-source notices.
4. How MPL-2.0 applies to pikepdf. Our reading: publish any change to its own files, and nothing more.
5. IBM's United States patents on redacting documents by person, before any sale there.

## 10. Keeping this true

Planned build checks, each of which stops the build:

- A package that is not in the lock file, or whose hash differs
- A licence outside the approved list
- Any program file that is not on the approved list, which catches FFmpeg, GEOS, GPL-only Qt files and networking modules
- A model whose hash or character list differs
- A known vulnerability without a written decision
- A missing notice: every build produces the notices file and a component list (SBOM), with the C and C++ libraries added by hand
