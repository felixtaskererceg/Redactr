# New Zealand identifier formats and legal context for document redaction

> **Research note, 24 December 2026: background and sources.** Where it differs from the main documents in `docs/`, follow those. They include later tests. See the [index](README.md) for what the tags mean and what has been overtaken.

Checked 24 December 2026. Research notes, not legal advice.

## How to read these notes

Each claim has a tag, and the tag links to its source. URLs are listed at the end.

- **[V]** I opened the primary source. PDFs were read as extracted text. Web pages were read through a fetch tool that returns quoted extracts.
- **[S†]** An official page that blocks automated access (legislation.govt.nz, Health NZ, NZTA, ACC and some Law Society pages). I saw only a search engine's extract, so check the live wording before relying on it.
- **[S]** Secondary source.
- **[U]** Unverified or from memory. No claim below needed this tag.
- **Calc** My own arithmetic, also run by script.
- **Inference** My conclusion, not a sourced fact.

Worked examples use only numbers published as samples, or numbers I made up.

## 1. Main points

1. Four identifiers have a check-digit rule I could test against published examples (section 2). The rules for IRD numbers, bank accounts and NZBNs come from official documents. The NHI rule comes from an open-source library. Everything else needs pattern plus context.
2. A check digit rejects only about 90 to 96 percent of random numbers (section 2.5). Inference: use it to adjust a score, never to hide a candidate from the reviewer. One misread digit in a scan makes a real number fail.
3. The IRD upper limit rose to 200,000,000 in February 2026. Code written for 150,000,000 will miss new numbers. A search extract shows the python-stdnum library still using the old limit [S][STDNUM].
4. New-format NHI numbers start on 1 July 2027, later than older pages say. Both formats stay valid.
5. Suppression law covers any particulars likely to identify a person, not only the name. Pattern matching cannot show that an order has been met.
6. Senior court protocols ask for searchable PDF. An image-only export does not meet that.
7. Transcripts of Police video interviews, and victim impact statements, carry their own copying and destruction rules (section 5.4).
8. I found no general limit on what the defence may do with disclosure, but courts can and do attach conditions to it (section 5.3).

## 2. Identifiers with a published check-digit rule

### 2.1 IRD number

| Point | Detail |
|---|---|
| Length | 8 or 9 digits: a 7 or 8 digit base plus one check digit [V][IR-PAYDAY] |
| Range | 10-000-000 to 200-000-000 [V][IR-PAYDAY]. The upper limit was 150,000,000 until a notice of 10 February 2026 [V][IR-NOTICE] |
| Separators | Inland Revenue writes hyphens (10-000-000). Expect spaces or none as well (Inference) |
| First pass | Pad the base to 8 digits. Weights 3 2 7 6 5 4 3 2. Sum modulo 11 = r. If r is 0 the check digit is 0, otherwise 11 - r [V][IR-PAYDAY] |
| Second pass | Only if the first result is 10. Weights 7 4 3 2 5 2 7 6. If the result is 10 again, the number is invalid [V][IR-PAYDAY] |

**Example, 35901981** (Inland Revenue sample [V][IR-PAYDAY]). Base 03590198: 0 + 6 + 35 + 54 + 0 + 4 + 27 + 16 = 142. 142 mod 11 = 10. 11 - 10 = 1, which matches the last digit.

**Second-pass example, 136410132** (same source). Base 13641013: first sum 89, r = 1, result 10. Second pass: 7 + 12 + 18 + 8 + 5 + 0 + 7 + 18 = 75, r = 9, check digit 2, which matches.

Other official samples: 49091850 is valid; 9125568 is out of range [V][IR-PAYDAY]. The payroll specification misprints the digits of the third example, so use the file upload specification for test data [V][IR-CALC].

### 2.2 Bank account number

Bank 2 digits, branch 4, base up to 8, suffix up to 4, each padded with zeros on the left [V][IR-CALC]. Usually shown as BB-bbbb-AAAAAAA-SS or -SSS. The rules below are from the Inland Revenue specification of 9 December 2026 [V][IR-CALC].

| Rule | Banks | Branch weights | Base weights | Suffix weights | Modulus |
|---|---|---|---|---|---|
| A | 01-06, 10-24, 27, 30, 38, 88 if base is below 00990000 | 6 3 7 9 | 0 0 10 5 8 4 2 1 | 0 0 0 0 | 11 |
| B | Same banks, base 00990000 or above | 0 0 0 0 | 0 0 10 5 8 4 2 1 | 0 0 0 0 | 11 |
| D | 08 | 0 0 0 0 | 0 7 6 5 4 3 2 1 | 0 0 0 0 | 11 |
| E | None in the current table | 0 0 0 0 | 0 0 0 0 5 4 3 2 | 0 0 0 1 | 11 |
| F | 25 | 0 0 0 0 | 0 1 7 3 1 7 3 1 | 0 0 0 0 | 10 |
| G | None in the current table | 0 0 0 0 | 0 1 3 7 1 3 7 1 | 0 3 7 1 | 10 |
| X | 31 | 0 | 0 | 0 | 1 (always valid) |

The two bank digits have weight 0 in every rule listed. The account is valid if the sum divides exactly by the modulus. For E and G, add the digits of each product together, twice, before summing.

**Example, 01-902-0068389-00** (official sample). Branch 0902: 0 + 27 + 0 + 18 = 45. Base 00068389: 30 + 64 + 12 + 16 + 9 = 131. Total 176 = 16 x 11, so valid.

Other official samples: 08-6523-1954512-001 (D, sum 121) and 26-2600-0320871-032 (G, sum 30).

- Bank codes 09, 26, 28, 29, 33 and 35 are missing from the current table [V][IR-CALC]. Inference: old bank statements may still show them, so do not reject them.
- The suffix is not checked under A, B, D or F, so an error there goes unnoticed.
- The monthly Bank Branch Register lists valid branches, but it is copyright Payments NZ with terms of use [V][PNZ]. Get permission before bundling it.

### 2.3 National Health Index (NHI) number

| Point | Legacy format | New format |
|---|---|---|
| Pattern | AAANNNC, for example ZZZ0016 [S][NHI-LIB] | AAANNAX, for example ACA31FM [S†][HNZ-NHI] |
| Letters | A to Z without I and O, valued 1 to 24 [S][NHI-LIB] | Same |
| Weights | 7 6 5 4 3 2 [S][NHI-LIB] | Same |
| Check | r = sum mod 11. r = 0 is invalid. Digit = (11 - r) mod 10 [S][NHI-LIB] | Letter with value 23 - (sum mod 23) [S][NHI-LIB]. Health NZ confirms modulus 23, not 24 [S†][HNZ-NHI] |

**Status today.** Only the legacy format is being issued. Health NZ "has extended the implementation date ... to 1 July 2027". Current numbers run out by mid-2027, existing numbers do not change, and both formats will be supported indefinitely [S†][HNZ-NHI].

**Legacy example, ZZZ0016** (published test number). 168 + 144 + 120 + 0 + 0 + 2 = 434. 434 mod 11 = 5. 11 - 5 = 6, which matches.

**New example, ZBN77VL** (published test number). 168 + 12 + 65 + 28 + 21 + 40 = 334. 334 mod 23 = 12. 23 - 12 = 11 = L, which matches.

**Cross-check.** Health NZ's own example ACA31FM sums to 57. Modulus 23 gives M, which matches; modulus 24 would give Q (Calc).

Numbers beginning with Z are reserved for testing [S][NHI-LIB], so use those for test data.

**Not settled.** I could not open the official standard, HISO 10046. Health NZ pages cite a 2024 edition [S†][HNZ-NHI] and a 2025 one [S†][NZCDI]; the library follows 2023. A new-format remainder of 0 is unconfirmed (the library returns Y). Before relying on this rule, get Health NZ's "NHI Validation Routine" and "NHI records Mod23 test data", which a search extract mentions without naming the page.

### 2.4 New Zealand Business Number (NZBN)

- 13 digits. "Each NZBN is a Global Location Number (GLN)" [V][NZBN]. A data-model site says they start with 94 [S][CDQ]; I found no official statement of that.
- GS1 check digit: from the right, multiply alternate digits by 3 and 1, sum, then add what is needed to reach a multiple of 10 [V][GS1UK].
- **Example, 9429123456784** (made up). Weighted sum of the first 12 digits is 126, so the check digit is 4.
- The Companies Office sample 9429123456789 [V][CO-DATA] fails this check (Calc), so treat it as a placeholder.
- NZBNs identify businesses. A sole trader's NZBN identifies a person (Inference).

### 2.5 How much a check digit helps

| Number type | Random numbers that pass (Calc, 400,000 trials each) |
|---|---|
| IRD, within range | 9.9% |
| Legacy NHI | 9.1% |
| New NHI | 4.2% |
| Bank account, rule A | 9.0% |
| NZBN | 10.0% |

Inference: in a 20,000-page bundle, unlabelled 8 and 9 digit numbers will produce many false IRD matches. Nearby words such as "IRD", "NHI" or "account" matter more than the check digit.

## 3. Officially stated format, no published check digit

| Identifier | Format | Source | False-positive risk |
|---|---|---|---|
| Driver licence number | Two letters and six digits, sample AB123456. Same number for life | [V][NZTA-DL] | Moderate |
| Police "pseudo licence" record | Begins with P. Created by Police, not a licence | [V][NZTA-DL] | Moderate |
| Driver licence card version | Three digits, not in sequence, changes with each card | [S†][GAZ-DL] | Very high without a label |
| Police file number | YYMMDD/####, sample 131203/1357. Contains a date | [V][POL-NRS2] | Low |
| Police event number | One letter and nine digits, sample P000123456 | [V][POL-NRS2] | Low |
| Police online report | OR- then digits then N, sample OR-12345678N | [V][POL-FAQ] | Low |
| Infringement notice | One or two letters and seven digits | [V][POL-INF] | Moderate |
| Fines profile number | 10 digits, sometimes with P in front | [S†][MOJ-PPN] | High |
| National Student Number | 9 digits. A 10-digit form has a leading zero | [V][NZQA] | High |
| MSD client number | 9 digits, shown as 000-000-000. Also on the Community Services Card and SuperGold card | [V][MSD] | High |
| Immigration client number, and application number | 8 digits each | [V][INZ-PAY] | High |
| NZeTA reference | E and 5 to 8 digits, sample E123456 | [V][INZ-ETA] | Moderate |
| ACC45 claim number | Old: A999999 or AA99999. New since November 2024: 99999AA or 9999AAA | [S†][ACC45] | Moderate |
| Health provider number (HPI CPN) | NNXXXX: two digits, then four digits or letters | [S†][HPI] | High |

An IRD number, a National Student Number and an MSD number can all be nine digits, so only a label separates them (Inference).

### Dates of birth

- Inland Revenue accepts yyyy-mm-dd, dd/mm/yyyy, dd/mm/yy, dd.mm.yy and dd MMM yyyy, and uses CCYYMMDD in files [V][IR-PAYDAY].
- The government standard for sharing is YYYY-MM-DD or YYYYMMDD [S†][DOB].
- Te reo Māori has two sets of month names, for example Hānuere or Kohitātea for January [V][TTW].
- Inference: dates are everywhere in a bundle. Score on nearby words such as "DOB", "born" or "aged".

### Vehicle plates

The limit is six characters, or five for motorcycles, mopeds and trailers. Personalised plates have the same limits [S†][LEG-PLATE]. NZTA says no series has been prescribed since 2011, only lengths [V][NZTA-PLATE].

| Type | Pattern (L letter, N digit) | Source |
|---|---|---|
| Cars, 1964 to 2001 | LL and 1 to 4 digits | [S†][NZTA-FACTS] |
| Cars, since 2001 | LLLNNN | [S†][NZTA-FACTS] |
| Motorcycles, mopeds, tractors | NLLL, NNLLL | [S†][NZTA-FACTS] |
| Motorcycles, since 2009 | LNLLL | [S][WIKI-PLATE] |
| Trailers | LNNNL | [S†][NZTA-FACTS] |
| Newer trailers | NLNNN, NNLNN, NNNLN, NLLNN | [S][WIKI-PLATE] |
| Trade | 1X to 9999X, X1 to X9999 | [S†][NZTA-FACTS] |
| Diplomatic and consular | DC, DCC, FC, FCC and digits | [S†][NZTA-FACTS] |
| Personalised | Any mix up to six characters | [S†][NZTA-FACTS] |

- Standard series containing I, O, V or X are listed as not issued [S†][NZTA-SERIES]. Personalised plates can still use them, so do not filter on letters (Inference).
- False positives are common. "POL258", a Police form number [V][POL-DISC], has the same shape as a car plate.

### Phone numbers

Lengths are from the industry numbering rules, counting the leading 0 [V][NAD]. For +64 numbers drop that 0.

| Type | Prefix | Digits |
|---|---|---|
| Landline | 03, 04, 06, 07, 09, then 2 to 9 | 9 |
| Mobile | 02 | 10 to 11. Some older 021 and 026 numbers have 9 (the ITU plan allows 8 digits after +64 [V][ITU]) |
| Freephone | 0800, 0508 | 10 |
| Premium | 090 | 9 to 11 |
| Personal | 070 | 10 |

- Active mobile prefixes: 020, 021, 022, 026, 027, 028, 029 [V][NAD-REG].
- Landlines are commonly written (0x) xxx xxxx [S][WIKI-TEL]. I found no official rule for extensions.
- New Zealand has no reserved range for fictional numbers [S][WIKI-TEL]. For test data, use a protected, unassigned prefix such as 023 or 025 [V][NAD-REG] (Inference).

### Addresses

From the NZ Post standard ADV358, June 2011, still the edition NZ Post links to [V][POST]:

- Three types: urban, rural and delivery service.
- Every address ends with the town and a 4-digit postcode.
- Units are written as 2/153 before the street name, or as "Flat C" on its own line. A letter after the number (153C) can be a unit or part of the street number.
- Rural lines use "RD 1" followed by the mail town.
- PO Box, Private Bag, CMB, Response Bag, Counter Delivery and Poste Restante are also valid. A Private Bag may have no number.
- Unit words include Apartment, Flat, Villa, Shop and Suite.

A postcode alone is any four digits, which also matches every year. Match it only after a town name (Inference). LINZ publishes, as open data, "all allocated addresses as advised" to it by councils [V][LINZ-ADDR]. A local copy would let the product check addresses offline, but an address missing from it may still be real (Inference).

## 4. Formats known only from examples

No official specification was found for these. Treat the patterns as evidence, not rules.

| Identifier | What the evidence shows |
|---|---|
| Passport number | Vendor sample LA123456 [S][IDOL]. Wikipedia lists series M, EA, LA (2009) and RA (2021) [S][WIKI-PASS]. The issuing department has referred to a 1998 series starting "N379" [V][DIA-N379], so older numbers may have one letter. It withheld the schedules of a passport data agreement, one of which covers data format [V][DIA-OIA] |
| Person Record Number (PRN) | "System generated" and "numerical" [V][POL-NRS6]. Given when a person is charged [V][POL-ACR]. No length stated |
| Charge number (CRN) | One per charge [S†][CPR]. Court documents show more than one layout. No length stated |
| Court file number | CIV, CRI or FAM, then year, registry, sequence: CIV-YYYY-NNN-NNNNNN [V][JDO]. Leading zeros are often dropped [S][STYLE]. Spaces are also used: "CRI 2013-001-1234" [V][MOJ-EMAIL] |
| Legal aid number | Samples 06W123456 and 16345678 [V][MOJ-LA] |
| Firearms licence | One letter and six digits. Samples Y000000 [V][FSA-CODE] and X987654 [V][FSA-MARK] |
| Police staff number (QID) | Six characters. "In most cases the first two digits of the QID are the first and last name initials" [V][QID]. Some are numbers only [S][PA-QID] |
| Company number | Digits. The register gives no length [V][CO-DATA] |
| Medical Council number, visa label number | No format found |
| Check digits for driver licence and MSD numbers | Microsoft says both have a checksum but does not publish it [S][MS-DL] [S][MS-SWN] |

Three points that affect detection:

- **A PRN links documents.** Justice-sector rules let Police, courts, Corrections and others reuse the same number [V][JSUIC]. One missed PRN can reconnect a pseudonymised file.
- **A QID leaks initials.** Treat it as part of an officer's name.
- **Firearm markings leak licence digits.** A marking is two letters (often the holder's initials), the year, and any four digits from the licence number, for example JD239876 [V][FSA-MARK].

## 5. Legal context

### 5.1 Name suppression (Criminal Procedure Act 2011)

| Section | Effect |
|---|---|
| 194 | "name, in relation to a person, means the person's name and any particulars likely to lead to the person's identification" [S†][CPA] |
| 195 | Publication means in a report or account relating to the proceeding [S†][CPA] |
| 200 | Court may suppress a defendant's name, address or occupation. Since 30 October 2025, an adult convicted of a sexual offence generally needs the victim's agreement [S†][CPA200] |
| 201 | Automatic for defendants charged with incest or sexual conduct with a dependent family member [V][COURTS-PUB] |
| 202 | Court may suppress witnesses, victims and connected persons. It cannot be used to hide the defendant's name, which needs a section 200 order [S†][CPA202] |
| 203 | Automatic for complainants in sexual cases [V][COURTS-PUB]. Since 30 October 2025 it also covers any other offence against a person that a court finds to be of a sexual nature [S†][CPA203] |
| 204 | Automatic for complainants and witnesses under 18 [V][COURTS-PUB] |
| 211 | Knowing or reckless breach: up to 6 months' prison, or $100,000 for a company. Otherwise up to $25,000 or $50,000, with no need to prove intent, though there is a defence of prompt removal once aware [S†][CPA211] |

Versions seen: section 194 as at 26 November 2024; 200 and 204 as at 27 November 2025; 202 as at 30 October 2025; 203 as at 1 February 2026; 211 as at 17 June 2025.

**What counts as identifying particulars.** The definition gives no list. The test is whether the detail is likely to lead to identification [S†][CPA]. Inference: relationships, workplaces, schools, distinctive events and combinations of small details can all qualify, so a person must decide.

**What counts as publication.** The Supreme Court held that it can include telling one person or a few, even by word of mouth, where that undermines the order. It does not cover people with an objectively established genuine need to know [V][HAYNE]. Inference: sending an under-redacted file to one wrong recipient could be a breach.

### 5.2 Other publication bans

- **Family Court:** no identifying information without leave where a person under 18 or a vulnerable person is involved [V][COURTS-PUB]. Up to 3 months' prison or $2,000, or $10,000 for a company [V][MOJ-FC]. The same rules cover care and protection cases [S†][OT437A] and Care of Children Act cases [S†][COCA].
- **Youth Court:** no report without leave. The names of the young person, parents, guardians, school and complainant can never be published [V][YC].
- **Anonymous witnesses:** Evidence Act 2006 sections 111 and 113 [V][COURTS-PUB].
- **Refugee and protection claims:** even the existence of a claim is confidential, Immigration Act 2009 section 151 [V][COURTS-PUB].

The courts' summary used here is dated August 2020.

### 5.3 Criminal Disclosure Act 2008

**What is withheld.** Section 16 allows withholding, including victims' contact details, and requires the rest of the document to be disclosed if the protected part can be protected "by deletion, summary, or otherwise" [S†][CDA16]. Section 17 covers a witness's or informant's address, email, fax and phone number, which "may be disclosed to the defendant only with the leave of the court" [V][POL-DISC].

**Who redacts.** Police do, before disclosure. The officer in charge decides. Marker pens and covering text are banned, and Adobe Acrobat is the approved tool [V][POL-DISC]. The Police process is a useful benchmark: mark up, supervisor review, apply, remove metadata, and keep the marked-up version. Every redaction is given a legal ground. Even files with nothing to redact are sanitised [V][POL-ERED]. Their sample file names include a surname, so file names need checking too.

**What the defence may do with disclosure.** I found no general limit in the extracts of the Act I saw, but I could not read the whole Act. Text searches of Police's disclosure instructions [V][POL-DISC] and the Solicitor-General's disclosure guideline [V][SG-DISC] found none either. In 2025 the Court of Appeal refused to imply an undertaking like the one for civil discovery: "we find against there being an implied undertaking" [V][NZCA30]. That case concerned a Crown Solicitor passing documents to Police, so it does not settle the position of defence lawyers. Limits that do exist:

- Court orders can carry conditions: section 17 leave [V][POL-DISC] and section 30 orders [S†][CDA30].
- In [2022] NZCA 599 the Court of Appeal upheld conditions on helicopter footage because of the risk of wider distribution. Corrections held a copy for the defendant to view, to go back to the Crown when the case or his custody ended [V][POL-DISC] (Police summary; I did not open the judgment).
- The Act lets a judge ban or limit copies of some disclosed information. The extract did not show which kinds [S†][CDA].
- Suppression, privacy and confidentiality duties still apply (sections 5.1, 5.6 and 5.7), as do the special rules in section 5.4.

Inference: let users record any conditions or return date attached to a document.

**Pending change.** A 2024 Bill would extend section 17 to work addresses [V][BILL117]. The Ministry still lists it as introduced [V][MOJ-REG].

### 5.4 Documents with their own copying rules

**Transcripts of Police video interviews with victims and witnesses.** The Criminal Disclosure Act does not apply to these. The Evidence (Video Records and Very Young Children's Evidence) Regulations 2023 do [V][POL-DISC].

- A defence lawyer may use a transcript only in connection with the proceeding, regulation 21 [S†][EVREG21].
- Copies are banned unless the regulations or a judge allow them. Regulation 46 lets lawyers share electronic copies of transcripts with other lawyers or experts [S†][EVREG].
- Regulation 45 duties apply whether the transcript is edited or unedited [S†][EVREG]. Inference: a redacted copy is probably still covered.
- At the end, "all reasonable steps must be taken to destroy transcripts", though deleting a whole server backup is not expected [V][SG-SV].

**Victim impact statements** (Victims' Rights Act 2002).

- Nobody but the victim may give the offender a copy to keep, section 23 [S†][VRA].
- Anyone who receives or makes a copy must return it to court staff after the case, section 24. Prosecutors and Police are exempt; defence lawyers are not listed [S†][VRA].

Inference: the product should let users flag these documents, list every copy it has made (page images, OCR text, caches, backups, exports), and delete them on request with a record.

### 5.5 Victims and witnesses

- Victims' Rights Act section 16: a victim's contact details may be given in court only with leave [S†][VRA].
- Evidence Act 2006 section 87: a witness's precise address is protected. Sections 110 and 112 allow anonymity orders [S†][EVA].

### 5.6 Privacy Act 2020

| Rule | Effect |
|---|---|
| IPP 3A | In force 1 May 2026. Tell people when you collect their information from someone else, with exceptions that include court proceedings [V][IPP3A] |
| IPP 5 | Reasonable security safeguards. Where a service provider needs the information, do everything reasonably within your power to prevent misuse [V][IPP5] |
| IPP 9 | Do not keep information longer than required [V][IPP9] |
| IPP 11 | No disclosure unless an exception applies. Exceptions include court proceedings, and use in a form that does not identify the person [V][IPP11] |
| IPP 12 | Limits on sending information overseas [V][IPP12] |
| Section 11 | A provider that only stores or processes data for a firm is not treated as holding it. The firm stays responsible [V][OPC-3P] |
| Sections 113 to 118 | Notify serious breaches as soon as practicable [S†][PA2020]. The Commissioner expects this within 72 hours [V][IPP5]. Failing to notify can mean a fine of up to $10,000 [V][OPC-PROS] |

Inference: an offline product avoids most IPP 12 questions. Crash reports, telemetry and support uploads would bring them back.

### 5.7 Lawyers' duties and AI guidance

- **Confidentiality:** chapter 8 of the conduct rules is strict and has no end date. Rule 10.11 requires reasonable steps to secure electronic systems [S†][RCCC].
- **Courts' generative AI guidelines for lawyers** (7 December 2023) [V][COURTS-AI]:
  - "Generally, you should not enter any information into an AI chatbot that is not already in the public domain."
  - "Do not enter any information that is private, confidential, suppressed or legally privileged information."
  - Entering it "could breach suppression orders".
  - This part "may be less relevant" to an in-house chatbot that protects such information, but the underlying duties remain.
- **Law Society guidance** (March 2024) [V][NZLS-AI]: entering client data in a tool may breach privilege and confidentiality, and sending it overseas raises IPP 12. Consider whether client consent is needed. Use fictional data for testing, consider anonymised data where a tool is being trained, and do a privacy impact assessment.
- I found no later version of either. The Supreme Court quoted the courts' companion version for non-lawyers in February 2026 [S†][NZSC1].

Inference: neither document says that redacted or pseudonymised text is safe to enter. Marketing should not say so either.

### 5.8 Court PDF requirements

| Court | Rule |
|---|---|
| Court of Appeal, criminal | Counsel's documents "must" be "in searchable PDF format", and scanned text must go through text recognition. A4 portrait. Usually 300 dpi. File names up to 150 characters, with most punctuation barred [V][CA-CRIM] |
| Supreme Court, criminal | Searchable PDF with bookmarks [V][SC-CRIM] |
| High Court, criminal trial bundles | Follow the senior courts civil protocol [V][HC2019] |
| Senior courts civil protocol | Where practicable: searchable PDF, consecutive page numbers, hyperlinked contents [V][SC-CIV] |
| Criminal filing by email | No file type or searchability rule stated [V][MOJ-EMAIL] |
| File and Pay website | 150MB a file, 10 files and 200MB a filing [V][FILEPAY] |
| District Court, criminal bundles | No rule found |

**Conflict with image-only export: yes.** Inference: export the redacted page image, then create new hidden text by running OCR on that redacted image. Never copy text across from the original. Keep page size, order and numbering, and rebuild bookmarks from checked text. The Court of Appeal's guide of under 50kB a page is for printed text [V][CA-CRIM], so page images will be larger and exports may need splitting.

**Coming change: a mandatory court portal.** The new court system, Te Au Reka, is due in the District Court (criminal and Youth Court cases included) and the High Court.

- **When:** late 2027 to early 2028 in the consultation paper [V][TAR-PAPER]; the second half of 2027 on the project page [V][TAR].
- **What:** draft criminal rules would make lawyers and public prosecutors use it to give documents to the court, and receive them from it, unless exempted [V][TAR-RULES].
- **Format:** a text search of the draft rules and the paper found nothing on PDF, searchable text or page numbers.
- **Disclosure** between the parties would stay outside the system. Whoever files a document must identify highly sensitive content [V][TAR-PAPER].
- **Status:** consultation closed on 16 November 2026 [V][TAR-CONS]. The rules are not final.

### 5.9 Record keeping and evidence integrity

- **Client files:** a 2014 Law Society opinion says no general period is laid down but recommends 10 years, with a review at six [V][NZLS-RET]. Trust account records: at least six years [V][NZLS-TAG].
- **Electronic records:** must stay "complete and unaltered" [S†][CCLA]. Inference: a redacted copy cannot replace the original. Keep the original untouched, with a hash.
- **Altered documents:** altering or reproducing a document with intent to deceive is an offence, Crimes Act 1961 section 258 [S†][CRIMES]. Inference: mark redactions visibly and label the copy as redacted.
- **Prosecution records:** the Solicitor-General requires a record of what was withheld and why [V][SG-DISC]. High Court practice allows "lawful and appropriate redactions" [V][HC2023].
- I found no rule setting how long a redaction audit log must be kept. Inference: the log will itself contain sensitive data, so store references, not the redacted text.

## 6. Names and language

### 6.1 Te reo Māori

From Te Taura Whiri i te Reo Māori's orthography guidelines, 2012 version [V][TTW]:

- The macron is the standard mark for a long vowel. Forms such as "aahua" are not recommended, but some people prefer double vowels in their own names [S][SPINOFF].
- For living people, use the spelling they use. So one name can appear with macrons, with double vowels, or plain.
- Some double vowels are correct because two word parts meet (whakaaro, manaaki). Fold vowels for matching only; never change displayed text.
- "Te" is a separate word at the start of a name. Ngā, Ngāi, Ngāti and Te Āti are separate words in tribal names.
- Hyphens vary: Te Whanganui-a-Tara and Te Whanga-nui-a-Tara are both accepted.
- Some dialects use an apostrophe (w'are).

**Old fonts.** That PDF's own page headers extract as "Mäori" while the body gives "Māori". Older documents can therefore hold ä, ë, ï, ö, ü where the page shows macrons. Treat them as equal when matching.

### 6.2 Pacific names

- **Samoan:** an apostrophe marks the glottal stop. Macrons are contested and were excluded from writing by Samoa's education department, so expect both forms [V][MPP-SM]. A chiefly (matai) title goes before the given name [S][CA-SM].
- **Tongan:** the apostrophe is a letter of the alphabet. A macron, an acute accent and a double vowel are all in use [V][MPP-TO].
- **Passport records:** "The use of apostrophes in Pacific Island names is often inconsistent", so names are also stored without them to be findable [V][DIA-PP].

Inference: match across ' ‘ ’ ʻ ` and no mark at all.

### 6.3 Other patterns that break "First Last"

- **Multi-word parts:** "Van der Walt, Te Huia". Given names may also have several words, and their order carries no rank [V][DIA-NAMES].
- **Single names:** recorded in the surname field on passports [V][DIA-PP] and in the government standard [S†][NAME-STD].
- **Police records:** "FAMILY/First/Middle". Surnames are often in capitals, and the family name may come first. Separate types exist for alias, nickname, tag, maiden name and internet identity [V][POL-NRS6]. Each needs its own entry in a case's protected-names list.
- **Chinese:** family name first, then one or two characters written joined, hyphenated or split. Order is often reversed in English, and a Western name may be added [S][CA-CN].
- **Indian:** many Sikhs use Singh or Kaur. South Indian names may use a father's initial instead of a surname [S][CA-IN]. Singh is the most common family name registered for newborns [S][RNZ], so it identifies nobody alone and will over-match.

### 6.4 Data for synthetic test files

| Data | Licence |
|---|---|
| Baby names 1900 to 2025, CSV, names used at least 10 times in a year | CC BY 4.0 [V][DIA-BABY] |
| LINZ NZ Addresses, updated weekly, includes plain-letter versions of names | CC BY 4.0 [V][LINZ-ADDR] |
| LINZ place names (NZ Gazetteer) | CC BY 4.0 [S†][LINZ-NAMES] |
| NZ Post Postcode Directory | Personal use only [V][POST-PCD] |
| NZ Post address dataset | Commercial licence $36,400 a year plus GST to include in customer software [V][POST-NZAD] |

LINZ addresses are real, so mix street, number and town in synthetic files. I found no openly licensed New Zealand surname list.

## 7. Not checked, or in conflict

- **Legislation wording:** every [S†] item needs checking on the live site, above all Criminal Procedure Act sections 194 to 211 and the 2023 evidence regulations.
- **Police and statute disagree:** Police instructions say a witness's address may be given with the witness's permission. Section 17 as they quote it allows it only with the court's leave [V][POL-DISC].
- **Trailer plates:** NZTA's page does not show the newer patterns that Wikipedia lists.
- **NHI:** official standard not opened, current edition unclear (2024 or 2025), and remainder 0 in the new format unconfirmed.
- **District Court:** no PDF format rule found for criminal bundles. That is not proof that none exists.
- **Not checked:** PRN and CRN lengths with Police or the Ministry of Justice; Corrections' own numbering; medical registration formats; anti-money-laundering record rules.

## Sources

[IR-PAYDAY]: https://www.ird.govt.nz/-/media/project/ir/home/documents/digital-service-providers/iir-file-upload-specification/payday-filing-file-upload-specification.pdf
[IR-CALC]: https://www.ird.govt.nz/-/media/project/ir/home/documents/digital-service-providers/software-providers/payroll-calculations-business-rules-specifications/payroll-calculations-and-business-rules-specification.pdf
[IR-NOTICE]: https://www.ird.govt.nz/updates/news-folder/2026/increase-to-ird-number-validation-upper-limit
[STDNUM]: https://arthurdejong.org/python-stdnum/doc/stdnum.nz.ird
[PNZ]: https://www.paymentsnz.co.nz/resources/industry-registers/bank-branch-register/
[HNZ-NHI]: https://www.healthnz.govt.nz/health-professionals/guidance-standards/topic/health-identity/national-health-index-nhi/upcoming-changes-to-the-nhi
[NHI-LIB]: https://docs.rs/nhi/latest/src/nhi/lib.rs.html
[NZCDI]: https://www.healthnz.govt.nz/health-professionals/guidance-standards/topic/data-and-standards/health-information-standards/nz-core-data-for-interoperability/nzcdi-2026-release
[NZBN]: https://www.nzbn.govt.nz/whats-an-nzbn/about/
[CDQ]: https://meta.cdq.com/DataModel:CDQ/Business_Partner/Identifier/NZ_BN
[GS1UK]: https://www.gs1uk.org/sites/default/files/how_to_calculate_your_check_digit.pdf
[CO-DATA]: https://www.companiesoffice.govt.nz/data-services/available-data/business-entity-data/
[NZTA-DL]: https://fyi.org.nz/request/29020
[GAZ-DL]: https://gazette.govt.nz/notice/id/2023-sl1832
[POL-NRS2]: https://www.police.govt.nz/sites/default/files/publications/nrs-part-2-recording-offences-and-incidents-280526.pdf
[POL-NRS6]: https://www.police.govt.nz/sites/default/files/publications/nrs-part-6-recording-people-and-organisations-111226.pdf
[POL-FAQ]: https://www.police.govt.nz/faq/what-happens-after-i-make-police-report
[POL-INF]: https://www.police.govt.nz/about-us/infringement-services/payments/frequently-asked-questions
[POL-ACR]: https://fyi.org.nz/request/23552/response/95413/attach/4/NZ%20Police%20Acronyms.pdf
[POL-DISC]: https://www.police.govt.nz/sites/default/files/publications/criminal-disclosure-051026.pdf
[POL-ERED]: https://www.police.govt.nz/sites/default/files/publications/electronic-redaction-271123.pdf
[MOJ-PPN]: https://www.justice.govt.nz/fines/about-fines/pay-a-fine-online/
[MOJ-LA]: https://www.justice.govt.nz/fines/help-and-services/legal-aid-debt/
[NZQA]: https://www.nzqa.govt.nz/nqfdocs/ncea-resource/exams/2023/91908-cat-A-2023.pdf
[MSD]: https://www.workandincome.govt.nz/online-services/request-client-number
[INZ-PAY]: https://www.immigration.govt.nz/formshelp/2021-resident-visa-payment-form
[INZ-ETA]: https://www.immigration.govt.nz/formshelp/nzeta-change-request
[ACC45]: https://www.acc.co.nz/for-providers/provider-news-and-events/provider-news/new-acc45-claim-numbers-started-in-november
[HPI]: https://www.tewhatuora.govt.nz/health-services-and-programmes/health-identity/health-provider-index/hpi-information-for-health-providers/hpi-questions-and-answers
[DOB]: https://www.data.govt.nz/assets/Uploads/Data-content-standards/Date-of-birth-data-content-standard-V3.3.pdf
[LEG-PLATE]: https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2011/79/en/latest/
[NZTA-PLATE]: https://fyi.org.nz/request/15755-number-plate-format
[NZTA-FACTS]: https://www.nzta.govt.nz/roads-and-rail/research-and-data/fascinating-facts/number-plates
[NZTA-SERIES]: https://nzta.govt.nz/assets/About-us/docs/oia2-2023/OIA-12187-attachment-1.pdf
[WIKI-PLATE]: https://en.wikipedia.org/wiki/Vehicle_registration_plates_of_New_Zealand
[NAD]: https://www.nad.org.nz/assets/ResourceLinks/NAD-Rules-v7.0.pdf
[NAD-REG]: https://www.nad.org.nz/number-register/export?ServiceCategoryID=6
[ITU]: https://www.itu.int/dms_pub/itu-t/oth/02/02/T02020000990003PDFE.pdf
[WIKI-TEL]: https://en.wikipedia.org/wiki/Telephone_numbers_in_New_Zealand
[POST]: https://nzpost.co.nz/sites/nz/files/2021-10/adv358-address-standards.pdf
[POST-PCD]: https://www.nzpost.co.nz/about-us/who-we-are/terms-conditions/postcode-directory-terms-conditions
[POST-NZAD]: https://www.nzpost.co.nz/business/shipping-in-nz/quality-addressing/nz-address-dataset
[LINZ-ADDR]: https://data.linz.govt.nz/layer/123113-nz-addresses/
[LINZ-NAMES]: https://data.linz.govt.nz/layer/52424-nz-place-names-polygons-nzgb/
[DIA-BABY]: https://catalogue.data.govt.nz/dataset/baby-name-popularity-over-time
[IDOL]: https://cabs.microfocus.com/documentation/idol/knowledge-discovery-26.2/EductionGrammars_26.2_Documentation/Help/Content/GrammarReference/cc_nz.htm
[WIKI-PASS]: https://en.wikipedia.org/wiki/New_Zealand_passport
[DIA-N379]: https://www.dia.govt.nz/press.nsf/d77da9b523f12931cc256ac5000d19b6/4bc9600e4f1566a8cc256e85001b9d39!OpenDocument
[DIA-OIA]: https://www.dia.govt.nz/diawebsite.nsf/Files/OIA-Releases-2026/$file/OIA-2526-0385.pdf
[CPR]: https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2012/415/en/latest/
[JDO]: https://justice.govt.nz/courts/decisions/jdo/jdo-help/
[STYLE]: https://lawfoundation.org.nz/style-guide2018/chapter-pt.3.4.5.html
[MOJ-EMAIL]: https://www.justice.govt.nz/about/lawyers-and-service-providers/guidelines-to-practitioners-for-filing-criminal-documents-via-email/
[FSA-CODE]: https://www.firearmssafety.govt.nz/sites/default/files/2025-09/Firearms%20Safety%20Code_0.pdf
[FSA-MARK]: https://www.firearmssafety.govt.nz/sites/default/files/2023-06/FSA%20Markings%20on%20Arms%20items%20and%20parts_007.pdf
[QID]: https://fyi.org.nz/request/19543/response/74780/attach/html/3/OIA%2001%2022%2015825%20Final%20response.pdf.html
[PA-QID]: https://policeassn.org.nz/news/qid-pro-quo
[MS-DL]: https://learn.microsoft.com/en-us/purview/sit-defn-new-zealand-drivers-license-number
[MS-SWN]: https://learn.microsoft.com/en-us/purview/sit-defn-new-zealand-social-welfare-number
[JSUIC]: https://www.privacy.org.nz/privacy-principles/codes-of-practice/justice-sector-unique-identifier-code-2020/justice-sector-unique-identifier-code-2020-in-force-1-december-2020/
[CPA]: https://www.legislation.govt.nz/act/public/2011/81/en/latest/
[CPA200]: https://www.legislation.govt.nz/act/public/2011/0081/latest/dlm3360346.html
[CPA202]: https://www.legislation.govt.nz/act/public/2011/0081/latest/DLM3360349.html
[CPA203]: https://www.legislation.govt.nz/act/public/2011/0081/latest/dlm3360350.html
[CPA211]: https://www.legislation.govt.nz/act/public/2011/0081/latest/DLM3865769.html
[HAYNE]: https://www.justice.govt.nz/assets/Documents/Decisions/2017-NZSC-59-ASG-v-Harlene-Hayne-Vice-Chancellor-of-the-University-of-Otago.pdf
[COURTS-PUB]: https://www.courtsofnz.govt.nz/assets/7-Publications/5-Resource-sheets/Statutory-Prohibitions-on-Publication-for-media.pdf
[MOJ-FC]: https://www.justice.govt.nz/family/family-court/after-the-family-court/restrictions-on-publishing-information/
[OT437A]: https://www.legislation.govt.nz/act/public/1989/24/en/latest/sections/DLM154555/
[COCA]: https://legislation.govt.nz/act/public/2004/0090/latest/DLM317970.html
[YC]: https://districtcourts.govt.nz/media-information/information-for-news-media-covering-district-court/media-and-reporting-protocol-in-the-youth-court
[CDA]: https://legislation.govt.nz/act/public/2008/38/en/latest/
[CDA16]: https://www.legislation.govt.nz/act/public/2008/0038/latest/DLM1378869.html
[CDA30]: https://www.legislation.govt.nz/act/public/2008/0038/latest/DLM1378886.html
[BILL117]: https://disclosure.legislation.govt.nz/assets/disclosures/bill_government_2024_117.pdf
[MOJ-REG]: https://www.justice.govt.nz/justice-sector-policy/key-initiatives/regulatory-systems-justice-amendment-bills/
[NZCA30]: https://www.lawsociety.org.nz/assets/Professional-practice-docs/Case-notes/2025/March-2025/New-Zealand-Police-v-Ormsby-Turner-2025-NZCA-30.pdf?vid=4
[EVREG]: https://www.legislation.govt.nz/regulation/public/2023/0111/latest/whole.html
[EVREG21]: https://www.legislation.govt.nz/regulation/public/2023/0111/latest/LMS689555.html
[SG-SV]: https://www.crownlaw.govt.nz/assets/guideline-documents/SGPG_-Prosecuting-sexual-violence.pdf
[SG-DISC]: https://www.crownlaw.govt.nz/assets/guideline-documents/SGPG_-Disclosure.pdf
[VRA]: https://www.legislation.govt.nz/act/public/2002/39/en/latest/
[EVA]: https://www.legislation.govt.nz/act/public/2006/69/en/latest/
[IPP3A]: https://www.privacy.org.nz/privacy-principles/3a/
[IPP5]: https://www.privacy.org.nz/privacy-act-2020/privacy-principles/5/
[IPP9]: https://www.privacy.org.nz/privacy-act-2020/privacy-principles/9/
[IPP11]: https://www.privacy.org.nz/privacy-act-2020/privacy-principles/11/
[IPP12]: https://www.privacy.org.nz/privacy-principles/12/
[OPC-3P]: https://www.privacy.org.nz/resources-and-learning/a-z-topics/working-with-third-party-providers/
[OPC-PROS]: https://www.privacy.org.nz/about-us/opc-policies/prosecution-policy-2/
[PA2020]: https://www.legislation.govt.nz/act/public/2020/31/en/latest/
[RCCC]: https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2008/214/en/latest/
[COURTS-AI]: https://www.courtsofnz.govt.nz/assets/6-Going-to-Court/practice-directions/practice-guidelines/all-benches/20231207-GenAI-Guidelines-Lawyers.pdf
[NZSC1]: https://www.courtsofnz.govt.nz/assets/cases/2026/2026-NZSC-1.pdf
[NZLS-AI]: https://www.lawsociety.org.nz/assets/Professional-practice-docs/Rules-and-Guidelines/Lawyers-and-AI-Guidance-Mar-2024.pdf
[CA-CRIM]: https://www.courtsofnz.govt.nz/assets/6-Going-to-Court/practice-directions/practice-notes/court-of-appeal/electronic-casebooks/caeccr.pdf
[SC-CRIM]: https://www.courtsofnz.govt.nz/going-to-court/practice-directions/practice-notes/supreme-court-criminal-electronic-document-protocol-2020
[HC2019]: https://www.courtsofnz.govt.nz/assets/6-Going-to-Court/practice-directions/practice-notes/high-court/practicenote2019.pdf
[HC2023]: https://www.courtsofnz.govt.nz/assets/6-Going-to-Court/practice-directions/practice-notes/high-court/20230307-High-Court-Practice-Note-Crim-Trial-Disclosure.pdf
[SC-CIV]: https://www.courtsofnz.govt.nz/assets/6-Going-to-Court/practice-directions/practice-notes/all-benches/Senior-Courts-Civil-Electronic-Document-Protocol-2019.pdf
[FILEPAY]: https://www.courtsofnz.govt.nz/file-and-pay
[TAR]: https://www.justice.govt.nz/justice-sector-policy/key-initiatives/te-au-reka/implementation/
[TAR-PAPER]: https://www.justice.govt.nz/assets/Uploads/Documents-Other/Te-Au-Reka-consultation-paper-on-proposed-changes-to-court-rules-to-enable-implementation-in-District-Court-including-Youth-Court-and-High-Court.pdf
[TAR-RULES]: https://www.justice.govt.nz/assets/Uploads/Documents-Other/Criminal-Procedure-E_solution-AmendmentRules2026-draft.pdf
[TAR-CONS]: https://www.justice.govt.nz/justice-sector-policy/key-initiatives/te-au-reka/consultation-on-proposed-changes-to-court-rules-to-support-the-implementation-of-te-au-reka-in-the-district-court-including-the-youth-court-and-high-court/
[NZLS-RET]: https://www.lawsociety.org.nz/assets/Branches-Sections-and-Groups/Property-Law-Section/Guidelines/Ownership-and-retention-of-records-opinion-Apr-2014.pdf
[NZLS-TAG]: https://www.lawsociety.org.nz/assets/Professional-practice-docs/Rules-and-Guidelines/Trust-Accounting-Guidelines-2024.pdf
[CCLA]: https://www.legislation.govt.nz/act/public/2017/5/en/latest/
[CRIMES]: https://www.legislation.govt.nz/act/public/1961/43/en/latest/
[TTW]: https://assets.nationbuilder.com/tetaurawhiri/pages/27659/attachments/original/1644789635/Guidelines_for_Maori_Language_Orthography.pdf
[SPINOFF]: https://thespinoff.co.nz/atea/13-10-2017/get-your-macron-on-a-guide-to-writing-maori-the-right-way/
[MPP-SM]: https://mpia.govt.nz/assets/Resources/Orthography-guidelines/gagana-samoa-orthography-guidelines.pdf
[MPP-TO]: https://mpia.govt.nz/assets/Resources/Orthography-guidelines/lea-faka-tonga-orthography-guidelines.pdf
[DIA-PP]: https://fyi.org.nz/request/31274/response/126258/attach/html/7/Marked%20for%20Release%20Appendix%20C%20Policy%20for%20names%20displayed%20in%20a%20Passport.pdf.html
[DIA-NAMES]: https://www.digital.govt.nz/assets/Uploads/Guide-for-recording-and-use-of-personal-names.pdf
[NAME-STD]: https://www.data.govt.nz/toolkit/data-standards/mandated-standards-register/person-name-standard
[CA-SM]: https://theculturalatlas.org/samoan-culture/samoan-culture-naming
[CA-CN]: https://theculturalatlas.org/chinese-culture/chinese-culture-naming
[CA-IN]: https://theculturalatlas.org/indian-culture/indian-culture-naming
[RNZ]: https://www.rnz.co.nz/news/indonz/542554/indian-surnames-top-list-of-most-common-registered-family-names-for-kiwi-newborns-in-2024
