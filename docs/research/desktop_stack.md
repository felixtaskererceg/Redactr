# Desktop stack, packaging, signing and supply chain for an offline, closed-source Windows product

> **Research note, 24 December 2026: background and sources.** Where it differs from the main documents in `docs/`, follow those. They include later tests. See the [index](README.md) for what the tags mean and what has been overtaken.

Checked 2026-12-24. Tags link to their source. **[V]** = I opened the primary source. **[S]** = secondary source, user report or vendor claim. **[U]** = my judgement or memory. Most pages reached me through a tool that summarises them; Microsoft Learn pages came back in full. Nothing was installed or run. Licence readings are not legal advice.

## Recommendation

**Choose (a): a Python 3.14 engine with a PySide6 UI, built as two processes from the first day.** [U]

- The UI never opens a case PDF. It receives page bitmaps, text and box coordinates over a versioned named-pipe protocol, with no localhost port.
- Engine workers run in a Windows AppContainer without the network capability, so Windows enforces "offline" rather than the product's own code.
- Ship a one-folder build in a signed, per-machine MSI, with the models inside it and no in-app updater.
- Depend on `PySide6-Essentials`, not `PySide6`. Settle LGPL versus commercial Qt before writing UI code.

**The strongest case against it is (c): a C#/WPF UI over the same Python engine.** The engine has to be a separate process anyway, so the second language costs less than it looks [U]. WPF is MIT-licensed [[V]](https://github.com/dotnet/wpf), has UI Automation built into its standard controls [[V]](https://learn.microsoft.com/en-us/dotnet/desktop/wpf/controls/ui-automation-of-a-wpf-custom-control), and runs on a .NET version supported until November 2028 [[V]](https://learn.microsoft.com/en-us/lifecycle/products/microsoft-net-and-net-core). It makes the Qt questions in Part 2 irrelevant. Qt has open screen-reader defects (Part 1). The review screen is what buyers judge, and it is the most expensive part to rewrite [U].

**Why (a) still wins, narrowly** [U]. WPF needs the same custom work: a virtualised page canvas, an overlay layer and an automation peer. Option (c) also gives one person two languages, two build chains and two dependency trees to secure. The process boundary keeps (c) available later.

**What would change my mind**

1. **The gate.** Build the same page canvas in PySide6 and WPF, and test both with NVDA, Narrator and keyboard only, before any other UI work. If PySide6 fails, take (c).
2. Counsel rejects the LGPL terms and the company doesn't qualify for Qt's small-business price.
3. A C# developer joins.

## Part 1. Which stack?

### Takeaway

Python leads on OCR and NLP libraries, .NET on accessibility and licensing. The PDF, OCR and inference code is C or C++ in all five options, so sandboxing the worker matters more than the language around it [U].

Ratings are my judgement [U], based on the findings below.

| Criterion | (a) Python + PySide6 | (b) All .NET | (c) .NET UI + Python | (d) Web UI + Python | (e) Rust |
|---|---|---|---|---|---|
| OCR/NLP/PDF libraries | Strong | Fair; weak for PII | Strong | Strong | Fair |
| Memory safety, attack surface | Native parsers | Native parsers | Native parsers | Weakest: adds a browser engine | Best own code; PDFium still C++ |
| Worker sandboxing | Good | Good | Good | Good | Good |
| Viewer for thousands of pages | Strong | Strong with a custom panel | As (b) | Good | Weak to fair |
| Accessibility | Fair; known bugs | Best | Best | Strong | Weak |
| Package size, reliability | Medium | Small | Medium; two runtimes | Large if WebView2 is bundled | Smallest |
| Signing | Many files | Fewer | Many | Many | Fewest |
| Antivirus false positives | Real risk | Lower | Engine as (a) | Engine as (a) | Little data |
| Licence cost | €0, or Qt at €546/yr | €0 for WPF | €0 | €0 | €0 |
| Solo developer speed | Fastest | Slow on NLP | Medium | Medium | Slowest |
| Maintainability | Good; short open-source Qt patch window | Good on WPF | Two stacks | Browser and npm churn | Pre-release crates |
| Hireability | Good | Fair | Needs both | Good | Not checked |

### Findings

**Attack surface and sandboxing**

- PDFium kept producing memory-corruption bugs in 2026, including CVE-2026-6306, CVE-2026-9958 and CVE-2026-11304 [[S]](https://bugzilla.redhat.com/show_bug.cgi?id=2458778) [[S]](https://bugzilla.redhat.com/show_bug.cgi?id=2485271) [[S]](https://nvd.nist.gov/vuln/detail/CVE-2026-11304).
- Microsoft says "without the network capability, an AppContainer cannot access the network" [[V]](https://learn.microsoft.com/en-us/windows/win32/secauthz/implementing-an-appcontainer).
- Microsoft ran CPython 3.12.2 under Win32 app isolation with no code changes. Network access was blocked and files needed explicit grants [[V]](https://blogs.windows.com/windowsdeveloper/2024/03/06/sandboxing-python-with-win32-app-isolation/). That layer is still labelled preview and needs Windows 11 24H2 [[V]](https://learn.microsoft.com/en-us/windows/win32/secauthz/app-isolation-overview), so call the AppContainer API directly [U].

**Libraries**

| Library | Version and licence | Limits |
|---|---|---|
| Presidio | 2.2.366, MIT [[V]](https://pypi.org/project/presidio-analyzer/) | Python >=3.11, <3.15 |
| spaCy | 3.8.21, MIT [[V]](https://pypi.org/project/spacy/) | Wheels for 3.12 to 3.15 |
| ONNX Runtime | 1.32.0, MIT [[V]](https://pypi.org/pypi/onnxruntime/1.32.0/json) | Windows wheels for 3.11 to 3.14 only |
| pypdfium2 | 5.16.0, BSD-3/Apache-2.0 [[V]](https://pypi.org/project/pypdfium2/) | PDFium isn't thread-safe [[V]](https://lib.rs/crates/pdfium-render), so scale by processes |
| PyMuPDF | 2.3, AGPL or paid [[V]](https://pypi.org/project/PyMuPDF/) | Avoid without a paid licence |
| PDFiumCore (.NET) | 157.0.8100, Apache-2.0 [[V]](https://www.nuget.org/packages/PDFiumCore) | One listed owner |
| PdfPig (.NET) | 0.1.16, Apache-2.0 [[V]](https://www.nuget.org/packages/PdfPig) | "very limited changes to existing PDF documents" |
| RapidOcrNet (.NET) | 4.2.0, Apache-2.0 [[V]](https://www.nuget.org/packages/RapidOcrNet) | Not assessed |

Compressed Windows wheels: PySide6-Essentials 82 MB [[V]](https://pypi.org/project/PySide6-Essentials/), OpenCV headless 48 MB [[V]](https://pypi.org/project/opencv-python-headless/), PyTorch 132 MB [[V]](https://pypi.org/project/torch/), ONNX Runtime about 17 MB [[V]](https://pypi.org/pypi/onnxruntime/1.32.0/json). Running models on ONNX Runtime instead of PyTorch is the biggest size saving [U].

**UI toolkits**

- .NET 10 is supported to 2028-11-14; .NET 8 and 9 both ended on 2026-11-10 [[V]](https://learn.microsoft.com/en-us/lifecycle/products/microsoft-net-and-net-core). WinUI 3 ships in the Windows App SDK, whose major versions get about 12 months of servicing [[V]](https://learn.microsoft.com/en-us/windows/apps/windows-app-sdk/release-channels).
- WPF's `ListView` and `ListBox` virtualise by default. `DocumentViewer` does not, and there is no built-in data virtualisation [[V]](https://learn.microsoft.com/en-us/dotnet/desktop/wpf/advanced/optimizing-performance-controls). WPF panels and canvases have no automation peer, so a custom page view must supply one [[V]](https://learn.microsoft.com/en-us/dotnet/desktop/wpf/controls/ui-automation-of-a-wpf-custom-control).
- Qt claims its Graphics View copes "even with millions of items" [[S]](https://doc.qt.io/qt-6/graphicsview.html).
- A custom Qt canvas must implement `QAccessibleInterface` [[V]](https://doc.qt.io/qt-6/accessible-qwidget.html), and PySide6 exposes the hook for it [[V]](https://doc.qt.io/qtforpython-6/PySide6/QtGui/QAccessible.html).
- In a July 2026 report, NVDA reads the wrong line when the caret is on an empty one, and NV Access attributes that to Qt [[S]](https://lists.qt-project.org/pipermail/interest/2026-July/040498.html). Search results list two more unresolved Qt accessibility bugs [[S]](https://bugreports.qt.io/browse/QTBUG-137860) [[S]](https://bugreports.qt.io/browse/QTBUG-140719).
- Avalonia is MIT. Its Pro tier, €899 per seat per year, includes a PDF viewer [[V]](https://avaloniaui.net/pricing). "Full support" for UI Automation is the vendor's claim [[S]](https://docs.avaloniaui.net/docs/app-development/accessibility).
- Tauri documents Python sidecars [[V]](https://v2.tauri.app/develop/sidecar/). Bundling WebView2 adds about 127 MB, or 180 MB for a fixed runtime [[V]](https://v2.tauri.app/distribute/windows-installer/), and with a fixed runtime you ship the browser patches [[V]](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/evergreen-vs-fixed-version).
- Electron releases a major version every eight weeks and supports the latest three [[V]](https://www.electronjs.org/docs/latest/tutorial/electron-timelines). NCSC NZ warned in November 2025 of an npm compromise affecting almost 500 packages [[V]](https://www.ncsc.govt.nz/alerts/supply-chain-compromise-impacting-npm-ecosystem/).
- Rust's ONNX Runtime binding is still a release candidate, 2.0.0-rc.15 [[V]](https://lib.rs/crates/ort). The pure-Rust renderer hayro admits "many ways to trigger timeouts and OOM errors" [[V]](https://github.com/LaurenzV/hayro). AccessKit is on by default in egui's framework; I couldn't confirm support in Slint or iced [[S]](https://github.com/AccessKit/accesskit).
- Hiring proxy, Stack Overflow 2026: JavaScript 62.0%, Python 58.0%, C# 27.1% of respondents [[V]](https://survey.stackoverflow.co/2026/technology).

### Inferences [U]

- Keep QtPdf and QtWebEngine out of the UI. Either one puts a native document parser in the process that holds the user's session.
- Treat the engine's replies as untrusted. The UI should check image sizes, coordinates and text lengths.
- Within (c), prefer WPF. WinUI's servicing window is short, and Avalonia's accessibility claim needs testing.

### Gaps

- I found no first-hand report of CPython running in the stricter LPAC sandbox.
- One search turned up no .NET PII library, which doesn't prove none exists.
- I found no NZ hiring data, and the Qt bug tracker didn't load.

## Part 2. Qt licensing

### Takeaway

LGPL works for a closed-source app, but its duties clash with some Windows tamper protection. Qt's small-business licence removes those duties for €546 a year. The two can't be mixed in one project, so choose first.

### Findings

PySide6 is at 6.12.1 (1 December 2026), under LGPL-3.0-only, GPL-2.0-only or GPL-3.0-only [[V]](https://pypi.org/pypi/PySide6/json).

**What LGPLv3 section 4 requires** [[V]](https://www.gnu.org/licenses/lgpl-3.0.txt). The right-hand column is my reading [U].

| Duty | In practice |
|---|---|
| Your terms must not restrict modifying the library, or "reverse engineering for debugging such modifications" | EULA carve-out covering Qt, PySide6 and Shiboken |
| 4(a) Prominent notice that the library is used and LGPL-covered | About box, documentation and installer |
| 4(b) Copies of the GPL and LGPL | A `licenses` folder installed with the app |
| 4(c) Library copyright shown with any notices the app displays | About box |
| 4(d) Relinkable form, or a shared library that works with a modified, interface-compatible version | Separate DLLs in a one-folder build, and no check that rejects a replaced Qt DLL |
| 4(e) Installation Information, only where GPL section 6 requires it | Section 6 ties this to a "User Product", defined through "tangible personal property" [[V]](https://spdx.org/licenses/GPL-3.0-only.html). A software-only sale looks outside it; ask counsel |

Qt's own guidance goes further. Full Qt source "has to be delivered even if the library has not been modified at all", or offered in writing, and "the user also needs to be able to run the re-linked binary" [[V]](https://www.qt.io/licensing/open-source-lgpl-obligations). The source must be under your control [[V]](https://www.qt.io/faq/qt-open-source-licensing), so host it yourself.

**Module status in Qt 6.12**

| Status | Modules |
|---|---|
| GPLv3 or commercial [[V]](https://doc.qt.io/qt-6/licensing.html) | Canvas Painter, CoAP, Graphs, GRPC, HTTP Server, Lottie Animation, MQTT, Network Authorization, Qml Compiler, Quick 3D, Quick 3D Physics, Quick Timeline, Virtual Keyboard, Wayland Compositor |
| GPLv3 or commercial, but missing from that list | Charts [[V]](https://doc.qt.io/qt-6/qtcharts-index.html) and Data Visualization [[V]](https://doc.qt.io/qt-6/qtdatavisualization-index.html), both deprecated since 6.10 |
| Commercial only [[V]](https://doc.qt.io/qt-6/qtmodules.html) | Insight Tracker, VNC Server |
| LGPL available | Qt PDF, which wraps PDFium [[V]](https://doc.qt.io/qt-6/qtpdf-index.html); Qt WebEngine, plus Chromium's licences [[V]](https://doc.qt.io/qt-6/qtwebengine-licensing.html) |

**Traps**

- **`pip install PySide6` brings in GPL-only modules.** It pulls Essentials, Addons, WebEngine and Pdf [[V]](https://pypi.org/pypi/PySide6/json). Addons includes Charts, Data Visualization, Graphs and Virtual Keyboard, yet its metadata says LGPL [[V]](https://pypi.org/project/PySide6-Addons/). Licence scanners that read only metadata will miss this [U].
- **No mixing.** "Combining or mixing the Commercial Qt licensing and the Qt Community Edition within the same application or device development project is not allowed" [[V]](https://www.qt.io/development/qt-framework/qt-licensing). Commercial projects must also be developed under the commercial version [[V]](https://www.qt.io/faq/qt-open-source-licensing). Buying later probably needs Qt's agreement [U].
- **Security fixes.** Qt 6.12 has long-term support to 2031-09-30, but "immediate access to LTS releases is limited to commercial customers" [[V]](https://doc.qt.io/qt-6.12/qt-releases.html). On LGPL, expect to follow every minor release [U].

**Prices**

| Option | Price | Conditions |
|---|---|---|
| Qt small business, application (ADE) | €546/yr [[V]](https://www.qt.io/pricing/qt-for-small-business) | At most 3 licences and €1M yearly revenue or funding, counting affiliates. List price applies once eligibility ends [[V]](https://qt.io/terms-conditions/qt-dev-framework/exhibit-2) |
| PyQt6 6.12.2 | GPLv3, or US$670 per developer [[V]](https://www.riverbankcomputing.com/commercial/buy) | One year of updates; Qt licensed separately [[V]](https://www.riverbankcomputing.com/software/pyqt/intro) |
| WPF | Free, MIT [[V]](https://github.com/dotnet/wpf) | None |
| WinUI 3 | Free; repository is MIT [[V]](https://github.com/microsoft/WindowsAppSDK) | Terms of the shipped binaries not confirmed |
| Avalonia | Free, MIT; optional paid tiers at €299 and €899 per seat/yr [[V]](https://avaloniaui.net/pricing) | None |

Commercial Qt users get separate Python wheels and are told not to `pip install pyside6` [[V]](https://doc.qt.io/qtforpython-6/commercial/index.html).

### Inferences [U]

- **Freezing affects compliance.** One-file builds hide Qt inside a self-unpacking EXE, which makes replacing it impractical. PySide6's own Python files also end up inside the EXE by default. PyInstaller's `module_collection_mode` can leave them as loose files [[V]](https://pyinstaller.org/en/stable/hooks.html).
- **Tamper protection pulls the other way.** A developer reported on 16 December 2026 that MSIX files can't be replaced and that Smart App Control blocks a modified Qt DLL [[S]](https://forum.qt.io/post/841236). Whether that breaches the LGPL is a question for counsel.
- **I prefer the small-business licence if the company qualifies.** It would let a security product verify every file it loads, and it brings long-term fixes.

### Gaps

- I found no published Qt price above the small-business limit. Confirm that the small-business edition includes the Python wheels.
- I couldn't establish whether a PyInstaller build picks up the GPL Virtual Keyboard input plugin. Qt's wheel manifest neither names nor excludes it [[V]](https://raw.githubusercontent.com/qtproject/pyside-pyside-setup/dev/build_scripts/wheel_files.py). Make the build fail if any GPL-only Qt DLL appears.

## Part 3. Packaging and installers

### Takeaway

Use a PyInstaller one-folder build inside a per-machine WiX MSI, installed to Program Files. Don't ship one-file builds or a usable `python.exe`.

### Findings

| Tool | Version and licence | Note |
|---|---|---|
| PyInstaller | 6.22.3 [[V]](https://pypi.org/project/pyinstaller/), GPLv2+ with an exception for bundled apps [[V]](https://raw.githubusercontent.com/pyinstaller/pyinstaller/develop/COPYING.txt) | Closed-source output allowed |
| Nuitka | 4.4.4 [[V]](https://pypi.org/project/Nuitka/). **AGPLv3 since 4.0, February 2026** [[V]](https://pypi.org/pypi/Nuitka/4.0/json); 2.8.9 was Apache-2.0 [[V]](https://pypi.org/pypi/Nuitka/2.8.9/json) | A runtime exception allows "terms of your choice" if every module goes through its compilation process [[V]](https://raw.githubusercontent.com/Nuitka/Nuitka/main/LICENSE-RUNTIME.txt) |
| `pyside6-deploy` | Wraps Nuitka, 4.1.1 by default [[V]](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html) | Its page doesn't mention the AGPL |
| cx_Freeze | 8.8.0, PSF-2.0 [[V]](https://pypi.org/pypi/cx-Freeze/json) | |
| Briefcase | 0.4.8, BSD-3 [[V]](https://pypi.org/project/briefcase/) | Builds MSIs with WiX [[V]](https://briefcase.beeware.org/en/stable/reference/platforms/windows/) |
| uv + python-build-standalone | MIT or Apache-2.0 [[V]](https://pypi.org/pypi/uv/json); MPL-2.0 [[V]](https://github.com/astral-sh/python-build-standalone) | Supplies a runtime, not an app package |
| python.org embeddable package | PSF [U] | Meant to be "part of another application" [[V]](https://docs.python.org/3/using/windows.html); the best alternative, with a custom launcher |

**One-folder or one-file**

- One-file unpacks to a temporary folder at every start, leaves it behind after a crash and starts slower. The docs warn against running it as administrator [[V]](https://pyinstaller.org/en/stable/operating-mode.html).
- Windows looks for DLLs in the application's own folder first. Use full paths and `SetDefaultDllDirectories` [[V]](https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-security).

**Antivirus and application control**

- Defender quarantined a Microsoft project's own PyInstaller build in March 2026. It was unsigned and had no version information. The fixes were adding version metadata and turning UPX compression off [[V]](https://github.com/microsoft/apm/issues/487).
- One Defender attack-surface rule blocks programs that lack prevalence, age or trusted-list status. Its reference gives no exemption for signed files [[V]](https://learn.microsoft.com/en-us/defender-endpoint/attack-surface-reduction-rules-reference). The rule does honour path exclusions and file or certificate indicators [[V]](https://learn.microsoft.com/en-us/defender-endpoint/attack-surface-reduction-rules-overview), so give customer IT that guidance.
- "App Control doesn't control scripts run through an unenlightened script host, such as many 3rd-party Java or Python engines" [[V]](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/design/script-enforcement). A signed `python.exe` would hand every user an approved interpreter [U].
- App Control path rules expect folders that only administrators can write to [[V]](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/design/select-types-of-rules-to-create). Per-user installs fail that test [U].

| Installer | Licence or fee | Group Policy | Intune |
|---|---|---|---|
| **MSI built with WiX 7** | US$120/yr for under 20 staff once gross revenue reaches US$10,000; compiling WiX itself from source avoids the fee [[V]](https://docs.firegiant.com/wix/osmf/) [[V]](https://docs.firegiant.com/wix/osmf/faq/) | Yes | Yes |
| Inno Setup 7.1.1 [[V]](https://jrsoftware.org/isdl.php) | Commercial use allowed [[V]](https://jrsoftware.org/files/is/license.txt); purchase requested above US$5,000 revenue but "not strictly required" [[V]](https://jrsoftware.org/isorder.php) | No, EXE | Yes |
| NSIS 3.13 [[V]](https://nsis.sourceforge.io/Download) | zlib/libpng [[V]](https://nsis.sourceforge.io/License) | No, EXE | Yes |
| MSIX | Must be signed [[V]](https://learn.microsoft.com/en-us/windows/msix/overview) | No, not an .msi | Yes |
| Velopack | MIT [[V]](https://github.com/velopack/velopack) | With its MSI option [[V]](https://docs.velopack.io/packaging/installer) | Yes |

- The last two columns rest on two rules. Group Policy software installation takes .msi packages [[V]](https://learn.microsoft.com/en-us/troubleshoot/windows-server/group-policy/use-group-policy-to-install-software). Intune's Win32 route takes silent installers up to 30 GB [[V]](https://learn.microsoft.com/en-us/intune/app-management/deployment/win32).
- WiX v5 stopped getting security fixes on 2026-02-05, and v6 stops on 2027-02-05 [[V]](https://docs.firegiant.com/wix/).
- Outside the Store, MSIX integrity is enforced only if the package declares `uap10:PackageIntegrity` [[V]](https://learn.microsoft.com/en-us/windows/msix/package/signing-package-overview).

### Inferences [U]

- Sign every EXE, DLL and PYD as well as the MSI. Loose Python files carry no signature, so check them against a signed manifest at start-up.
- Compile PyInstaller's bootloader yourself if the stock one triggers detections.

### Gaps

- I found no controlled data on detection rates (signed or unsigned, one-folder or one-file) or on start-up time. Measure both.
- The Velopack pages I opened don't say whether it checks update signatures.

## Part 4. Code signing from New Zealand

### Takeaway

Register the company, then apply early for Microsoft Artifact Signing. Keep an OV certificate as the fallback. Skip EV.

### Findings

| Option | Price | Open to NZ? | Keys |
|---|---|---|---|
| **Microsoft Artifact Signing**, formerly Trusted Signing, generally available since January 2026 [[V]](https://techcommunity.microsoft.com/blog/microsoft-security-blog/simplifying-code-signing-for-windows-apps-artifact-signing-ga/4482789) | US$9.99/month for 5,000 signatures; US$99.99 for 100,000 [[V]](https://azure.microsoft.com/en-us/products/artifact-signing) | Organisations yes; individuals only in the US and Canada [[V]](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart) | Held by Microsoft; your files stay local [[V]](https://learn.microsoft.com/en-us/azure/artifact-signing/overview) |
| OV certificate | Microsoft's estimate US$150–300/yr [[V]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options); SSL.com US$129, plus US$379 for a YubiKey [[V]](https://www.ssl.com/certificates/code-signing/buy/) | Not stated | Hardware key or HSM required since June 2023 [[V]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options) |
| Individual (IV) certificate, SSL.com | US$129/yr [[V]](https://www.ssl.com/certificates/code-signing/buy/) | Needs only government ID [[V]](https://www.ssl.com/products/software-integrity/code-signing/iv/); NZ not stated | As OV |
| EV certificate | US$400+/yr [[V]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options) | Not checked | As OV. Instant SmartScreen trust ended in 2024 (same source) |
| Microsoft Store signing of MSIX | Free worldwide [[V]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options) | Yes | Store distribution only |

- **NZ eligibility looks new, and Microsoft's pages disagree.** The quickstart, updated 20 November 2026, lists New Zealand organisations [[V]](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart). The code-signing options page, dated 10 November, lists only the US, Canada, EU and UK [[V]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options). An MSIX page dated 12 October says "Organizations must have a verifiable tax history of three or more years" [[V]](https://learn.microsoft.com/en-us/windows/msix/package/signing-package-overview). The quickstart and FAQ don't mention that rule.
- Validation takes 1 to 30 business days, with three attempts at supplying documents. It needs a company website, a mailbox on a company-owned domain and an ID check of the representative [[V]](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart), plus a paid Azure subscription [[V]](https://learn.microsoft.com/en-us/azure/artifact-signing/faq).
- Its certificates last 72 hours, so timestamp every signature. Customer allow-lists should pin the profile's identity EKU, an identifier that stays the same across its certificates. Deleting the profile changes it [[V]](https://learn.microsoft.com/en-us/azure/artifact-signing/concept-certificate-management).
- Ordinary certificates issued from 1 March 2026 last at most 460 days, down from 39 months [[V]](https://cabforum.org/2025/11/17/ballot-csc-31-maximum-validity-reduction).
- SmartScreen has no fixed threshold. Microsoft suggests "several weeks and hundreds of clean installs". Publisher reputation carries across releases, and intranet distribution can avoid the prompt [[V]](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation).
- Smart App Control blocks unknown unsigned code [[V]](https://learn.microsoft.com/en-us/windows/apps/develop/smart-app-control/overview). App Control signer rules need RSA keys of up to 4096 bits and don't support ECC [[V]](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/app-control-for-business/design/select-types-of-rules-to-create), so choose RSA.
- SSL.com's entry cloud-signing tier covers 240 signings a year for US$180 [[V]](https://ssl.com/guide/esigner-pricing-for-code-signing/), too few when every DLL is signed [U].

### Gaps

- I couldn't establish whether a newly registered NZ company passes validation, or whether a sole trader fits the quickstart's "Organization or a DBA". Ask Microsoft before relying on it.
- I found no announcement of NZ support, only the quickstart's list.

## Part 5. Software supply chain

### Takeaway

Use Python 3.14, a hash-locked dependency file and a 14-day cool-down. Build offline without credentials. Ship updates as signed MSIs that customer IT deploys.

### Findings

**Python version.** 3.14 still gets bug fixes and is supported to October 2030. Versions 3.11 to 3.13 get security fixes only, and 3.15 arrived on 9 October 2026 [[V]](https://devguide.python.org/versions/). Security-only branches are released as source only [[V]](https://devguide.python.org/developer-workflow/development-cycle/), so python.org offers no patched Windows installers for them [U]. ONNX Runtime and Presidio don't yet support 3.15 (Part 1). Free-threading isn't material here [U].

**Locking.** uv's `exclude-newer` accepts a duration, is stored in `uv.lock` and allows per-package overrides [[V]](https://docs.astral.sh/uv/concepts/resolution/). pip gained `--uploaded-prior-to` in 26.0 [[V]](https://pip.pypa.io/en/stable/news/) and has `--require-hashes` and `--only-binary` [[V]](https://pip.pypa.io/en/stable/cli/pip_install/).

**PyPI compromises.** The last two columns are my judgement [U], except that PyMilvus passing provenance checks was reported. "Not captured" means my notes lack the detail, not that it is unknown.

| Date | Package | Route in | Live for | Hash lock plus cool-down | Attestation check |
|---|---|---|---|---|---|
| Dec 2024 | Ultralytics [[V]](https://blog.pypi.org/posts/2024-12-11-ultralytics-attack-analysis/) | Poisoned build cache, then a leftover API token | Not captured | Stops it | Misses the first wave |
| Mar 2026 | LiteLLM and Telnyx [[V]](https://blog.pypi.org/posts/2026-04-02-incident-report-litellm-telnyx-supply-chain-attack/) | Token stolen through the compromised Trivy scanner | 2h32m and 3h42m | Stops it | Not assessed |
| 21 Oct 2026 | LiteLLM [[V]](https://docs.litellm.ai/blog/security-incident-oct-21-2026) | Stolen GitHub CLI login; the project's workflow published it | About 104 min | Stops it | Probably misses it |
| 17 Nov 2026 | agent-framework [[V]](https://www.elastic.co/security-labs/threat-command/we-caught-the-agent-framework-pypi-compromise-six-minutes-after-it-published) | Not captured; the payload was a `.pth` start-up hook | Under an hour | Stops it | Not assessed |
| 22 Dec 2026 | PyMilvus [[V]](https://socket.dev/blog/pymilvus-compromise) [[V]](https://labs.cloudsecurityalliance.org/research/csa-research-note-pymilvus-release-pipeline-compromise-20261/) | The project's own Trusted Publishing workflow | About 30 min | Stops it | Missed it |

- Attestations "tell you where a PyPI package came from, but not whether you should trust it" [[V]](https://docs.pypi.org/attestations/security-model/). PySide6-Essentials publishes none [[V]](https://pypi.org/project/PySide6-Essentials/#files).
- A hash lock protects only versions already locked. The cool-down covers the moment you update. Keep an override for urgent security fixes, and fail builds on unexpected `.pth` files [U].

**Tools**

| Job | Tool |
|---|---|
| SBOM | cyclonedx-bom 9.0.2, Apache-2.0 [[V]](https://pypi.org/pypi/cyclonedx-bom/json); uv exports CycloneDX 1.5 in preview [[V]](https://docs.astral.sh/uv/concepts/projects/export/) |
| Vulnerabilities | pip-audit 2.10.1, Apache-2.0 [[V]](https://pypi.org/project/pip-audit/); OSV-Scanner, which can use an offline database [[V]](https://google.github.io/osv-scanner/usage/offline-mode/) |
| Licences | pip-licenses 6.0.2, MIT, with `--allow-only` [[V]](https://pypi.org/project/pip-licenses/); ScanCode, Apache-2.0, which scans files [[V]](https://github.com/aboutcode-org/scancode-toolkit) |

CycloneDX suits better than SPDX here because these Python tools emit it directly. Add PDFium, Qt, OpenCV and ONNX Runtime to the SBOM by hand, because Python tools see the wheel and not the DLLs inside it [U].

**Updates.** TUF says "Clients MUST NOT trust an expired file" [[V]](https://theupdateframework.github.io/specification/latest/). A machine that never goes online would eventually reject good metadata, so TUF fits badly. Use a signed MSI plus a release manifest signed with an offline key. The manifest should hold the version and all file and model hashes, and the app should refuse downgrades. Sigstore's keyless mode relies on online identity and a public log, so an ordinary offline key suits these customers better [U].

**Models.** Pin the full commit hash with `revision` [[V]](https://huggingface.co/docs/huggingface_hub/guides/download). Pickle files can run code when loaded [[V]](https://huggingface.co/docs/hub/security-pickle), so accept only ONNX or safetensors, ship them in the MSI and check SHA-256 on load [U]. The `model-signing` tool works with ordinary key pairs [[V]](https://raw.githubusercontent.com/sigstore/model-transparency/main/README.md).

### Gaps

I didn't check the authors, training data or licences of any specific model.

## Part 6. Testing stack

### Takeaway

All are usable in a closed-source product, since none ships with the app [U]. Only pytest-qt looks at risk.

| Tool | Version | Licence | Note |
|---|---|---|---|
| pytest | 9.2.0 [[V]](https://pypi.org/pypi/pytest/json) | MIT | |
| Hypothesis | 6.177.3 [[V]](https://pypi.org/project/hypothesis/) | MPL-2.0 | Suits coordinate and text-mapping tests [U] |
| pytest-qt | 4.5.0 [[V]](https://pypi.org/project/pytest-qt/) | MIT | Last release July 2025; classifiers stop at Python 3.13 |
| Ruff | 0.17.8 [[V]](https://pypi.org/project/ruff/) | MIT | |
| mypy | 2.5.0 [[V]](https://pypi.org/pypi/mypy/json) | MIT | Preferred type checker [U] |
| pyright | 1.1.414 [[V]](https://pypi.org/project/pyright/) | MIT | The PyPI wrapper downloads Node at run time, outside the hash lock |
| ty | 1.5.0 [[V]](https://pypi.org/pypi/ty/json) | MIT | Marked production/stable; not evaluated |
| import-linter | 2.18 [[V]](https://pypi.org/pypi/import-linter/json) | BSD-2-Clause | Can enforce that UI code never imports the PDF engine |
