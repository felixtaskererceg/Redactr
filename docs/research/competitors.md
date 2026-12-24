# Redaction products: what exists, where data goes, and which gaps are real

> **Research note, 24 December 2026: background and sources.** Where it differs from the main documents in `docs/`, follow those. They include later tests. See the [index](README.md) for what the tags mean and what has been overtaken.

As at 24 December 2026. Nothing was installed or tested. "Documented" means the vendor says so, not that it works.

**Tags.** Each tag links to its source; the key in the second bracket is listed under Sources.
- **[V]**: primary source I opened (docs, source code, price page, EULA, government or court document).
- **[S]**: vendor marketing, news, a directory, or a page I could read only through a search extract.
- **[U]**: unverified, from memory.
- "Not found" means absent from the pages I read, not proven absent.

## Takeaways

1. **An offline Windows redaction app for law firms is not new.** Philter Desktop already offers on-device OCR, local AI name detection, per-matter consistent replacement, preview, crash resume and an audit report for US$199 per user per year. Occlira markets one label per person across a whole matter, offline, for €149 once.
2. **Three gaps look real among the offline products I read:** treating a person (aliases, misspellings, contact details) as one target; proving every page of a large matter was processed and signed off before export; and checking flattened PDF output for what was missed.
3. **New Zealand demand is evidenced on the disclosing side** (Police, ministries, councils). I found no evidence of criminal-defence firms buying redaction tools.
4. **The incumbent to beat in New Zealand is Acrobat Pro**, which Police policy names.
5. **Marketing and contract can differ.** CaseGuard advertises local processing, but its EULA says AI document analysis sends the full document to its cloud unless the user picks the local model.

## 1. Required products

### 1.1 Philter Desktop (Philterd LLC): closest competitor

| Area | Finding |
|---|---|
| Where data goes | Detection, OCR and redaction run on the device and work offline. The only traffic is an update check (user or administrator can disable it) and a monthly check if a work licence is entered [V][ph-faq]. |
| OS | Windows 10 (1809+) and 11, x64 and arm64 [V][ph-site] |
| Detection | Pattern and dictionary filters, plus an optional bundled GLiNER name model [V][ph-readme]; always/never-redact lists [V][ph-mistakes]. No NZ identifiers listed [V][ph-filters]. Open issue #2: the default policy misses all international phone numbers [V][ph-issues]. |
| One person, many documents | Partial. A "context" per matter gives a name the same stand-in in every document if the right setting is on; alias or fuzzy matching is not described [V][ph-ctx]. Find & Redact handles one document at a time [V][ph-docs]. |
| OCR, handwriting | Windows' built-in OCR; the source code says it can miss "all handwriting" [V][ph-ocr]. By default, a PDF needing OCR on more than 200 pages stops with an error; 0 removes the cap [V][ph-set]. |
| Review | Preview, add, remove, draw, versioned edits; interrupted files resume. No separate approval step [V][ph-docs]. Sign-off is open request #9 [V][ph-issues]. |
| Export | PDF pages are flattened to images, so output is not searchable [V][ph-pdf]. Word metadata, comments, tracked changes and hidden text are stripped [V][ph-faq]. |
| Verification | Re-scan works on text formats. PDFs show "Not checked (PDF)" because the check cannot read flattened pages [V][ph-pdf]. |
| Audit | Report with file hashes, policy and counts; separate JSON that contains the original text [V][ph-docs] |
| Price, licence | US$199 per user per year for work, free to evaluate [V][ph-site]. Source is Apache-2.0 [V][ph-repo]. Two dependencies are MPL (file-level copyleft); the name model is CC-BY-4.0 [V][ph-notice]. |
| Maturity | 1.0.0 in July 2026, 1.4.0 on 17 November 2026 [V][ph-rel]. 7 stars, 55 open issues [V][ph-repo]. The last 15 commits are all by one person [V][ph-commits]. |

**Engines.** Phileas (Java, Apache-2.0, v4.6.0) is the lead engine; ports, including the .NET one Desktop uses, differ in function [V][phileas-readme]. Philter is an API server on top of it [S][philter-gh]. Fuzzy term lists exist [S][philter-dict]; a since-fixed bug made them skip misspellings when the exact term also appeared [S][phileas-439].

### 1.2 doc_redaction (seanpedrick-case)

| Area | Finding |
|---|---|
| Where data goes | User's choice. Tesseract and local models stay local; AWS Textract, Comprehend and Bedrock send content to AWS [V][dr-guide]. |
| Form | Web UI, command line or Python package, needing Tesseract and Poppler. No packaged Windows installer described [V][dr-readme]. |
| Detection | Local spaCy, GLiNER or LLM, or AWS Comprehend [V][dr-readme]. Term lists can tolerate 0–9 spelling errors [V][dr-guide]. |
| One person, many documents | Partial: a list of names. No person or matter concept found [V][dr-guide]. |
| OCR, handwriting | Tesseract by default; PaddleOCR or vision models optional. The FAQ says local methods struggle with handwriting and points to AWS Textract [V][dr-faq]. |
| Review | Strong: editable suggestions, separate review and final PDFs, Acrobat comment-file import and export [V][dr-faq]. No sign-off found. |
| Export, verification | Final PDF has text removed and boxed; the FAQ does not cover metadata [V][dr-faq]. No output check found. |
| Pseudonyms | Consistent hashes or labels for tables and Word text [V][dr-faq] |
| Scale | About 30 pages a minute locally; very large documents were not tested [V][dr-guide] |
| Licence | AGPL-3.0-only [V][dr-py], and it depends on PyMuPDF, which is AGPL-3.0 or paid commercial [V][pymupdf]. Unsuitable for reuse in a closed-source product without separate permission (inference). |
| Maturity | v2.11.2 on 21 December 2026, eight releases in three months [V][dr-rel]; 66 stars [V][dr-repo]. README warns it will miss some personal information [V][dr-readme]. |

### 1.3 Adobe Acrobat Pro

| Area | Finding |
|---|---|
| Where data goes | Desktop application (Windows, macOS [U]). The pages I could read do not say where the newer AI "redact with chat" runs [S][ad-chat]. Administrators can disable Document Cloud services [V][ad-lock]. |
| Account | Internet needed at first launch and every 30 days, with a grace period [S][ad-offline] |
| Detection | Single term, multiple terms or patterns [S][ad-help]; pattern localisation follows the installed Acrobat languages [S][ad-prefs]. AI chat finds matches by meaning for the user to confirm; paid plans, English only [S][ad-chat]. |
| One person, many documents | Partial: searches the open file or a folder of PDFs [S][ad-help]. Police tell staff to use Ctrl-F to find further instances of a surname or address [V][police-red]. |
| OCR, handwriting | Adobe marketing says clear handwriting can be read [S][ad-hand]; community answers say it is limited or unsupported [S][ad-comm]. |
| Review | Mark, then apply. Police add sign-off by saving a "red outline" copy for a supervisor [V][police-red]. |
| Export | Apply, then sanitise hidden data [V][ad-exl]. In published tests of v21.5, output behaved as rasterised and leaked only approximate text width, except the "postpone save" route, which also left character shifts [V][popets]. |
| Independent testing | Australia's cyber agency tested the 2017 version. Nothing was recovered from PDFs made by Acrobat, Distiller or Word; remnants were recovered from PDFs made by CutePDF and LibreOffice Writer [S][acsc]. |
| Verification, audit, pseudonyms | Not found |
| Price | NZ price not obtained; the page loads it dynamically [V][ad-nz]. Capterra shows from US$19.99 per user [S][ad-cap]. |

### 1.4 Objective Redact (Objective Corporation)

| Area | Finding |
|---|---|
| Origin | New Zealand-built. Objective bought Onstream Systems, a NZ company, in 2016 [S][obj-idm]; the installer still writes `Onstream Systems\RapidRedact` registry keys [V][obj-guide]. |
| Where data goes | 64-bit Windows MSI with a subscription ID and email [V][obj-guide]. The product page does not say where processing happens [V][obj-pdf]. SourceForge lists it as cloud, which conflicts [S][obj-sf]. |
| Detection | Phrases, regular expressions, structured patterns, bracketed text, fixed-position templates [S][obj-pdf]. No AI described [S][obj-blog]. |
| One person, many documents | Partial: subject-name searches and rules [S][obj-brief], batch folders [S][obj-pdf] |
| OCR, handwriting | Built-in, engine unnamed; handwriting not mentioned [S][obj-pdf] |
| Review | Circulate a working copy, then produce a final copy and optional audit copy [S][obj-pdf] |
| Export | PDF, TIFF or working file [S][obj-pdf]; searchable text is optional [S][obj-blog]. RapidRedact 2.3 tested as rasterised, leaking only approximate width [V][popets]. |
| Audit | Counts, types, pages and exemption codes [S][obj-pdf], including Australian and NZ code groups [S][obj-blog] |
| Price | NZ$385 per user per year for 1–20 users; $100 for a one-month project licence (one page labels this AUD) [V][obj-nz2] |
| Maturity | No public version number, dated release notes or user reviews found. The vendor says an "evolved" interface is still to come [V][obj-pdf]. |

### 1.5 Redactable

| Area | Finding |
|---|---|
| Where data goes | **Cloud only.** AWS with US data residency; no on-premise option mentioned [V][re-sec]. |
| Detection | AI across 40+ categories [V][re-price]; term lists of up to 50,000 entries; batches of up to 2,000 documents [S][re-feat] |
| OCR, handwriting | OCR built in; handwriting appears only in a blog teaser [S][re-feat] |
| Review, audit | Roles, hierarchical review, comments, certificates and logs [S][re-feat] |
| Export | Permanent removal including metadata; no post-export check listed [S][re-feat] |
| Price | US$49, $99 or $199 a month for 50, 100 or 200 documents; Enterprise by quote [V][re-price] |

## 2. Six further products

| Product | NZ evidence | Where data goes | What it does | Price and catches |
|---|---|---|---|---|
| **Veil** (DataSing, Wellington) | NZ-built for official information requests; no customers named [S][veil] | Azure Australia East and Azure OpenAI; no on-premise option [S][veil] | NZ tax and health numbers, handwriting OCR, three-level approval, export blocked if a check fails [S][veil] | No price published. Closest to a gated review workflow, but cloud. |
| **Relativity** (Redact, PI Detect) | Serious Fraud Office and Commerce Commission bought on-premise instances, reported 2018 [S][ediscnz]; an April 2026 SFO job description asks for Relativity skills and preparing "disclosure workspaces" [V][sfo] | SaaS, or customer-hosted Server | Up to 100,000 word, regex or proximity rules per project; words are case sensitive [V][rel-pdf]. 120+ AI detectors [S][rel-pi]. | Price not found. Built for e-discovery teams. |
| **Nuix** | On Police's technology list, mainly for digital forensics [V][police-tech]; Chapman Tripp uses it [S][chapman] | Not confirmed | Bulk redaction by regex, terms or named entities [V][nuix] | Price not found. Its script's author warns uneven OCR text gives odd redactions [V][nuix]. |
| **CaseGuard Studio** | None found | Marketed as fully local [S][cg-local], but the EULA says AI document analysis "transmits the full content of the submitted document" to its cloud unless the local model is selected [V][cg-eula] | Documents, email, audio, video; handwriting OCR claimed [S][cg-legal]; bulk processing, audit reports [V][cg-price] | US$279 per user per month [V][cg-price]; 48,000 AI pages a year [V][cg-faq]; minimum spec includes an NVIDIA RTX 5050 [V][cg-req] |
| **Occlira** | None found | Local; works 14 days without a connection, and "not suited" to air-gapped machines [V][oc-off] | One label per person across a matter; aliases and audit log not mentioned [S][oc-law] | €149 once; one user processes each matter [V][oc-home]. Black-box PDFs capped at 2,000 pages or 100 MB [V][oc-off]. Self-reported 97% on synthetic text documents, no scans [V][oc-bench]. |
| **Omitly** | None found; Australian-dollar pricing | Local [S][om-home] | Deletes content, then re-parses the file and fails closed [V][om-how]; signed log, folder batch [S][om-home] | A$199 once [V][om-home]. "Names and addresses aren't found automatically" [V][om-select]. First stable Windows build August 2026 [V][om-log]. |

**Also seen.**
- LawNext's directory lists 34 redaction products. I count nine Windows desktop apps described there as local [S][lawnext].
- RedactWizard is another offline Windows option at €199–€599 once [S][rw].
- RedactXpert (cloud) names an Australia/NZ reseller [S][rx]. NEC markets a cloud redaction service on its NZ site [S][nec]. Neither names a NZ customer.
- Dangerzone (AGPL-3.0) rebuilds files from pixels to remove malware. It is not a redaction tool [V][dz].

## 3. New Zealand evidence

- **Police policy (current at November 2023):** Acrobat Pro DC or later is "the minimum approved redaction software". Staff mark up, get supervisor sign-off, apply, then sanitise [V][police-red].
- **Police system failure, December 2025:** after a software update, documents redacted in the Investigation Management Tool from 4 December were not processed correctly [S][rnz2]. It affected 1,037 cases and 1,527 disclosure packages, and defence lawyers were told to retrieve or delete them [S][rnz1].
- **R v Johnson [2023] NZHC 2948:** court-appointed counsel reviewed 80 redacted documents, about 5,000 pages with 18,000 redactions. In a rushed later batch, an anonymous witness's name was missed on one document, and a detail redacted in a statement was left visible in an officer's handwritten notes [V][johnson].
- **2019 survey of over 70 agencies:** "nearly all use Adobe Acrobat"; about half had checked whether their redactions could be undone [V][oiforum].
- **New Plymouth District Council, 2026:** its tender for an AI redaction tool ended "No Winner"; reason, "Responses did not meet requirements" [V][gets].
- **Ministry of Social Development, 2025:** five abuse claimants' names were published unredacted; the ministry blamed human error [S][rnz3].
- **Not found:** any defence firm or Crown solicitor naming a redaction product, or Law Society guidance on tools.

## 4. (a) Comparison matrix

Restates sections 1 and 2. Y = documented, P = partial, C = marketing claim only, N = documented as absent, – = not found.

| Product | Content stays on device | One person across a matter | Handwriting | Sign-off | Final PDF checked | Consistent pseudonyms | Audit report | Entry price |
|---|---|---|---|---|---|---|---|---|
| Philter Desktop | Y | P | N | N | N | Y | Y | US$199/yr |
| doc_redaction | Y if local engines used | P | N locally | – | – | P | P | Free, AGPL |
| Acrobat Pro | Desktop; AI not stated | P | C, disputed | By process | – | – | – | NZ price not found |
| Objective Redact | Desktop; not stated | P | – | P | – | – | C | NZ$385/yr |
| Redactable | N | P | – | C | – | – | C | US$49/mo |
| Veil | N | – | C | C | C | – | C | Not published |
| Relativity | N, unless self-hosted | P | – | P | – | – | – | Not found |
| Nuix | – | P | – | – | – | – | – | Not found |
| CaseGuard | Only with local model | P | C | P | – | – | Y | US$279/mo |
| Occlira | Y | P | – | P | N, manual | C | – | €149 once |
| Omitly | Y | P | – | P | Y, marked areas only | – | C | A$199 once |

## 5. (b) Gap analysis

### Real and evidenced

1. **Person-centred protection.** No product I read documents one person as a single target covering aliases, misspellings, OCR errors, addresses and phone numbers across a matter. R v Johnson shows the harm, and Police still rely on Ctrl-F. The moat is thin: Philter has contexts and fuzzy lists, doc_redaction has fuzzy lists, and Relativity takes huge rule sets.
2. **Provable completeness at matter scale, offline.** I found no offline product with page-by-page status for a whole matter and export blocked until review is done. Philter caps OCR at 200 pages by default and lacks sign-off. Occlira caps document size and lets one user process each matter. Veil claims gating, but in the cloud.
3. **Finding what was missed in flattened output.** Philter cannot check its PDFs. Omitly proves marked areas are clean, not that the right areas were marked [V][om-how]. Occlira tells users to inspect scans by eye [V][oc-off].
4. **NZ identifiers offline.** I found none that list NZ tax (IRD) or health (NHI) numbers. This is useful but easily copied.
5. **Handwriting offline.** The gap is real, but it is a limit of the technology that a CPU-only product would share. Routing handwritten pages to a person is defensible; promising recognition is not.

### Only apparent

- **Offline desktop use, local AI name detection, permanent removal, metadata cleaning, per-matter pseudonyms and audit reports.** All exist today, several in one US$199 product.
- **NZ withholding codes.** Objective has NZ groups [S][obj-blog], and Police have their own grounds menu inside Acrobat [V][police-red].
- **"The failed council tender proves the market."** It shows unmet demand, but for an enterprise disclosure platform, not a single-PC tool [V][gets].
- **"Defence firms need this."** Plausible, but unproven by anything I found. Interviews with firms would settle it better than more desk research.

### Cautions

- **The gaps are closing.** Philter Desktop went from 1.0 to 1.4 in about four months, with sign-off already requested [V][ph-issues]. Nitro's Smart Redact claims handwriting support and has a 2,500-page limit [V][nitro].
- **Rasterising is not a complete fix.** It still leaks approximate text width [V][popets], so box sizing matters.
- **Patents.** IBM holds US patents on person-focused redaction. Claim 1 of the one I opened looks narrow (multi-source lookup with a resource cut-off), and no NZ family member is listed [V][ibm]. Get legal advice before any US sale.
- **Build or reuse.** Philter Desktop's Apache-2.0 source could legally be studied or forked, minus the trademark (inference, not legal advice).

## 6. (c) Table stakes

Most of these products document the following, so absence would lose a sale:

- Permanent removal, hidden-data cleaning, untouched originals.
- Suggestions a person accepts or rejects, plus manual drawing.
- Built-in OCR, and term lists applied in bulk.
- Reasons or codes on redactions, with a marked-up review copy separate from the final. Police procedure requires both [V][police-red].
- An audit report that omits the original text.
- Word, Excel and email input, not only PDF.
- Page (Bates) numbering; Omitly, Redactable and RedactWizard offer it.
- A free trial, a published price and an exact list of network activity.

## 7. (d) Why a firm would choose an incumbent

- **Acrobat:** often already licensed, named in Police policy, and the only product for which I found published government security testing.
- **Price:** Occlira and Omitly cost under NZ$400 once (approximate conversion [U]); Philter and Objective are a few hundred dollars a year.
- **Relativity or Nuix:** the matter may already be there, with multi-user review and production built in.
- **Objective:** NZ site, NZ codes, and listed on the government marketplace according to the vendor [S][obj-mkt].
- **CaseGuard or Occlira:** both also handle audio [S][cg-legal] [S][oc-law].
- **Vendor risk:** a new supplier has no track record or independent evaluation. Philter, Occlira and Omitly share this weakness.

## 8. Conflicts and what I could not verify

- **No hands-on testing.** Accuracy, speed and failure behaviour are all unconfirmed. Philter Desktop and Occlira both offer free evaluation and are worth testing on synthetic files.
- **Blocked pages (HTTP 403).** Adobe's help centre, the Australian cyber agency PDF, G2, Capterra and Chapman Tripp were read only through search extracts, so they are tagged [S]. No user reviews were obtained for any product.
- **Objective Redact.** Current version, OCR engine, licence-check behaviour and processing location are unknown. Most text in its install guide could not be extracted.
- **Other offline apps.** Conseal, PII Anomalyzer, RedactSense, Lex Cloak and Adolix were not examined in depth. One of them could already cover a gap listed above.
- **Police incident.** Figures are from RNZ in January 2026. The failing component was not identified, and later coverage was not accessible.
- **Police tools.** I read the January 2025 technology list; a later version may name newer tools.
- **NZ vendors.** HAAKUKU advertises council redaction, but its page did not load [S][haakuku]. No NZ customer is confirmed for Veil, RedactXpert or NEC.

## Sources

[ph-site]: https://www.philterd.ai/philter-desktop/
[ph-repo]: https://api.github.com/repos/philterd/philterdesktop
[ph-readme]: https://raw.githubusercontent.com/philterd/philterdesktop/main/README.md
[ph-rel]: https://api.github.com/repos/philterd/philterdesktop/releases?per_page=10
[ph-commits]: https://api.github.com/repos/philterd/philterdesktop/commits?per_page=15
[ph-issues]: https://api.github.com/repos/philterd/philterdesktop/issues?state=open&per_page=100
[ph-docs]: https://raw.githubusercontent.com/philterd/philterdesktop/main/docs/docs/redacting-documents.md
[ph-pdf]: https://raw.githubusercontent.com/philterd/philterdesktop/main/docs/docs/redacting-pdf.md
[ph-set]: https://raw.githubusercontent.com/philterd/philterdesktop/main/docs/docs/settings.md
[ph-ctx]: https://raw.githubusercontent.com/philterd/philterdesktop/main/docs/docs/contexts.md
[ph-faq]: https://raw.githubusercontent.com/philterd/philterdesktop/main/docs/docs/faq.md
[ph-filters]: https://raw.githubusercontent.com/philterd/philterdesktop/main/docs/docs/supported-filters.md
[ph-mistakes]: https://raw.githubusercontent.com/philterd/philterdesktop/main/docs/docs/mistakes.md
[ph-ocr]: https://raw.githubusercontent.com/philterd/philterdesktop/main/PhilterDesktop/OcrTextExtractor.cs
[ph-notice]: https://raw.githubusercontent.com/philterd/philterdesktop/main/NOTICE
[phileas-readme]: https://raw.githubusercontent.com/philterd/phileas/main/README.md
[phileas-439]: https://github.com/philterd/phileas/issues/439
[philter-gh]: https://github.com/philterd/philter
[philter-dict]: https://philterd.github.io/philter/latest/policies/filters/custom_filters/dictionary/
[dr-repo]: https://api.github.com/repos/seanpedrick-case/doc_redaction
[dr-rel]: https://api.github.com/repos/seanpedrick-case/doc_redaction/releases?per_page=8
[dr-readme]: https://raw.githubusercontent.com/seanpedrick-case/doc_redaction/main/README.md
[dr-py]: https://raw.githubusercontent.com/seanpedrick-case/doc_redaction/main/pyproject.toml
[dr-guide]: https://seanpedrick-case.github.io/doc_redaction/src/user_guide.html
[dr-faq]: https://seanpedrick-case.github.io/doc_redaction/src/faq.html
[pymupdf]: https://pypi.org/pypi/pymupdf/json
[ad-exl]: https://experienceleague.adobe.com/en/docs/document-cloud-learn/acrobat-learning/advanced-tasks/redact
[ad-help]: https://helpx.adobe.com/acrobat/desktop/protect-documents/redact-pdfs/redact-text.html
[ad-prefs]: https://helpx.adobe.com/acrobat/using/viewing-pdfs-viewing-preferences.html
[ad-chat]: https://helpx.adobe.com/acrobat/desktop/use-acrobat-ai/get-started-with-smart-actions/redact-text-chat.html
[ad-hand]: https://www.adobe.com/acrobat/hub/use-ocr-to-turn-handwritten-text-into-pdf-files.html
[ad-comm]: https://community.adobe.com/t5/acrobat-discussions/handwriting-recognition/m-p/13676735
[ad-offline]: https://helpx.adobe.com/document-cloud/kb/internet-connectivity-and-offline-grace-period---acrobat-dc.html
[ad-lock]: https://www.adobe.com/devnet-docs/acrobatetk/tools/PrefRef/Windows/FeatureLockDown.html
[ad-nz]: https://www.adobe.com/nz/acrobat/pricing.html
[ad-cap]: https://www.capterra.co.nz/software/1012240/adobe-acrobat-dc
[acsc]: <https://www.cyber.gov.au/sites/default/files/2023-03/PROTECT%20-%20An%20Examination%20of%20the%20Redaction%20Functionality%20of%20Adobe%20Acrobat%20Pro%20DC%202017%20%28October%202021%29.pdf>
[popets]: https://petsymposium.org/popets/2023/popets-2023-0069.pdf
[obj-guide]: https://www.objective.com/assets/content/documents/user-guide/ObjectiveRedact-InstallationandConfigurationGuide.pdf
[obj-nz2]: https://nz.objective.com/products/objective-redact-2
[obj-pdf]: https://nz.objective.com/products/objective-redact-pdf
[obj-blog]: https://nz.objective.com/resources/blog-improving-your-redaction-experience-with-our-latest-update-to-objective-redact
[obj-brief]: https://nz.objective.com/resources/product-brief-objective-redact
[obj-idm]: https://www.idm.net.au/node/10941
[obj-sf]: https://www.sourceforge.net/software/product/Objective-Redact
[obj-mkt]: https://www.objective.sg/solutions/nz-government-marketplace
[re-price]: https://www.redactable.com/pricing
[re-sec]: https://www.redactable.com/security
[re-feat]: https://www.redactable.com/features
[veil]: https://veil.datasing.nz/
[ediscnz]: https://www.e-discovery.co.nz/blog/new-zealands-commerce-commission-and-sfo-invest-in-relativity-ediscovery-software.html
[sfo]: https://www.sfo.govt.nz/assets/Position-Descriptions/SFO-e-Discovery-Analyst-Position-Description.pdf?vid=4
[rel-pdf]: https://help.relativity.com/RelativityOne/Content/Relativity/Relativity_Redact/Automated_PDF_markup_project.htm
[rel-pi]: https://www.relativity.com/blog/comprehensive-personal-information-protection-in-relativityone/
[police-tech]: https://www.police.govt.nz/sites/default/files/publications/technology-capabilities-list.pdf
[chapman]: https://chapmantripp.com/what-we-do/services/digital-litigation-solutions/
[nuix]: https://github.com/Nuix/Bulk-Redactor
[cg-local]: https://caseguard.com/faqs/is-caseguard-studio-redaction-software-cloud-based-or-a-local-application/
[cg-eula]: https://caseguard.com/legal/end-user-license-agreement-eula/
[cg-legal]: https://caseguard.com/use-cases/legal/
[cg-price]: https://caseguard.com/pricing/
[cg-faq]: https://caseguard.com/faqs
[cg-req]: https://caseguard.com/help/get-started/requirements
[oc-home]: https://occlira.com/
[oc-off]: https://occlira.com/offline-redaction-software/
[oc-law]: https://occlira.com/for/law-firms/
[oc-bench]: https://occlira.com/benchmark/
[om-home]: https://omitly.app/
[om-how]: https://omitly.app/how-omitly-redacts/
[om-select]: https://omitly.app/help/select-and-redact/
[om-log]: https://omitly.app/changelog/
[lawnext]: https://directory.lawnext.com/categories/redaction/
[rw]: https://redactwizard.com/en
[rx]: https://www.redactxpert.ai/about
[nec]: https://www.nec.co.nz/industries/law-enforcement-and-emergency-services/assistive-document-redaction
[haakuku]: https://haakuku.com/
[dz]: https://github.com/freedomofpress/dangerzone
[nitro]: https://www.gonitro.com/user-guide/nitro-smart-redact
[police-red]: https://www.police.govt.nz/sites/default/files/publications/electronic-redaction-271123.pdf
[rnz1]: https://www.rnz.co.nz/news/alert-top/584113/sensitive-info-possibly-made-public-as-1000-police-cases-affected-by-tech-problem
[rnz2]: https://www.rnz.co.nz/news/national/582321/privacy-commissioner-notified-following-technical-issue-with-police-investigation-management-tool
[rnz3]: https://www.rnz.co.nz/news/national/579979/ministry-privacy-breach-sees-the-names-of-five-people-seeking-compensation-for-sexual-abuse-published
[johnson]: https://thelawassociation.nz/wp-content/uploads/2023/12/Johnson-2023-NZHC-2948-R-v-Johnson-Anor.pdf
[oiforum]: https://www.publicservice.govt.nz/assets/DirectoryFile/OI-Forum-Presentations-Information-Management-31-May-2021.pdf
[gets]: https://www.gets.govt.nz/NPDC/ExternalTenderDetails.htm?id=33685438
[ibm]: https://patents.google.com/patent/US9904798B2/en
