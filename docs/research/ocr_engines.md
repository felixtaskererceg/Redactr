# Local OCR engines, model-weight licences and handwriting: desk research

> **Research note, 24 December 2026: background and sources.** Where it differs from the main documents in `docs/`, follow those. They include later tests. See the [index](README.md) for what the tags mean and what has been overtaken.

Checked 24 December 2026. I ran no OCR software, so every speed and accuracy figure comes from someone else's hardware and data.

**Tags.** [V] = I opened the primary source. [S] = vendor or second-hand claim, including any figure a vendor measured on its own product. [U] = unverified. "Not checked" marks unfinished items. CER and WER are character and word error rates (lower is better). Licence readings are mine and need a lawyer's confirmation before shipping.

## Bottom line

- **Default engine: PP-OCRv6 on ONNX Runtime.** The weights are Apache-2.0, and it beat Tesseract in both outside comparisons I found (section 4). Tesseract is the natural second reader: also Apache-2.0, and built differently.
- **Handwriting: no local model reads handwritten names reliably.** The best published result on real name fields is 23-30% CER. Find handwriting, then send it to a person.
- **Default settings lose text silently.** RapidOCR deletes blank and low-scoring lines. PaddleOCR's default page-flattening step returns boxes that do not match the original page.
- **ONNX Runtime 1.31 and later sends telemetry by default** from the official Windows builds.
- **Do not bundle:** Surya, Chandra, Indra OCR (the default model), OCRia, dots.ocr, Nanonets-OCR2-3B, HunyuanOCR or MinerU2.5.
- **Confidence scores cannot show text that was never detected.** That needs a separate check for unread ink.

## 1. Engines and weight licences

### Takeaway

PaddleOCR, RapidOCR, Tesseract and OnnxTR state Apache-2.0 terms for their weights. For docTR's own downloads and EasyOCR I found only a repository licence. The Datalab and LlamaIndex weights are unusable in this product.

### Cited findings

| Engine | Version (date) | Code | Weights: operative words | Ship in a closed installer? |
|---|---|---|---|---|
| PP-OCRv6 / v5 | [PaddleOCR 3.8.0](https://pypi.org/project/paddleocr/) (3 Dec 2026) [V] | Apache-2.0 | [`license: apache-2.0`](https://huggingface.co/PaddlePaddle/PP-OCRv6_medium_rec): a tag only, no LICENSE file in the repo [V] | Yes. Add the licence text yourself, keep notices, mark changes |
| PaddleOCR-VL 1.8 | 3 Dec 2026 | Apache-2.0 | [Card](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.8) contains "TODO: confirm license string" and has no LICENSE file. 1.6 has one [V] | Not 1.8 until Baidu confirms |
| RapidOCR | [3.10.1](https://pypi.org/project/rapidocr/) (8 Dec 2026) [V] | Apache-2.0 | ["All models registered in `rapidocr/default_models.yaml` are licensed under the Apache License, Version 2.0 (`Apache-2.0`), without exception."](https://github.com/RapidAI/RapidOCR/blob/main/python/MODEL_LICENSES.md) [V] | Yes, same conditions. Separately downloaded dictionaries and fonts are not covered |
| Tesseract | [5.5.6](https://github.com/tesseract-ocr/tesseract/releases) (19 Dec 2026) [V] | Apache-2.0 | ["All data in the repository are licensed under the Apache-2.0 License"](https://github.com/tesseract-ocr/tessdata_fast) [V] | Yes |
| docTR / OnnxTR | [1.2.0](https://pypi.org/project/python-doctr/) (24 Nov 2026) / [0.10.0](https://pypi.org/project/onnxtr/) (23 Nov 2026) [V] | Apache-2.0 | OnnxTR's converted copies of the docTR models are each tagged [`license: apache-2.0`](https://huggingface.co/Felix92/onnxtr-crnn-vgg16-bn) [V]. No separate statement found for docTR's own downloads | OnnxTR copies: yes, same conditions. docTR downloads: confirm first |
| EasyOCR | [1.7.2](https://pypi.org/project/easyocr/) (Sept 2024, stale) [V] | Apache-2.0 | None on its [model download page](https://www.jaided.ai/easyocr/modelhub/) [V]. Its detector comes from [CRAFT, MIT](https://github.com/clovaai/CRAFT-pytorch/blob/master/LICENSE) [V] | Unclear, and not worth pursuing |
| Surya 2 / 2.5, Indra OCR | [surya-ocr 0.24.1](https://pypi.org/project/surya-ocr/) (4 Dec 2026) [V] | Apache-2.0 | Bars use ["for any purpose if You (your employer...) generated more than five million US Dollars ($5,000,000) in gross revenue in the prior year"](https://huggingface.co/datalab-to/surya-ocr-2/blob/main/LICENSE) [V] | **No** |
| Chandra 2 | 0.3.0 (16 Nov 2026) [V] | Apache-2.0 | Same text with a [US$2M cap](https://huggingface.co/datalab-to/chandra-ocr-2/blob/main/LICENSE) [V] | **No** |
| Indra Tiny | 1.3.1 (15 Dec 2026) [V] | Apache-2.0 | [`license: apache-2.0`](https://huggingface.co/datalab-to/indra-tiny) [V] | Yes, but its card says not for handwriting or badly degraded scans |
| OCRia-nano-1 | 23 Nov 2026 [V] | - | US$2M cap, and bars use ["to provide, or as part of, a Competing Service, whatever Your revenue or funding"](https://huggingface.co/llamaindex/OCRia-nano/blob/main/LICENSE) [V] | **No** |
| Windows.Media.Ocr | Built into Windows | - | Operating system component | Nothing to ship |
| Windows AI TextRecognizer | Windows App SDK | - | Operating system component | Unusable: runs ["exclusively on devices with a neural processing unit"](https://learn.microsoft.com/en-us/windows/ai/apis/text-recognition) [V] |

The Datalab licence also bars anyone who ["provides or otherwise makes available any product or service that competes"](https://huggingface.co/datalab-to/surya-ocr-2/blob/main/LICENSE) with Datalab, and extends its share-alike terms "to the Output" [V].

| Engine | Boxes and scores | Rotation | Weight format and size | Windows and Python |
|---|---|---|---|---|
| PP-OCRv6 | Line polygons and line score | Page classifier, flattening and 180-degree line check, [all on by default](https://github.com/PaddlePaddle/PaddleX/blob/develop/paddlex/configs/pipelines/OCR.yaml) [V] | Paddle, ONNX or safetensors. [ONNX](https://huggingface.co/PaddlePaddle/PP-OCRv6_small_rec_onnx) detector + recogniser: medium 59 + 73 MB, small 9 + 20 MB [V] | [paddlepaddle](https://pypi.org/project/paddlepaddle/) wheels for Python 3.9-3.13 [V] |
| RapidOCR | Line box and score. Word and character boxes are [estimated from average character width](https://github.com/RapidAI/RapidOCR/blob/main/python/rapidocr/cal_rec_boxes/main.py) [V] | 180-degree line flip only [V] | ONNX, same models | Python 3.8+ [V] |
| Tesseract | Words with confidence; character boxes available [U] | Page orientation model [U] | `.traineddata`; fast Latin model 89 MB [V] | Official 64-bit installer, unsigned [V] |
| docTR / OnnxTR | Native word boxes and scores [V] | Can [map boxes back](https://github.com/mindee/doctr/releases) to the original page since 1.1 [V] | PyTorch or ONNX, 8-326 MB per recogniser [V] | Python 3.11+ [V] |
| EasyOCR | Text-group boxes and scores [U] | Not checked | PyTorch pickle [V] | Not checked |
| Windows.Media.Ocr | Lines and words, [no confidence value](https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr.ocrword) [V] | Word rectangles valid only when the text angle is 0 [V] | In Windows | Docs require [package identity](https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr.ocrengine), though calls worked without it on this PC [V] |

### Inferences

- Datalab's revenue cap would also catch customers. A firm above US$5M could not lawfully run the bundled model.
- Pad redactions made from RapidOCR word boxes, or redact the whole line, because the boxes are estimates.

### Gaps

- Baidu's [PP-OCRv6 paper](https://arxiv.org/html/2606.13108) does not disclose or license its training data [V]. The docTR docs name the vocabulary, not the training corpus [V].

## 2. Macrons

A code-point check of each `inference.yml` gives PP-OCRv6 10/10, PP-OCRv5 server and mobile 5/10 (no capitals) and PP-OCRv5 en 0/10. Reading the model files themselves gave the same counts.

**Two different files share one name.** Baidu's current [latin_PP-OCRv5_mobile_rec](https://huggingface.co/PaddlePaddle/latin_PP-OCRv5_mobile_rec/blob/main/inference.yml) has 10/10 [V]. The older converted copy that RapidOCR downloads has 3/10. Pin models by hash.

Other engines, checked in their character files [V]:

- **docTR / OnnxTR:** 0/10 in every built-in recogniser ([French vocabulary](https://github.com/mindee/doctr/blob/main/doctr/datasets/vocabs.py)).
- **EasyOCR:** 0/10 for its `mi` language file, and it [zeroes out characters](https://github.com/JaidedAI/EasyOCR/blob/master/easyocr/easyocr.py) outside the chosen languages.
- **Tesseract `mri`:** 10/10, but lacks j, q, x, z, "/", "&" and "@", so it cannot be used alone.
- **Windows.Media.Ocr:** no Māori OCR pack in [Microsoft's language list](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/features-on-demand-language-fod).

Having the character is necessary, not sufficient. I found no engine that publishes an accuracy figure for te reo Māori.

## 3. Silent losses, network calls and file safety

### Takeaway

The two easiest toolkits both need changed defaults before use in redaction. The runtime underneath them now phones home unless told not to.

### Cited findings: lost text and wrong coordinates

- RapidOCR drops every detected box whose text comes back blank ([main.py line 225](https://github.com/RapidAI/RapidOCR/blob/main/python/rapidocr/main.py)), then every line scoring under 0.5 (lines 407-412) [V].
- RapidOCR shrinks pages to 2,000 pixels on the long side and stops at 1,000 text candidates ([config.yaml](https://github.com/RapidAI/RapidOCR/blob/main/python/rapidocr/config.yaml)) [V]. A4 at 300 dpi is 3,508 pixels long, so it is read at about 171 dpi.
- PaddleOCR's default pipeline flattens the page first, detects text on the flattened image and returns those polygons [unconverted](https://github.com/PaddlePaddle/PaddleX/blob/develop/paddlex/inference/pipelines/ocr/pipeline.py) (lines 362-367 and 494) [V]. It does keep low-scoring lines by default [V].
- docTR 1.2.0 [changed its confidence values](https://github.com/mindee/doctr/releases): "thresholds tuned on v1.1.0 confidences may need to be adjusted" [V].

### Cited findings: network behaviour

| Component | When it contacts a server | How to stop it |
|---|---|---|
| ONNX Runtime 1.31+ official Windows builds | Sends events ["to Microsoft's telemetry backend over HTTPS"](https://github.com/microsoft/onnxruntime/blob/v1.32.0/docs/Privacy.md); "turned **ON** by default in the official builds" [V] | Build with `--no_telemetry`, or set `ORT_DISABLE_TELEMETRY=1` before it starts. The API switch may be too late for the first event [V] |
| ONNX Runtime up to 1.30 on Windows | [Windows event tracing only](https://github.com/microsoft/onnxruntime/blob/v1.30.0/docs/Privacy.md); Windows may forward events, subject to user consent [V] | 1.30.0 is the newest such version [on PyPI](https://pypi.org/project/onnxruntime/) [V] |
| OpenVINO | Conversion and quantisation tools: ["collected by default"](https://docs.openvino.ai/2026/about-openvino/additional-resources/telemetry.html) via Google Analytics. Inference is not on the listed tools [V] | `opt_in_out --opt_out`; convert models on a build machine |
| PaddleOCR | [Downloads models](https://github.com/PaddlePaddle/PaddleX/blob/develop/paddlex/inference/utils/official_models.py) when no folder is given, after a connectivity check [V] | Pass every model folder; set `PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK` |
| RapidOCR | Downloads if a model is missing or its hash differs. Can also fetch a default Chinese dictionary when none is supplied [V] | Set `model_path` and `rec_keys_path` |
| docTR, OnnxTR, EasyOCR | First use of a pretrained model [V] | Local paths or pre-filled cache; EasyOCR `download_enabled=False` |
| Tesseract | Only when [built with libcurl](https://github.com/tesseract-ocr/tesseract/blob/main/src/api/baseapi.cpp) and given a URL as the file name [V] | Pass image data from memory |

### Cited findings: file safety

- EasyOCR loads pickles with [`weights_only=False`](https://github.com/JaidedAI/EasyOCR/blob/master/easyocr/recognition.py) [V]. Pickle files can run code when loaded; ONNX and safetensors files do not carry code [U, general knowledge].
- Parsers still have bugs. Tesseract 5.5.6 fixes crashes from crafted images and models and says ["All users should update"](https://github.com/tesseract-ocr/tesseract/releases) [V]. PaddlePaddle lists [23 advisories for 2023](https://github.com/PaddlePaddle/Paddle/blob/develop/security/README.md), including command injection [V].

### Inferences

- Set RapidOCR's `text_score` to 0, raise `max_side_len`, and patch line 225 so blank boxes become "unread region: review".
- Turn off PaddleOCR's flattening, or invert it before drawing any redaction.
- Block the OCR process at the Windows firewall and confirm with a traffic capture. I read the telemetry documentation but did not observe the traffic.

## 4. CPU speed and memory

### Takeaway

PP-OCRv6 small took roughly 0.6-2.7 seconds per page on the server processors tested, so it should be workable on office PCs. Your own benchmarks should decide that. The medium model and full layout pipelines look too slow for whole bundles.

### Cited findings

| Setup | Published figure | Source |
|---|---|---|
| PP-OCRv6 medium / small / tiny, ONNX Runtime, Xeon 8350C | 3.31 / 0.61 / 0.22 s per image | [Baidu](https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/algorithm/PP-OCRv6/PP-OCRv6.en.md) [S] |
| Same, OpenVINO | 1.40 / 0.59 / 0.20 s | Same [S] |
| PP-OCRv6 small via RapidOCR, 4 cores | 2.69 s per page (median); 0.65 pages/s | [Datalab](https://github.com/datalab-to/indra/blob/main/docs/benchmarks.md) [S] |
| Tesseract 5, same test | 5.5 s per page (Latin model, median); 0.78 pages/s | Same [S] |
| PP-StructureV3, same test | 41 s per page (median) | Same [S] |
| PP-OCRv6 small / Tesseract, one core, mixed pages | 1.96 / 0.75 s per page | [LlamaIndex](https://arxiv.org/html/2611.38018) [S] |
| OnnxTR / docTR / EasyOCR / Tesseract / PaddleOCR 3.7 defaults, i7-14700K | 0.60 / 1.01 / 1.83 / 0.38 / 10.53 s per page | [OnnxTR](https://github.com/felixdittrich92/OnnxTR) [S] |
| PP-OCRv5 mobile / server peak memory | 2.2 / 4.0 GB, using about 10 cores | [Baidu](https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5.en.md) [S] |

Accuracy in the same comparisons: Datalab scored PP-OCRv6 small 35.8 for text against Tesseract's 19.3 [S]. LlamaIndex measured 3.4% CER for PP-OCRv6 medium and 6.4% for Tesseract on 2,165 historical pages [S]. Both vendors sell competing products.

### Inferences

- At 0.65 pages per second, 20,000 scanned pages take about 8.5 hours. At 10.5 seconds per page they take about 58 hours.
- Use small for every page and medium only for difficult regions.

## 5. Handwriting recognisers

### Takeaway

No model with commercially usable weights is accurate enough to trust on handwritten names. Use one only to give reviewers a hint, never to decide that a region contains no name.

### Cited findings: independent tests

| Model | English handwriting, CER / WER ([benchmark](https://arxiv.org/html/2608.18586), Table 5) [V] | Name fields, surname / forename CER ([443 real entries](https://arxiv.org/html/2606.05018), Table I) [V] |
|---|---|---|
| Qwen3-VL-8B | 16.4 / 28.4% | 29.6 / 23.3% |
| Qwen3-VL-2B | Not tested | 47.9 / 37.5% |
| TrOCR | Not tested | 30.8 / 35.6% |
| PaddleOCR (paper does not state the version) | Not tested | 72.1 / 68.0% |
| Tesseract | Not tested | 79.3 / 78.6% |
| DeepSeek-OCR | 39.8 / 64.1% | Not tested |
| GOT-OCR2 | 43.2 / 70.3% | Not tested |
| PaddleOCR-VL | 47.5 / 72.1% | Not tested |

- The name-field paper is inconsistent: its abstract gives 29.6% for first names, while Table I lists that figure under surnames [V].
- Models collapse on unfamiliar handwriting. CER of 5.8-15% on the IAM test set rose to [28.6-49.1%](https://arxiv.org/html/2411.17332v2) for models trained on other collections [V].
- Baidu's own test scores PP-OCRv6 medium at 67.8% of English handwritten lines fully correct, and small at 61.1% [S].

### Cited findings: weights that could be shipped

| Model | Weights licence | CPU evidence | Notes |
|---|---|---|---|
| PP-OCRv6 medium | Apache-2.0 [V] | Section 4 | First pass only |
| [TitanOCR reader](https://huggingface.co/aravsaxena884/titanocr-handwriting-qwen35-08b-a4-gguf), 0.8B | Apache-2.0; fine-tuned only on CC BY 4.0 data [V] | 1.9 s per line (median), 2 threads, Apple M5 [S] | Claims 11.7% CER on 300 GNHK lines against 22.8% for PP-OCRv5 [S]. Supplied grammar allows no macrons [V] |
| [Handwriting OCR 2B](https://huggingface.co/TechDCrypt/handwriting-ocr-2b) | Apache-2.0; some training data private [V] | About 8 s per page, 6 threads, Apple M5 Pro, 4 GB RAM [S] | 30% WER on 50 GNHK pages [S]. "It gives no confidence score"; weak on "rare proper nouns" [V] |
| [Qwen3-VL-2B](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) / 8B | Apache-2.0 [V] | None found for the 8B model | The 2B model is the base of the row above |
| [TrOCR base](https://huggingface.co/microsoft/trocr-base-handwritten) | MIT tag. [Large](https://huggingface.co/microsoft/trocr-large-handwritten) and small have **no** licence tag [V] | None found | Reads one line crop, no boxes. Trained on IAM, which is non-commercial |
| [LightOnOCR-3-0.8B](https://huggingface.co/lightonai/LightOnOCR-3-0.8B), [granite-docling-v2-500m](https://huggingface.co/ibm-granite/granite-docling-v2-500m) | Apache-2.0 [V] | None found | No independent handwriting result found |
| [olmOCR-2-7B](https://huggingface.co/allenai/olmOCR-2-7B-1025), [Florence-2](https://huggingface.co/microsoft/Florence-2-base/blob/main/LICENSE), [DeepSeek-OCR](https://huggingface.co/deepseek-ai/DeepSeek-OCR) | Apache-2.0 / MIT / MIT [V] | Too large, or none found | olmOCR-2 is 15.8 GB [V] |

**Licence traps**

- **dots.ocr** is tagged MIT but ships an [agreement](https://huggingface.co/dots-studio/dots.ocr) under which "It is prohibited to use the Model Materials to process,or extract infer sensitive personal data" without consents and anonymisation [V]. It also bars processing images of criminal activities [V]. That conflicts with criminal disclosure.
- **[Nanonets-OCR2-3B](https://huggingface.co/nanonets/Nanonets-OCR2-3B)** has no licence tag, and its base model is under a [non-commercial research licence](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE) [V].
- **GOT-OCR2** has an Apache-2.0 [card](https://huggingface.co/stepfun-ai/GOT-OCR2_0), but its GitHub page shows a non-commercial data licence [V].
- **[HunyuanOCR](https://huggingface.co/tencent/HunyuanOCR)** excludes the EU, UK and South Korea. **[MinerU2.5](https://huggingface.co/opendatalab/MinerU2.5-2509-1.2B)** is AGPL-3.0 [V].

### Inferences

- An 8B model is not practical on a four-core laptop. At 1.9 seconds per line, even the 0.8B reader needs most of a minute for a full handwritten page.
- Benchmark the TitanOCR reader against PP-OCRv6 medium before spending effort on TrOCR.

### Gaps

- No published CPU timing for TrOCR, no independent test of the two small CPU models, and no handwriting result for te reo Māori.

## 6. Handwriting datasets

### Takeaway

GNHK is the best public fit. IAM, CVL, IMGUR5K and RIMES are non-commercial, so treat them as off limits for evaluating this product.

### Cited findings

"Evaluate" and "Redistribute" are my reading of each licence.

| Dataset | Published licence | Evaluate a commercial product? | Redistribute samples in a repo? | Notes |
|---|---|---|---|---|
| [GNHK](https://github.com/GoodNotes/GNHK-dataset) | CC BY 4.0 [V] | Yes | Yes, with attribution | Modern English phone photos. Models above trained on its training half, so test on the other half |
| [HierText](https://github.com/google-research-datasets/hiertext) | CC BY-SA 4.0 [V] | Yes | Yes, share-alike | Marks handwritten text; useful for testing missed text |
| [MHNBC](https://data.mendeley.com/datasets/tgdjmwf2kc/1) | CC BY 4.0 [V] | Yes | Yes, with attribution | Published 22 Dec 2026; real and font-generated English |
| [Bentham](https://zenodo.org/records/44519), [ICDAR 2015 set](https://zenodo.org/records/248733) | CC BY 4.0; Bentham's description adds "for research purposes" [V] | Yes, on the licence field | Yes, with attribution | Historical English |
| [READ / ICFHR 2016](https://zenodo.org/records/1297399) | CC BY 4.0 [V] | Yes | Yes, with attribution | Early modern German |
| [Lausanne censuses](https://zenodo.org/records/7780712) | CC BY 4.0 [V] | Yes | Yes, with attribution | Nineteenth-century French records with names |
| [Kaggle handwritten names](https://www.kaggle.com/datasets/landlord/handwriting-recognition) | CC0, as declared by the uploader [V] | Licence allows it | Licence allows it; I would not | 413,823 names "collected through charity projects"; source unclear, possibly real people |
| [NIST SD19](https://www.nist.gov/srd/nist-special-database-19) | None on the page. The US catalogue points to NIST's [general statement](https://www.nist.gov/open/license): NIST staff works are generally free of copyright in the US, "may be subject to foreign copyright", and need acknowledgement [V] | Probably, with acknowledgement | Ask NIST first: its Standard Reference Data can be copyrighted | Hand-printed characters and form fields |
| [IAM](https://fki.tic.heia-fr.ch/databases/iam-handwriting-database) | "non-commercial research purpose only" [V, archived copy] | No | No | Registration required |
| [CVL](https://zenodo.org/records/1492267) | CC BY-NC 4.0 (3.0 on its own site) [V] | No | No | |
| [IMGUR5K](https://github.com/facebookresearch/IMGUR5K-Handwriting-Dataset) | CC BY-NC 4.0 [V] | No | No | Images stay on Imgur |
| [RIMES](https://zenodo.org/records/10812725) | CC BY-NC 4.0 [V] | No | No | French |
| [HANA](https://www.kaggle.com/datasets/sdusimonwittrock/hana-database) | CC BY-NC-SA 4.0 [V] | No | No | Danish names; only its code is MIT |
| [Washington](https://zenodo.org/records/25323940) | CC BY-NC 4.0 [V] | No | No | Historical |
| [BRUSH](https://github.com/brownvc/decoupled-style-descriptors) | Non-commercial, including models trained on it [V] | No | No | |
| [CENSUS-HWR](https://arxiv.org/abs/2305.16275) | None in the paper; download site failed twice | Not until licensed | No | US census words |

- **Relabelling trap:** [Teklia/IAM-line](https://huggingface.co/datasets/Teklia/IAM-line) on Hugging Face is tagged MIT, although it is IAM data [V]. Check the original terms, not the mirror's tag.
- [FUNSD](https://guillaumejaume.github.io/FUNSD/work/), a common scanned-forms test set, is also "solely for non-commercial, research and educational purposes" [V].

### Inferences

- Commission a small private set: consenting writers copying invented New Zealand names, including macrons. I found no public set that covers this.

## 7. Tools for simulating damaged documents

| Tool | Licence | State |
|---|---|---|
| [Augraphy](https://github.com/sparkfish/augraphy) 8.2.6 | [MIT](https://github.com/sparkfish/augraphy/blob/dev/LICENSE) [V] | Best fit (ink, paper, fax and scan effects) [U]. Last release Dec 2023 [V] |
| [docTR transforms](https://github.com/mindee/doctr/blob/main/doctr/transforms/modules/pytorch.py) | Apache-2.0 [V] | Maintained: shadow, glare, perspective, JPEG and low resolution [V] |
| [genalog](https://github.com/microsoft/genalog) 0.1.0 | MIT [V] | Last release 2021; badges list Python 3.6-3.8 and Linux [V] |
| [TRDG](https://github.com/Belval/TextRecognitionDataGenerator) 1.9.0 | MIT [V] | Makes text-line images; released Nov 2026 [V] |
| [Albumentations](https://github.com/albumentations-team/albumentations) 2.0.8 | MIT [V] | Archived. **Successor AlbumentationsX is AGPL-3.0 or paid** [V] |
| [DocCreator](https://github.com/DocCreator/DocCreator) | LGPL-3.0 [V] | Separate C++ program |
| [ocrodeg](https://github.com/NVlabs/ocrodeg) | "BSD-style" in `setup.py`, but the LICENSE file is missing [V] | Avoid until clarified |
| [NoisyOffice](https://archive.ics.uci.edu/dataset/318/noisyoffice) (images) | CC BY 4.0 [V] | Sample noisy office documents |

All of these belong in the test tooling, not the product.

## 8. Does confidence reveal errors or missed text?

### Takeaway

Partly for errors, not at all for missed text. A score exists only for text the engine found.

### Cited findings

- Calibration varies widely. Average gap between stated confidence and actual accuracy ([2024 study](https://arxiv.org/html/2409.04117), Table 2): docTR 2.5-5.4 points, EasyOCR 10.3-17.4, PaddleOCR 11.5-22.6 [V]. These versions predate PP-OCRv5.
- A Dutch national library study of 2,000 newspapers found reliability ["largely dependent on the way the engine has been configured"](https://lab.kb.nl/node/344), and that the measure must be recalculated for each setup [V, authors' summary].
- Baidu's paper reports that PP-OCRv5 ["exhibits missed detections"](https://arxiv.org/html/2606.13108) on business cards [V].
- Tesseract 5.5.5 ["finds more text"](https://github.com/tesseract-ocr/tesseract/releases), including text at the edge of the image; 5.5.6 stops treating faint print as a picture [V]. Earlier versions therefore missed such text.
- On historical pages, measured recall was 0.98 for PP-OCRv6 medium and [0.92 for Tesseract](https://arxiv.org/html/2611.38018) (Table 8) [S].
- Small crop changes alter the reading. PP-OCRv6 medium gave the same text across crop margins for only [75.3% of samples](https://arxiv.org/html/2606.13108) (Table 8) [S].
- Vision-language models fail differently: on degraded pages they produce ["fluent yet incorrect text without signaling uncertainty"](https://iclr.cc/virtual/2026/poster/10006400) [V, abstract].

### Inferences

- Add a check that uses no OCR: find ink on the page that no text box covers, and flag it for review.
- Run two detectors of different design and review any region found by only one.
- Read doubtful lines twice with different crop margins. Disagreement is a cheap warning sign that does not depend on the engine's own score.
- Log every dropped, blank or low-scoring region. A page with no detected text must never pass as "nothing to redact".

## 9. Not verified

- Weight licences for docTR's own downloads and for EasyOCR; training data for either.
- Whether a model trained on non-commercial data (TrOCR on IAM) carries that restriction. This is an open legal question.
- ONNX Runtime telemetry: read in the documentation, not seen on the wire.
- PP-OCRv6's own confidence calibration: no published figure found.
- NIST SD19: whether NIST claims copyright in it, in the United States or abroad.
- Nothing further on macrons: the two PP-OCRv5 Latin files in section 2 were later confirmed to be different models.
