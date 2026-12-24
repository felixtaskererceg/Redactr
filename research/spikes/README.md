# Trial scripts

These produced the figures in [FEASIBILITY.md](../../docs/FEASIBILITY.md). They are kept so the figures can be checked and repeated.

**They are throwaway code.** They have no tests, take shortcuts, and must not be copied into the product. They use invented people and generated pages only.

## Setting up

Setup needs the internet. Running the scripts does not, except the sandbox probes, which test whether a connection to `example.com` is blocked.

1. Create a Python 3.14 environment outside any synced folder, and install:

   `pypdfium2==5.16.0 pikepdf==10.19.0 onnxruntime==1.32.0 opencv-python-headless==5.1.0.95 numpy==2.5.5 pillow==13.0.0 pyclipper==1.4.0 rapidocr==3.10.1 reportlab==5.2.0 pydantic==2.14.4 PySide6-Essentials==6.12.1 cryptography==51.0.1 apsw-sqlite3mc==3.54.1.1 rapidfuzz==4.0.1 psutil==7.2.2 PyYAML==6.0.5`

2. Some trials need more: `tesserocr` and the `winrt-Windows.Media.Ocr` packages for the OCR comparison, and `spacy` or `gliner` for name models. These ran on Python 3.13.
3. Download the OCR models with `fetch_models.py <rapidocr package folder> <models folder>`. It checks each file's hash.
4. Always run with `python -X utf8`, and set `ORT_DISABLE_TELEMETRY=1`.

## Which script supports which section

Run `make_corpus.py <corpus folder>` first. It creates six pages in five conditions, and gives identical files every time.

| Section | Scripts |
|---|---|
| 1. Reading damaged pages | `ocr_eval.py` scores one engine, and `ocr_report.py` prints the tables. Set `LATIN_DIR` for Baidu's Latin model |
| 1. Unread ink | `ocr_dump.py`, then `ink_spike.py`. `barcode_dark.py` covers barcodes, photographs and light text |
| 1. A second reader | `ocr_eval.py` for each reader, then `second_reader.py` |
| 1. Macrons | `charset.py`, `latin_check.py` |
| 2. Speed and memory | `ocr_speed.py`, `export_spike.py <corpus> speed`, `pdf_behaviour.py` |
| 3. Finding a known person | `word_dump.py` writes `w_scan300.json` and similar into one folder, which `register_spike.py` reads |
| 4. Names nobody listed | `ner_prep.py`, then `ner_eval.py` |
| 5. Awkward PDFs | `pdf_behaviour.py`, and `broken_image.py` for damaged pictures |
| 6. Rebuilding pages | `export_spike.py <corpus> size`, `verify` or `residue`, then `jpeg_align.py`, `halo_spike.py`, `trace_reach.py` and `store_size.py` |
| 7. Containing the reader | `sandbox_launch.py` with `worker/probe.py` or `worker/probe_udp.py`. For a standalone build, `sandbox_frozen.py` and `sandbox_unique.py` with `frozen/docworker.py`. The two extra layers are in `strict_worker.py`, and large files in `handle_large.py` |
| 8. Encryption, and names slipping out | `crypto_spike.py`, `error_text.py`, `qt_rich_text.py` |
| 9. Size, and what can be left out | `frozen/uishell.py`, `no_network_modules.py`, `pikepdf_no_lxml.py`, `closure.py` |
| 10. Check digits | `checksum_spike.py` |

`ort_net.py` keeps ONNX Runtime running briefly, so that its network connections can be watched.

## What was repeated from these copies

On 24 December 2026 these were run again from this folder and gave the same results: the test pages (identical files), check digits, unread ink on ordinary scans and photocopies, JPEG alignment, traces beside the box, and the lxml and networking checks. The scripts added later that day (`handle_large.py`, `strict_worker.py`, `barcode_dark.py`, `second_reader.py`, `broken_image.py`, `trace_reach.py`, `error_text.py`, `qt_rich_text.py`) were only ever run from here. The rest were copied unchanged, apart from a file path in `ocr_eval.py` and a few options added to `sandbox_launch.py`, and were not run again.

## Sandbox trials

They need Windows but not administrator rights. `sandbox_launch.py --register` creates a temporary sandbox identity and `--unregister` removes it. LPAC also needs read permission on the Python and package folders for Windows' "all restricted application packages" group. `strict_worker.py` needs the same for the built-in Users group, on the models folder too. Give these permissions only to folders made for the trial.

`worker/probe_desktop.py` tests whether a worker can see the screen, clipboard, window titles and settings. It prints counts and yes or no, never what it saw.
