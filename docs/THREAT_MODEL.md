# Threat model

Status: **proposed** (24 December 2026). It covers the first offline release on one Windows PC. Controls marked "planned" do not exist yet.

> This product is not authorised for real confidential legal documents until independent security evaluation and the necessary legal and operational approvals are complete.

## 1. What needs protecting

| Asset | Why it matters |
|---|---|
| Identity register (real names linked to pseudonyms) | One copy undoes every redaction in the case |
| Original documents | Confidential, possibly suppressed or privileged, and evidence that must stay unaltered |
| Working copies: page pictures, OCR text, suggestions, internal reports | Contain the same information as the originals |
| Redacted output | Harmful if it is wrong and trusted |
| Keys and passphrase | Open everything above |
| The program and its models | A tampered copy could hide misses or steal data |

## 2. Who might cause harm

- **A document author**, who sends a malicious PDF through disclosure.
- **The recipient of a redacted file**, who may know the case, hold a similar document and have a short list of names.
- **A thief** with the laptop or its disk.
- **Another user** of the same PC or office network.
- **A supplier compromise**, through a package, model or update.
- **An honest mistake** by the reviewer. This is the most likely cause of harm.

**Assumed to be sound:** Windows and its updates, the PC's hardware, and the signed-in user. Administrators are covered by T33, because the software cannot defend against them.

## 3. Where trust changes

1. Document file into the sandboxed reader
2. Reader's reply into the engine
3. Engine to the window
4. Case store to disk
5. Quarantined export to the user's folder
6. Packages and models into the build
7. Installer to the customer's PC

Everything crossing lines 1, 2, 6 and 7 is treated as untrusted and checked.

## 4. Threats, controls and what remains

All controls are planned. "Tried" means a feasibility test showed that the approach works.

### Hostile files

| Threat | Control | Tried | What remains |
|---|---|---|---|
| T1. Malicious PDF takes over the reader | Sandbox: no network, no other files, no child programs, no view of the screen, clipboard or user's settings. One document per worker | Yes | A flaw in Windows itself. The worker can still read PC-wide settings, such as the names of user accounts |
| T2. Hijacked reader lies, to hide text or to smuggle it out | OCR runs in a different process, on the picture. Two sandboxed programs count pages separately. The engine judges the text layer | Partly | **Real.** The hijacked reader makes the picture, and the picture is exported. It could leave text out, or hide text from the same document in it |
| T3. File built to exhaust memory or time | Limits on memory, time, page size and page count. The page is marked as failed | Memory limit yes | Slower processing |
| T4. Document text tries to give instructions | No language model runs on documents. Text is only data | By design | Must be reassessed if a language model is ever added |
| T5. User's search pattern hangs the program | RE2 only, which cannot hang | Library checked | A pattern that matches far too much |
| T6. Output doubles as another file type | The structure check allows only the expected objects, with nothing before or after | No | Low risk |
| T35. Document text makes the window load a file or contact another computer | All document text is shown as plain text, tooltips included. A test feeds in markup | The fault is confirmed: by default Qt loaded a picture file named in the text | A new screen that forgets the rule. The test looks for this |

### Incomplete redaction

| Threat | Control | Tried | What remains |
|---|---|---|---|
| T7. Hidden content survives | Pages rebuilt from pixels, plus a strict structure check | Yes | None known in the tested cases |
| T8. OCR misses text | Two checks for unexplained marks, retries with stronger settings, page sign-off | Yes | **Real.** Faint text, handwriting nobody notices, and text misread with confidence. On photocopies the best method left about 8% of name words not fully covered |
| T9. Name found, but box too small | Character boxes, padding, solid-box check worked out from the decisions | Yes | Unusual fonts and damage |
| T10. Traces beside the box | Surroundings reduced to plain paper and plain ink | Yes, on synthetic pages | Real scanners. In testing 74 of 1,680 comparisons still differed, by three pixels at most |
| T11. Box width hints at the name | Optional whole-line cover, and a warning | No | **Real and permanent** where only the name is covered |
| T12. Covered in one place, visible in another | Comparison across the case. The finished file is searched again, and each hit is judged by its place | No | Paraphrases and nicknames nobody registered |
| T13. A page or picture fails to draw | Warnings for blank pages and for pictures that do not load fully | Failure confirmed | Damage that looks like noise or a small loss. A reviewer who accepts the warning without looking |
| T14. Pages silently skipped | A status for every page, and export blocked | Failure confirmed | A fault in the status logic itself |
| T15. A person is identified from context | Warning text, and prompts about workplaces, relationships and places | No | **Cannot be solved by software** |
| T34. A decision changes after sign-off, and the old page goes out | A sign-off covers one exact finished page. Any change reopens it | No | A fault in that logic. Random sequences of actions are tested |

### Data at rest and in use

| Threat | Control | Tried | What remains |
|---|---|---|---|
| T16. Stolen laptop or disk | Everything in the case folder is encrypted. Start-up warning if the drive is not | Encryption yes, warning no | Weak passphrase. Originals the user left unencrypted |
| T17. Another user of the PC opens a case | Windows account protection plus a passphrase | Partly | An administrator can defeat this |
| T18. One case leaks into another | Separate folder, database and key. Workers restarted between cases | Partly | None known |
| T19. Malware running as the user | Not defended while a case is open | No | **Accepted.** Keep the PC managed and patched |
| T20. Names in logs, crash reports, file names or command history | Logs hold our own codes, never an error's own text. Names and passphrases are never typed into a command. No crash upload. Neutral output names, numbered without regard to file names | Fault confirmed: 10 of 11 ordinary Python errors carried the name that caused them | Dumps made by an administrator. A register file that the user keeps unencrypted |
| T21. Deleted data recovered | Encrypt first, then destroy the case key and the Windows secret kept outside the folder | Partly | The firm's recovery copy together with an old copy of the folder. Whole-PC backups. Originals and released files |
| T33. Compromised administrator account | None. An administrator can read memory, replace programs and capture the passphrase | No | **Accepted.** Depends on how the firm manages its administrators |
| T36. Sensitive temporary files | Nothing unencrypted is written to disk. Workers have nowhere to write | Workers yes | Windows may copy memory to its page and hibernation files. Only an encrypted drive protects those |

### Data leaving the PC

| Threat | Control | Tried | What remains |
|---|---|---|---|
| T22. Our code or a library uses the network | No network code, and Python's and Qt's networking modules left out of the build. Sandbox blocks it for workers. Installer firewall rule. Every release tested | Sandbox yes. Module removal partly | A few libraries keep unused links to Windows networking. Windows itself can open network addresses given as file paths, so T35 matters here too |
| T23. ONNX Runtime reports usage to Microsoft | Switched off before it loads, and it loads only inside the sandbox | Sandbox yes | The library's documentation says reporting is on by default |
| T24. OneDrive or similar copies working files | Refuse synced folders for the case store. Warn on import and export | No | Sync tools that do not register with Windows |
| T25. Antivirus uploads a suspicious file | Read the Defender setting and warn | Setting read | The firm must set the policy. A malicious PDF is exactly what gets flagged |
| T26. Clipboard history, screenshots, Recall | Mark copied text as excluded. Hide sensitive windows from capture | No | A photograph of the screen |

### Supply chain and updates

| Threat | Control | Tried | What remains |
|---|---|---|---|
| T27. Compromised package or model | Locked hashes, 14-day delay, wheels only, model hashes, offline build | Partly | A compromise that stays hidden for longer |
| T28. Malicious or older update | Signed installer, signed file list, refusal to downgrade | No | Theft of the signing key. Qt's own files, if its free licence is used |
| T29. Late security fixes | Ability to replace PDFium quickly, and vulnerability checks on every build | No | The gap before a fix exists |

### Misuse and misunderstanding

| Threat | Control | Tried | What remains |
|---|---|---|---|
| T30. User treats "verified" as "safe" | Fixed limitation text on every report and export screen | No | People do not always read it |
| T31. Reviewer clicks through, or a script signs off | Warnings answered one at a time. Sign-off needs a code issued when the page is displayed. Method of sign-off recorded | No | **Real.** The code shows that a page was displayed, not that it was read. Needs watching in the pilot |
| T32. Internal report disclosed by mistake | Kept inside the case, clearly labelled. The shareable report is separate | No | A determined user |

## 5. What the product may and may not claim

| Allowed, once tested | Not allowed |
|---|---|
| "Documents are processed on this computer, and the application makes no network connections during processing." | "Nothing ever leaves your computer." Windows, sync tools and antivirus are outside our control |
| "The approved areas have been permanently replaced in the output." | "All identifying information has been removed." |
| "When the output was read again, no protected name was found, except where a reviewer chose to leave it." | "This document is anonymous" or "complies with the suppression order" |
| "The report shows which version processed which files." | "Certified redaction" |
| | "Safe to use with AI tools" |

## 6. Legal facts that affect security

Not legal advice. A lawyer should confirm the current wording before anyone relies on it.

- Name suppression covers particulars likely to identify a person, not only the name.
- The Supreme Court has said that telling one person, or a few, can count as publication where it undermines the order. It does not cover people with a genuine need to know (*ASG v Hayne* [2017] NZSC 59). Sending an under-redacted file to one wrong person could therefore matter.
- Transcripts of Police video interviews and victim impact statements have their own copying, return or destruction rules. The product must be able to list and delete every working copy it made.
- The courts' guidelines on generative AI tell lawyers not to enter private, confidential, suppressed or privileged information. They do not say that redacted text is safe.

## 7. Before any real document is used

1. Independent security review, including attempts to escape the sandbox and recover redacted content
2. Independent accuracy testing on realistic material, with permission
3. Legal review of claims, licences and customer terms
4. A plan for reporting vulnerabilities and shipping urgent fixes
5. Written approval from the firm that will use it
