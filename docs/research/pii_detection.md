# Local PII and entity detection for an offline legal redaction product

> **Research note, 24 December 2026: background and sources.** Where it differs from the main documents in `docs/`, follow those. They include later tests. See the [index](README.md) for what the tags mean and what has been overtaken.

Checked 2026-12-24. Each tag links to its source. **[V]** = I opened the primary source. **[S]** = secondary source, or a search excerpt of a page I could not open. **[U]** = unverified. "Vendor" marks self-reported results. Pages were read through a tool that returns extracted text, so re-check quoted licence wording in the original before relying on it. Nothing was installed or run.

## 1. Frameworks: is Presidio worth a dependency?

### Takeaway
No. Use Presidio as a design reference and benchmark baseline, not as the runtime core. It has no New Zealand recognisers and no fuzzy known-person matching, and several defaults skip or drop results quietly, which is the wrong direction of failure here.

### Cited Findings

**Presidio status and features**
- It is no longer a Microsoft project. It moved to a community organisation, Data Privacy Stack [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/docs/project_transition.md), and is "not an official product of any company and comes with no warranty or SLA" [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/docs/faq.md).
- presidio-analyzer 2.2.366, MIT, Python 3.11 to 3.14 [V](https://pypi.org/pypi/presidio-analyzer/json). Last push 2026-12-23; 454 open issues [V](https://api.github.com/repos/data-privacy-stack/presidio).
- Default engine is spaCy `en_core_web_lg`. The default config ignores the `ORGANIZATION` label [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/conf/default.yaml).
- **No New Zealand recognisers**: 18 country folders, none for NZ [V](https://api.github.com/repos/data-privacy-stack/presidio/contents/presidio-analyzer/presidio_analyzer/predefined_recognizers/country_specific). Australian ones exist but are off by default [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/conf/default_recognizers.yaml). Default phone regions omit NZ [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/phone_recognizer.py).
- Context words near a match add 0.35 to its score, with a 0.4 floor [V](https://presidio.dataprivacystack.org/tutorial/06_context/).
- Offsets are character positions. An optional text normaliser maps results back to the original text [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/analyzer_engine.py).
- Custom recognisers can be regex, deny-list or code. Deny lists are exact, case-insensitive, whole-token matches [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/pattern_recognizer.py).
- Image redactor: "still in beta and not production ready" [V](https://presidio.dataprivacystack.org/image-redactor/), and it requires an Azure SDK package [V](https://pypi.org/pypi/presidio-image-redactor/json).

**Defaults that fail quietly or touch the network**
- A regex that runs past 60 s is logged and skipped; analysis continues [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/pattern_recognizer.py).
- A match that fails validation is dropped (same file). The email recogniser validates through `tldextract` [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/predefined_recognizers/generic/email_recognizer.py).
- `tldextract` "fetches the latest Public Suffix List on first use" unless given `suffix_list_urls=()` [V](https://raw.githubusercontent.com/john-kurkowski/tldextract/master/README.md).
- Missing spaCy models are downloaded at load [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py).
- Results whose offsets cannot be mapped back are skipped with a warning [V](https://raw.githubusercontent.com/data-privacy-stack/presidio/main/presidio-analyzer/presidio_analyzer/analyzer_engine.py).
- Optional decision traces (off by default) write input text to logs [V](https://presidio.dataprivacystack.org/analyzer/decision_process/).

**Measured results for default Presidio**

| Test | Presidio | Comparator |
|---|---|---|
| Court cases: direct-identifier entities fully masked | 0.460 | 0.940, RoBERTa NER [V](https://arxiv.org/html/2202.00443) |
| 40 CVs: documents with at least one leak | 39 | 13, GLiNER2-PII plus rules [V](https://github.com/ammarisme/cv-pii-bench) (author-run) |
| 100 synthetic résumés: median latency | 37.6 ms | 13.5 ms, spaCy NER-only plus regex, same 100% recall [V](https://arxiv.org/html/2611.07633) |

**Other frameworks**
- spaCy 3.8.21 (9 Dec 2026): MIT, Windows x64 and ARM64 wheels [V](https://pypi.org/project/spacy/).
- Stanza 1.15.1: Apache-2.0, requires PyTorch [V](https://pypi.org/pypi/stanza/json). It checks for model updates at start-up unless `download_method=None` [V](https://stanfordnlp.github.io/stanza/download_models.html).
- Flair 0.15.1 (Feb 2025): MIT code, heavy dependency list including boto3 and gdown [V](https://pypi.org/pypi/flair/json).
- scrubadub 2.0.1: last release Sept 2023, pins an old textblob, conflicting licence metadata [V](https://pypi.org/pypi/scrubadub/json).
- Phileas (Philterd): Apache-2.0, Java 25, includes PDF redaction [V](https://github.com/philterd/phileas). Its .NET port offers dictionaries with "optional fuzzy matching" and PDF redaction, but has 5 stars, 124 open issues and no releases [V](https://github.com/philterd/phileas-dotnet). The unrelated UCSF Philter is BSD-3 and clinical [V](https://github.com/BCHSI/philter-ucsf).

**Telemetry trap in the inference layer**
- ONNX Runtime: "Telemetry is turned **ON** by default in the official builds", sent to Microsoft "over HTTPS". Set `ORT_DISABLE_TELEMETRY=1` before initialisation, or build with `--no_telemetry` [V](https://raw.githubusercontent.com/microsoft/onnxruntime/main/docs/Privacy.md). Since v1.31.0, "Supported native builds now default to 1DS telemetry" [V](https://github.com/microsoft/onnxruntime/releases/tag/v1.31.0). This affects any ONNX component, including OCR.
- Hugging Face libraries also collect telemetry by default. `HF_HUB_DISABLE_TELEMETRY=1` and `HF_HUB_OFFLINE=1` stop it [V](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables).

### Inferences
- **For Presidio:** MIT, active, tested AU/UK validators, offset-safe normalisation, explanation objects useful for audit, regex timeouts, a no-op NLP engine. The one direct comparison found says it "still has its place" where checksums, context scoring or languages matter [V](https://arxiv.org/html/2611.07633).
- **Against:** the features this product needs most (NZ identifiers, aliases, initials, OCR-tolerant matching, page-level failure states) must be written anyway. Most safety-relevant defaults would need overriding. It brings spaCy, tldextract and a Python runtime.
- **Suggested use:** borrow the recogniser interface, context boost and explanation object. Copy selected MIT validators with attribution. Run Presidio in CI as a comparison baseline.
- On OCR text, a failed checksum or domain check should lower confidence or flag for review, never discard.

### Gaps
- No published Presidio test on scanned NZ legal documents.
- **Overtaken:** a secondary source gave 1 July 2026 for a second NZ health number format [S](https://en.wikipedia.org/wiki/NHI_Number). Health New Zealand has moved it to 1 July 2027 ([nz_formats_and_law.md](nz_formats_and_law.md)). The official page would not open, so check HISO 10046 before writing a recogniser.

## 2. Models: licence, size, speed, recall

### Takeaway
Several permissively licensed models now fit on a laptop, but none has published recall good enough to run without human review. Best candidates to test are the small Knowledgator GLiNER PII models (ONNX supplied) and GLiNER2-PII, with OpenAI Privacy Filter as an optional slow second opinion. Full-pass local LLMs are not realistic on CPU.

### Cited Findings

"SPY legal" is exact-match recall on synthetic legal questions.

| Model | Weights licence, quoted | Size; input limit (tokens or words) | Recall evidence |
|---|---|---|---|
| spaCy sm / md / lg / trf 3.8 (English) | "MIT"; OntoNotes listed as "commercial (licensed by Explosion)" [V](https://raw.githubusercontent.com/explosion/spacy-models/master/meta/en_core_web_lg-3.8.0.json) | lg [382 MB](https://github.com/explosion/spacy-models/releases/tag/en_core_web_lg-3.8.0), trf [436 MB](https://github.com/explosion/spacy-models/releases/tag/en_core_web_trf-3.8.0) | PERSON on own test: [.903](https://raw.githubusercontent.com/explosion/spacy-models/master/meta/en_core_web_sm-3.8.0.json) / [.919](https://raw.githubusercontent.com/explosion/spacy-models/master/meta/en_core_web_md-3.8.0.json) / .934 / [.968](https://raw.githubusercontent.com/explosion/spacy-models/master/meta/en_core_web_trf-3.8.0.json) [V] |
| GLiNER `urchade/*-v2` and `-v2.1` | "apache-2.0". **v0 and v1 are "cc-by-nc-4.0"** [V](https://huggingface.co/urchade/gliner_large-v2.1) | 166M to 459M parameters | See PII variants |
| `urchade/gliner_multi_pii-v1` (6 languages) | "License: apache-2.0" [V](https://huggingface.co/urchade/gliner_multi_pii-v1) | [1.16 GB](https://huggingface.co/api/models/urchade/gliner_multi_pii-v1/tree/main?recursive=true), pickle only; [384](https://huggingface.co/urchade/gliner_multi_pii-v1/raw/main/gliner_config.json) | SPY legal .31 [V](https://arxiv.org/html/2605.09973) |
| `knowledgator/gliner-pii-base-v1.0` | "License: apache-2.0" [V](https://huggingface.co/knowledgator/gliner-pii-base-v1.0) | ONNX uint8 [197 MB](https://huggingface.co/api/models/knowledgator/gliner-pii-base-v1.0/tree/main?recursive=true); [2,048](https://huggingface.co/knowledgator/gliner-pii-base-v1.0/raw/main/gliner_config.json) | .83 synthetic (vendor) |
| `knowledgator/gliner-pii-edge-v1.0` | "apache-2.0" [V](https://huggingface.co/api/models?search=gliner&sort=downloads&direction=-1&limit=60&full=false) | ONNX uint8 [46 MB](https://huggingface.co/api/models/knowledgator/gliner-pii-edge-v1.0/tree/main?recursive=true); [2,048](https://huggingface.co/knowledgator/gliner-pii-edge-v1.0/raw/main/gliner_config.json) | .72 synthetic (vendor) [V](https://huggingface.co/knowledgator/gliner-pii-base-v1.0) |
| GLiNER2-PII, `fastino/gliner2-privacy-filter-PII-multi` (7 European languages, 42 types) | "apache-2.0" [V](https://huggingface.co/fastino/gliner2-privacy-filter-PII-multi) | [1.23 GB](https://huggingface.co/api/models/fastino/gliner2-privacy-filter-PII-multi/tree/main?recursive=true), no ONNX in repo | SPY legal [.72](https://arxiv.org/html/2605.09973) to .75 (vendor) |
| `nvidia/gliner-PII` (English) | "Models are commercially usable." [V](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/) Requires a Notice file; ends if guardrails are bypassed | [570M parameters](https://huggingface.co/nvidia/gliner-PII); [384](https://huggingface.co/nvidia/gliner-PII/raw/main/gliner_config.json) | SPY legal .43 (rival's test) [V](https://arxiv.org/html/2605.09973) |
| `openai/privacy-filter` (Apr 2026, "Primarily English") | "Permissive Apache 2.0 license: ideal for experimentation, customization, and commercial deployment" [V](https://huggingface.co/openai/privacy-filter) | 2.8 GB; q4 ONNX [917 MB](https://huggingface.co/api/models/openai/privacy-filter/tree/main?recursive=true); 128,000 | SPY legal [.64](https://arxiv.org/html/2605.09973) to [.81](https://arxiv.org/html/2608.02616), depending on study |
| `perplexity-ai/PII-Tracer` (Jul 2026) | "License: mit" [V](https://huggingface.co/perplexity-ai/PII-Tracer) | 0.6B parameters; 4,096 | Chat characters .83 (vendor) [V](https://arxiv.org/html/2609.22200) |
| `OpenMed-PII-SuperClinical-Small-44M` | "License: apache-2.0" [V](https://huggingface.co/OpenMed/OpenMed-PII-SuperClinical-Small-44M-v1) | 44M parameters; 384 | .95 own test; on chat [.90 at .14 precision](https://arxiv.org/html/2609.22200) |
| `bardsai/eu-pii-anonimization-multilang` | "License: apache-2.0" [V](https://huggingface.co/bardsai/eu-pii-anonimization-multilang) | INT8 ONNX included | Card warns OCR noise reduces recall |
| `Protegrity/protegrity-pii` (Nov 2026) | "a slightly modified version of Apache 2.0" [V](https://huggingface.co/Protegrity/protegrity-pii). Licence file needs login; **changes unread** | 1.1 GB; 512 | SPY .89 (vendor) |
| `cisco-ai/pii-scanner` (Dec 2026) | "Apache 2.0" [V](https://huggingface.co/cisco-ai/pii-scanner) | 141M parameters; 512 | **Does not detect names or addresses.** Must run repo code |
| Piiranha v1 | **"cc-by-nc-nd-4.0"** [V](https://huggingface.co/iiiorg/piiranha-v1-detect-personal-information) | 256 | Surname .78. Unusable |
| `dslim/bert-base-NER` | "License: mit" [V](https://huggingface.co/dslim/bert-base-NER) | Not stated | .92 on Reuters news |

Other traps: `Babelscape/wikineural-multilingual-ner` is cc-by-nc-sa-4.0 and Flair's popular NER weights carry no licence tag [V](https://huggingface.co/api/models?filter=token-classification&search=ner&sort=downloads&direction=-1&limit=40). `eternisai/Anonymizer-4B` is cc-by-nc-4.0 [V](https://huggingface.co/eternisai/Anonymizer-4B).

**Speed.** The last column is my extrapolation: 20,000 pages at 400 words, one process, on the publisher's hardware rather than ours. Order of magnitude only.

| Detector | Published CPU speed | 20,000 pages |
|---|---|---|
| spaCy lg / trf | 10,014 / 684 words per s [V](https://spacy.io/usage/facts-figures) | 13 min / 3.2 h |
| Stanza / Flair | 878 / 323 words per s (same page) | 2.5 h / 6.9 h |
| Presidio + spaCy lg | 40 ms per 1,000 characters [V](https://github.com/gabrielkpo/alias/pull/12) (one developer, Mac) | 32 min |
| GLiNER multi PII, PyTorch | 374 ms per 1,000 characters (same) | 5 h |
| OpenAI Privacy Filter | 286 tokens per s, M4 Mac mini [V](https://docs.rs/crate/privacy-filter-rs/0.1.0) (third party) | 10 h |
| 3B LLM | 36 tokens per s reading, 7.8 writing, 12-core i7 laptop [V](https://www.secondtalent.com/resources/run-small-language-model-on-laptop-without-gpu/) | 82 h reading alone |

**Failure modes that matter**
- GLiNER cuts text beyond its limit and issues only a Python warning [V](https://raw.githubusercontent.com/urchade/GLiNER/main/gliner/data_processing/processor.py).
- Overlapping windows matter: PII-Tracer's recall on inputs over 10,000 characters rose from .687 to .975 with them [V](https://arxiv.org/html/2609.22200).
- OpenAI lists "uncommon personal names, regional naming conventions, initials" as likely misses [V](https://huggingface.co/openai/privacy-filter). It covers eight categories only.
- `pytorch_model.bin` files are pickles, which can execute code on load [V](https://huggingface.co/docs/hub/security-pickle).
- LLMs as detectors: Qwen2.5-3B fell from .917 to .787 recall on messier text, with 2.5% unparseable output [V](https://arxiv.org/html/2609.03464). Qwen2.5-14B reached 94% against GLiNER's 88% on 50 synthetic legal prompts [V](https://arxiv.org/html/2501.10915v1).

### Inferences
- Run the known-person register and regex on every page, a compact NER model on every page, and any heavier model as an optional overnight pass.
- Take the union of detectors. False positives cost review time; false negatives leak.
- Chunk with overlap, and assert that every character was scored. Treat a truncation warning as a page failure.
- Ship ONNX or safetensors files only, pinned by hash, with no remote code.

### Gaps
- No independent CPU benchmark on a 4-core laptop for any of these models.
- No published recall on scanned legal text for any of them.

## 3. Fairness and fit: names, OCR noise, casing

### Takeaway
Evidence points to materially worse recall on Indigenous and Asian/Pacific names, OCR noise and unusual casing. I found no published recall figure for Māori or Pacific names, so this has to be measured in-house.

### Cited Findings

**Names**
- Entity F1 by region, news text. "Indigenous" (Oceania and Canada) scored lowest for every model [V](https://arxiv.org/html/2404.13465v1):

| Model | Indigenous | Asia |
|---|---|---|
| spaCy sm | 41.9 | 60.1 |
| spaCy trf | 67.6 | 79.2 |
| Flair large | 80.8 | 86.9 |

- That corpus has only 20 Indigenous New Zealand articles [V](https://github.com/stanfordnlp/en-worldwide-newswire). Stanza has used a mix of it and OntoNotes for its default English NER since v1.7.0 [V](https://github.com/stanfordnlp/stanza/releases/tag/v1.7.0).
- Missed names, Asian/Pacific Islander versus White: AWS 38% v 25%, Google 51% v 19%, Presidio 29% v 26%. Short names fared worst [V](https://ar5iv.arxiv.org/html/2205.04505). Pacific names are not separated out.
- A 2026 New Zealand thesis reports spaCy labelling te reo Māori terms as organisations [S](https://arxiv.org/abs/2604.15744) (search excerpt; I could not find the passage in the text I could load).
- For text in te reo Māori, zero-shot XLM-R large scored 30.3 F1, or 53.0 with projected training data [V](https://arxiv.org/html/2211.15613).

**OCR, casing and layout**
- Person-name F1 fell from 0.87 on the best OCR band to 0.63 on the worst [V](https://www.scitepress.org/Papers/2020/91690/pdf/index.html).
- A survey cites a 30-point F-score loss as character error rose from 7% to 20% [V](https://arxiv.org/html/2109.11406). Excerpts of the original study give different error ranges, so treat it as directional.
- On page images, Tesseract failed to recover 17.9% of critical identifiers before detection began, and Textract 14.6% [V](https://arxiv.org/html/2609.02207).
- Older cased models collapse on case changes: ELMo went from 92.0 F1 to 34.8 lower-cased and 71.6 upper-cased. Training on mixed casing recovered most of it [V](https://ar5iv.labs.arxiv.org/html/1911.05241).
- OpenAI's own adversarial tests: recall .631 with altered spacing and .812 with line breaks [V](https://arxiv.org/html/2608.18274v1).

**Māori language resources and data sovereignty**
- I found speech tools [S](https://github.com/nzilbb/papareo), a part-of-speech tagger [S](https://aclanthology.org/2022.computel-1.12) and bilingual corpora [S](https://arxiv.org/pdf/2208.09778), but no te reo Māori NER model.
- Te Hiku Media's Kaitiakitanga License: "You may not use code in this repository or any derivations for commercial purposes" [V](https://raw.githubusercontent.com/TeHikuMedia/Kaitiakitanga-License/tumu/LICENSE.md).
- Māori data is commonly defined as "digital or digitisable information or knowledge" about or from Māori people, language and culture [V](https://libraryguides.waikato.ac.nz/RDM/Maori-Data). Te Mana Raraunga's principles include consent, collective benefit and restrictions [S](https://www.auckland.ac.nz/en/research/research-resources/research-data/research-data-policies-ethics-requirements/maori-data-sovereignty.html).
- Government guidance for business advises against using Māori data for AI training without explicit permission [S](https://data.govt.nz/leadership/centre-for-data-ethics-and-innovation/guidance/maori-data-and-ai-guidance-for-business). An October 2025 iwi-led AI framework stresses prior consent [S](https://www.rnz.co.nz/news/national/577327/iwi-leaders-unveil-ai-safeguards-to-protect-maori-data).
- Double vowels in personal, family, hapū or iwi names may be kept instead of macrons, by the owner's preference [S](https://thespinoff.co.nz/atea/13-10-2017/get-your-macron-on-a-guide-to-writing-maori-the-right-way).

### Inferences
- If spaCy tags a Māori name as an organisation, default Presidio discards it. Keep ORG and LOCATION hits as review candidates.
- Generate macron, plain and double-vowel variants for every registered name.
- Do not scrape Māori name lists or corpora for training or bundling. A register typed in by the user for each matter avoids most of this.
- Run case-normalised and line-joined copies of the text as extra passes, with offset maps.

### Gaps
- No recall data for Māori, Samoan, Tongan or other Pacific names.
- I did not establish whether any Māori data governance document binds a private vendor. Seek Māori advice before any training.

## 4. Matching libraries for a known-person register

### Takeaway
RapidFuzz, an Aho-Corasick library and RE2 cover the need with permissive licences and Windows wheels. Avoid Levenshtein, Unidecode, fuzzywuzzy and abydos, which are GPL.

### Cited Findings

| Library | Licence | Windows wheels | Notes |
|---|---|---|---|
| RapidFuzz 4.0.1 | MIT | x64, ARM64 [V](https://pypi.org/pypi/rapidfuzz/4.0.1/json) | 4.0.0 fixed results "exactly at score_cutoff being dropped" [V](https://raw.githubusercontent.com/rapidfuzz/RapidFuzz/main/CHANGELOG.rst) |
| jellyfish 1.3.0 | MIT | x64, ARM64 [V](https://pypi.org/pypi/jellyfish/1.3.0/json) | Phonetic and Jaro-Winkler [U] |
| **Levenshtein / python-Levenshtein 0.28.0** | **GPL-2.0-or-later** [V](https://pypi.org/pypi/levenshtein/0.28.0/json) | Yes | RapidFuzz replaces it |
| pyahocorasick 2.3.1 | BSD-3-Clause, parts public domain | x64 only [V](https://pypi.org/pypi/pyahocorasick/2.3.1/json) | Runtime depends mainly on text length [V](https://pypi.org/pypi/pyahocorasick/json) |
| ahocorasick-rs 1.0.4 | Apache-2.0 [V](https://pypi.org/pypi/ahocorasick-rs/json) | Not confirmed for 1.0.4 | Overlapping matches |
| regex 2026.12.23 | Apache-2.0 AND CNRI-Python [V](https://pypi.org/pypi/regex/json) | x64, ARM64 [V](https://pypi.org/pypi/regex/2026.12.23/json) | Fuzzy `{e<=1}` and timeouts; **no linear-time guarantee found** |
| google-re2 1.1.20261208 | BSD-3 [V](https://raw.githubusercontent.com/google/re2/main/LICENSE) | x64, ARM64 [V](https://pypi.org/pypi/google-re2/1.1.20261208/json) | Linear time; no look-around or backreferences |
| Splink 5.0.0 | MIT; needs DuckDB and PyArrow [V](https://pypi.org/pypi/splink/json) | Not checked | Links structured records, not text spans [U] |
| **Unidecode 1.4.0** | **GPLv2+** [V](https://pypi.org/pypi/Unidecode/json) | Not checked | Avoid |
| text-unidecode 1.3 | Dual: Artistic or GPL [V](https://pypi.org/pypi/text-unidecode/json) | Not checked | Last release 2019 |
| anyascii 0.3.3 | ISC [V](https://pypi.org/pypi/anyascii/json) | Pure Python | Transliteration |
| PyICU 2.17 | MIT [V](https://pypi.org/pypi/PyICU/json); ICU is Unicode License V3 [V](https://raw.githubusercontent.com/unicode-org/icu/main/LICENSE) | **None** | Probably unnecessary |
| **fuzzywuzzy** / **abydos** | **GPLv2** [V](https://pypi.org/pypi/fuzzywuzzy/json) / **GPLv3+** [V](https://pypi.org/pypi/abydos/json) | Not checked | Avoid |
| python-stdnum 2.2 | LGPL [V](https://pypi.org/pypi/python-stdnum/json) | Not checked | Has NZ IRD and bank account checks |

**Linear-time options for user-supplied regex**
- RE2: "match time is linear in the length of the input string", built to "handle regular expressions from untrusted users without risk" [V](https://raw.githubusercontent.com/google/re2/main/README.md).
- .NET `NonBacktracking`: "guarantees linear-time processing in the length of the input" [V](https://learn.microsoft.com/en-us/dotnet/api/system.text.regularexpressions.regexoptions).
- Rust `regex`: worst case O(m × n) per search, but O(m × n²) when iterating all matches [V](https://docs.rs/regex/latest/regex/).

### Inferences
- Pipeline: normalise with an offset map (Python's `unicodedata` can strip macrons), find exact aliases with Aho-Corasick, then score nearby token windows with RapidFuzz.
- Compile user patterns only with RE2 or an equivalent, and reject unsupported syntax when entered. Add a worker-process timeout. A timeout must mark the page as unprocessed.
- Short names and initials need context rules rather than edit distance, because one edit on a three-letter name matches too much.
- Bundled nickname lists are US-centred [V](https://github.com/carltonnorthern/nicknames), so let users enter aliases.

### Gaps
- I did not verify GPL status across each library's full dependency tree.

## 5. Evaluation data and metrics

### Takeaway
TAB is the best public fit and is MIT-licensed. Most other popular sets are synthetic, US-centred or legally awkward. The headline metric should be whether every mention of a protected person was removed, not token recall.

### Cited Findings

| Corpus | Licence | Usable to evaluate a commercial product? |
|---|---|---|
| TAB: 1,268 European human rights cases, direct/quasi labels, coreference | "The MIT License (MIT)" [V](https://raw.githubusercontent.com/NorskRegnesentral/text-anonymization-benchmark/master/LICENSE.txt) | Yes. Clean digital text, one court |
| SPY: synthetic legal and medical questions | cc-by-4.0 [V](https://huggingface.co/api/datasets/mks-logic/SPY) | Yes, with attribution |
| Nemotron-PII | cc-by-4.0 [V](https://huggingface.co/datasets/nvidia/Nemotron-PII) | Yes. US locale, visible label noise |
| InLegalNER: Indian judgments | MIT [V](https://huggingface.co/api/datasets/opennyaiorg/InLegalNER) | Yes |
| **ai4privacy 300k and 400k** | "granted exclusively for academic research and non-commercial purposes" [V](https://huggingface.co/datasets/ai4privacy/pii-masking-300k/raw/main/LICENSE.md) [V](https://huggingface.co/datasets/ai4privacy/pii-masking-400k/raw/main/license.md) | **No** |
| **ai4privacy open 500k** | Tagged cc-by-4.0, but the README applies Llama terms, including "Llama" in the names of trained models [V](https://huggingface.co/datasets/ai4privacy/open-pii-masking-500k-ai4privacy/raw/main/README.md) | Avoid |
| **OntoNotes and other LDC data** | Non-members may not use it to "develop or test products for commercialization" [V](https://www.ldc.upenn.edu/data-management/using/licensing) | Not without for-profit membership |
| Worldwide English NER | None stated [V](https://github.com/stanfordnlp/en-worldwide-newswire) | Ask the authors |
| LeakageBench: page images | Research use agreement [V](https://arxiv.org/html/2609.02207) | No |
| UK Find Case Law | Excludes "computational analysis" [V](https://caselaw.nationalarchives.gov.uk/open-justice-licence/version/2) | Needs permission |
| NZ judgments | "No copyright exists in respect of judgments or decisions of any New Zealand Court or Tribunal" [V](https://justice.govt.nz/courts/decisions/jdo/jdo-introduction/) | Possibly. Suppression still applies; NZLII restricts scraping [S](https://austlii.community/foswiki/NZResources/NZLIIUserGuide/NZLIIUsagePolicy) |

**Metrics**
- TAB counts an entity as protected "if and only if" all its mentions are masked, and reports direct and quasi-identifiers separately. Presidio's token recall of 0.707 hid a direct-identifier recall of 0.460 [V](https://arxiv.org/html/2202.00443).
- LeakageBench treats a page as unsafe if one identifier is missed. **Every system tested leaked on at least 96.8% of pages** with critical identifiers, at strict box overlap (IoU 0.75). Box or alignment errors were the top cause for seven of nine OCR-based systems [V](https://arxiv.org/html/2609.02207).
- Gold standards miss things too: re-annotating 100 clinical notes confirmed 227 further identifiers [V](https://arxiv.org/abs/2608.17051).
- Humans matched the target labels on context-dependent redactions only 47.7% of the time [V](https://arxiv.org/html/2606.18782).

### Inferences
- Report, in order: protected people with all mentions removed; pages with at least one leak; direct and quasi recall; false positives per page. Break each down by name origin and OCR quality.
- Measure on the exported PDF region, not on detected text, because alignment is a leading cause of leaks.
- Zero misses in n trials gives a 95% upper bound of about 3/n [S](https://en.wikipedia.org/wiki/Rule_of_three_(statistics)). A clean run on 300 documents only shows a miss rate under about 1%.
- Build a synthetic NZ set covering Māori and Pacific names, NZ identifiers, scans, forms and all-caps text.

### Gaps
- No public NZ or criminal-disclosure PII corpus found.
- The LDC catalogue page was down, so OntoNotes' own licence entry was not re-read.

## 6. Re-identification after redaction

### Takeaway
Removing names does not make a document anonymous. Published attacks succeed often enough that the product should say so plainly. Evidence on court text is mixed.

### Cited Findings

| Study | Finding |
|---|---|
| AgentDoxx, 2026 | Presidio masking cut average attacker accuracy only from 75.1% to 62.0%. At least one web-searching model succeeded on 85.3% of masked transcripts [V](https://arxiv.org/html/2610.05586) (synthetic interviews) |
| RAT-Bench, 2026 | Average re-identification risk after Presidio 59%, after GLiNER 69%, against 99% untouched [V](https://arxiv.org/html/2602.12806v1) (synthetic) |
| Charpentier and Lison, ACL 2025 | "as many as 80% of de-identified text spans can be successfully recovered", tests including court rulings; accuracy grows with the attacker's background documents [V](https://arxiv.org/abs/2505.12859) |
| Xin et al., 2025 | A commercial PII tool "fails to protect 74% of information" in a medical dataset [V](https://arxiv.org/abs/2504.21035) |
| Staab et al., 2023 | LLMs inferred personal attributes from text with up to 85% top-1 accuracy [V](https://arxiv.org/abs/2310.07298) |
| Lermen et al., 2026 | Linked pseudonymous online accounts: 68% recall at 90% precision on arXiv [V](https://arxiv.org/abs/2602.16800), 55% in the USENIX listing [V](https://www.usenix.org/conference/usenixsecurity26/presentation/lermen) |
| Nyffenegger et al., 2024 (counter-evidence) | The best LLMs struggled on Swiss court rulings; re-identification "may not be feasible for now" [V](https://arxiv.org/abs/2308.11103) |
| Bland et al., 2023 | Sub-pixel glyph positions leaked redacted names from 11 PDF tools, including Acrobat, even after text removal [V](https://arxiv.org/abs/2206.02285) |

### Inferences
- Suggested warning: "This tool removes the items you approved. It does not make the document anonymous. Someone who knows the case, or an AI tool with web access, may still work out who it is about."
- Consistent pseudonyms such as "Witness A" help readers but also help linkage. Offer them as a stated trade-off.
- Prompt reviewers on quasi-identifiers: relationships, workplaces, places, dates and rare events.
- Export should defeat layout leaks, for example by rasterising or re-laying text. This belongs with the PDF workstream.

### Gaps
- No 2025 or 2026 study found that tests web-searching agents on pseudonymised court documents.
- Most studies use synthetic or public-figure text, so the rates do not transfer directly.
