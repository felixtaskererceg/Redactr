# Windows sandboxing, local key protection and OS leak channels

> **Research note, 24 December 2026: background and sources.** Where it differs from the main documents in `docs/`, follow those. They include later tests. See the [index](README.md) for what the tags mean and what has been overtaken.

**Research date:** 2026-12-24

**Tags:** [V] primary source opened. [S] secondary source, or a primary document seen only through search extracts. [U] from memory, not verified. [L] read-only check on the development PC (Windows 11 Pro). TEST marks points for the hands-on work.

**Method limits:** Microsoft Learn pages were read as full text. Most other sites came through an extraction tool, so re-check wording before quoting it. No sandbox code was run.

## Part 1. Sandboxing a worker process

### Takeaway
Run every native parser in a short-lived AppContainer, one document per worker, with zero capabilities, child processes forbidden, win32k disabled, a kill-on-close job, and inherited handles only. Try the stricter LPAC form first. AppContainer is the only per-process option here that Microsoft services as a boundary, and it works on Windows 10 and 11 with no documented admin requirement.

### Cited findings

#### 1.1 Which measures are real boundaries
Source: [MSRC servicing criteria](https://www.microsoft.com/en-us/msrc/windows-security-servicing-criteria), updated 20 May 2026 [V].

| Mechanism | Status |
|---|---|
| AppContainer | **Boundary.** "An AppContainer-based sandbox process cannot access or tamper with code and data outside of the sandbox", based on its capabilities [V] |
| Hyper-V VM | **Boundary** [V]. Windows Sandbox [runs a separate kernel under the hypervisor](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/) [V], but the criteria page does not name it |
| User, session, process | **Boundaries** [V]. The process entry covers an "unauthorized" process, so it does not promise protection from same-user code (inference) |
| ACG, CIG, child-process restriction, DEP, ASLR, CFG, UAC, PPL | Defence in depth, not serviced by default [V] |
| Administrator to kernel; Windows Server containers | Explicitly not boundaries [V] |
| Job objects, restricted tokens, integrity levels, LPAC, win32k lockdown, MXC | Not named on the page [V]. LPAC is a stricter AppContainer, so that entry should apply (inference). Treat the rest as defence in depth |

#### 1.2 What each blocks

| Mechanism | Files and registry | Network | New processes | GUI and clipboard | Admin / OS |
|---|---|---|---|---|---|
| Job object | No | No, only an [outgoing bandwidth cap](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_net_rate_control_information) [V] | Yes, with a one-process limit. Children made through WMI [escape the job](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) [V] | Yes, by [UILIMIT flags](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_ui_restrictions): clipboard read 0x2, write 0x4, handles 0x1, atoms 0x20, desktop 0x40 [V] | No / nesting needs Win 8+ [V] |
| Restricted token | Yes, by [deny-only and restricting SIDs](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens) [V] | No. A [firewall rule cannot match a restricted token's SID](https://openai.com/index/building-codex-windows-sandbox/) [V] | No | No; use a separate desktop [V] | No, if it restricts the caller's own token [V] |
| Low integrity | Writes only. The default label is [no-write-up](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control), so user documents **stay readable** [V] | No [U] | No | Partial [U] | No |
| AppContainer | Yes. Needs a grant to [both the user and the container](https://learn.microsoft.com/en-us/windows/win32/secauthz/implementing-an-appcontainer) [V] | Yes without a capability, [including loopback](https://projectzero.google/2021/08/understanding-network-access-windows-app.html) [V] | Allowed; the child [inherits the container](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-for-legacy-applications-) [V] | [Window isolation; keyboard and mouse always available](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation) [V]. Clipboard: no source found, TEST | None documented / Win 8+ [V] |
| LPAC | As above, but ALL APPLICATION PACKAGES grants stop counting. No registry without `registryRead`, no COM without `lpacCom` [V] | As above | As above | As above | [Win 10 1703+](https://chromium.googlesource.com/chromium/src/+/main/docs/design/sandbox.md) [V] |
| Win32 app isolation | AppContainer-based [V] | Needs a capability [V] | Not checked | Not checked | [Still marked preview](https://learn.microsoft.com/en-us/windows/win32/secauthz/app-isolation-overview); Win 11 24H2+; needs package identity [V] |
| MXC process container | Policy lists [V] | [Default deny through WFP](https://raw.githubusercontent.com/microsoft/mxc/main/docs/backends/process-container/networking.md) [V] | Not checked | [Off by default](https://raw.githubusercontent.com/microsoft/mxc/main/docs/backends/process-container/UIPolicy_Schema.md) [V] | [Recent Win 11 builds only](https://raw.githubusercontent.com/microsoft/mxc/main/docs/backends/process-container/os-version-support.md) [V] |
| Windows Sandbox | Host hidden except mapped folders [V] | [On by default](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/windows-sandbox-configure-using-wsb-file); can be disabled [V] | Contained in the VM | Clipboard shared by default [V] | Not on Home; one instance at a time [V] |

#### 1.3 Mitigation policies
Flags are from [UpdateProcThreadAttribute](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-updateprocthreadattribute) [V].

| Policy | Flag | Effect on this workload |
|---|---|---|
| Win32k disable | `WIN32K_SYSTEM_CALL_DISABLE_ALWAYS_ON` 1<<28 | PDFium has had a [font fallback for this since 2015](https://pdfium.googlesource.com/pdfium/+/d7ba833df5c9dc70cb94dba2d0aae1339b345ae4) [V]. TEST Python and ONNX Runtime |
| Dynamic code (ACG) | `PROHIBIT_DYNAMIC_CODE_ALWAYS_ON` 1<<36 | Breaks JITs. ctypes callbacks probably fail too [U]. TEST |
| Microsoft-signed only (CIG) | `BLOCK_NON_MICROSOFT_BINARIES_ALWAYS_ON` 1<<44 | Would reject Python, PDFium and ORT DLLs at start. Chromium [applies it after start-up](https://chromium.googlesource.com/chromium/src/+/main/sandbox/policy/win/sandbox_win.cc) [V] |
| Image load | `NO_REMOTE` 1<<52, `NO_LOW_LABEL` 1<<56, `PREFER_SYSTEM32` 1<<60 | Low risk. Should stop the worker loading a DLL it wrote itself (inference) |
| Extension points | `EXTENSION_POINT_DISABLE_ALWAYS_ON` 1<<32 | Blocks AppInit DLLs, LSPs, global hooks, legacy IMEs [V] |
| Child process | Separate attribute, `PROCESS_CREATION_CHILD_PROCESS_RESTRICTED` 0x1 | "Only effective in sandboxed applications (such as AppContainer)" [V]. Breaks `multiprocessing` inside the worker, as intended |

#### 1.4 Launch recipe for a non-packaged worker
1. `CreateAppContainerProfile(name, …, NULL, 0, &sid)`. Names are at most 64 characters matching `[-_. A-Za-z0-9]+` [[V]](https://learn.microsoft.com/en-us/windows/win32/api/userenv/nf-userenv-createappcontainerprofile). On `ERROR_ALREADY_EXISTS`, call `DeriveAppContainerSidFromAppContainerName`. Clean up with `DeleteAppContainerProfile`.
2. **Interpreter folder:**
   - Install under `C:\Program Files`. That folder already grants read and execute to ALL APPLICATION PACKAGES (S-1-15-2-1) and ALL RESTRICTED APPLICATION PACKAGES (S-1-15-2-2), and 31 of its 32 subfolders here carry both [L]. Neither AppContainer nor LPAC should then need an ACL change. TEST.
   - `%LOCALAPPDATA%\Programs`, where per-user installs usually go, has no such entries [L]. There, grant the container SID, or a private capability as [Chromium does](https://chromium.googlesource.com/chromium/src/+/main/sandbox/policy/win/sandbox_win.cc) [V].
   - `C:\Windows\Fonts` grants both groups read access [L]. PDFium needs system fonts for PDFs that do not embed theirs.
3. **Working folder:** grant nothing. The broker opens the PDF read-only and passes the handle. An inherited handle has ["the same value and access privileges"](https://learn.microsoft.com/en-us/windows/win32/procthread/inheritance) as the parent's [V].
4. `STARTUPINFOEXW` attributes [V]: `SECURITY_CAPABILITIES`; `ALL_APPLICATION_PACKAGES_POLICY` set to `PROCESS_CREATION_ALL_APPLICATION_PACKAGES_OPT_OUT` (this makes it LPAC); `HANDLE_LIST`; `MITIGATION_POLICY`; `CHILD_PROCESS_POLICY`; `JOB_LIST` (Win 10+).
5. `CreateProcessW` with `bInheritHandles=TRUE` (required with a handle list), `EXTENDED_STARTUPINFO_PRESENT` and an explicit environment block. Attribute values must stay alive until `DeleteProcThreadAttributeList` [V].
6. In the worker: import everything, load models, apply ACG and CIG with `SetProcessMitigationPolicy`, then read the first untrusted byte.

Python's `subprocess` [supports only `handle_list`](https://docs.python.org/3/library/subprocess.html) in `lpAttributeList` [V], so the launcher needs ctypes or a small native executable.

#### 1.5 Known pitfalls
- **Temp folders:** since Python 3.12.4, `tempfile.mkdtemp()` and `os.mkdir(mode=0o700)` create folders an AppContainer process cannot use. [CPython #134587](https://github.com/python/cpython/issues/134587) is open and [its fix](https://github.com/python/cpython/pull/148804) is unreviewed [V].
- **NUL device:** opening `NUL` is denied, so `subprocess.DEVNULL` and `os.devnull` fail ([PR notes](https://github.com/mindsdb/anton/pull/931), [test report](https://finshield.finogeeks.club/en/blog/appcontainer-child-processes.html)) [S]. Give the worker pipes for all three standard handles.
- **`os.path.realpath`** fails because the mount manager refuses AppContainers [S, same PR].
- **Pipes:** anonymous pipes work; named pipes [must use `\\.\pipe\LOCAL\`](https://learn.microsoft.com/en-us/windows/uwp/communication/interprocess-communication) [V]. The default asyncio loop failed in one test [S].
- **Named objects** live in a [per-container path](https://learn.microsoft.com/en-us/windows/win32/api/securityappcontainer/nf-securityappcontainer-getappcontainernamedobjectpath) [V]. Python's `shared_memory` [attaches by name](https://docs.python.org/3/library/multiprocessing.shared_memory.html) [V], so it should fail across the boundary (inference). Send pixels through a pipe or an inherited section handle.
- **Installer account:** Windows 11's optional [Administrator protection](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/administrator-protection/) elevates through a separate hidden account [V]. Create the container profile and DPAPI keys at first run as the normal user, not in the installer (inference).
- **Antivirus:** injected third-party DLLs [add risk to a sandbox](https://chromium.googlesource.com/chromium/src/+/main/docs/design/sandbox.md) [V].
- **FAT volumes:** Chromium warns that mounted FAT/FAT32 volumes have effectively no security [V]. USB evidence sticks are often FAT or exFAT [U]. TEST.

#### 1.6 Precedents
- **Chromium:** broker and target processes with no admin or driver; restricted token, job, alternate desktop, untrusted integrity, AppContainer or LPAC [V]. Its [WebNN model-compilation process uses LPAC with dynamic code disabled](https://chromium.googlesource.com/chromium/src/+/main/sandbox/policy/win/sandbox_win.cc) [V].
- **Adobe Reader:** [Protected Mode](https://www.adobe.com/devnet-docs/acrobatetk/tools/AppSec/sandboxprotections.html) parses PDFs and images behind a broker, with an AppContainer option. It does not generally block the network [V].
- **Dangerzone:** [AGPLv3](https://github.com/freedomofpress/dangerzone) [V]. It reads the document on stdin inside gVisor in a Linux container with no network and no host mounts, writes RGB pixels to stdout, and [rebuilds the PDF outside](https://dangerzone.rocks/about/) [V]. Since [0.10.0](https://dangerzone.rocks/news/2025-12-02-0.10.0/) it bundles Podman and uses WSL on Windows [V]. Copy the design, not the code, unless AGPL terms suit the product.
- **Python:** Microsoft showed [CPython under Win32 app isolation](https://blogs.windows.com/windowsdeveloper/2024/03/06/sandboxing-python-with-win32-app-isolation/) in 2024 [V].
- **MXC** (Microsoft Execution Containers): [MIT](https://raw.githubusercontent.com/microsoft/mxc/main/LICENSE.md), [1.0.0 on 7 October 2026](https://github.com/microsoft/mxc/releases); Rust, .NET and TypeScript SDKs only [V]. It sends ["Required" telemetry that no setting turns off](https://raw.githubusercontent.com/microsoft/mxc/main/docs/telemetry.md) [V]. The raw [`Experimental_CreateProcessInSandbox`](https://learn.microsoft.com/en-us/windows/win32/secauthz/createprocessinsandbox) API rejects handle inheritance [V].

#### 1.7 No network: enforce and prove
- **Without admin:** a zero-capability AppContainer. Leave out S-1-15-3-1, S-1-15-3-2 and S-1-15-3-3 [[V]](https://projectzero.google/2021/08/understanding-network-access-windows-app.html). An outbound connect fails at once with an access-permissions error; loopback hangs, then times out. The DNS service refuses callers with none of the three.
- **Past hole:** default firewall rules let three Windows executables (`dmcertinst.exe`, `omadmclient.exe`, `deviceenroller.exe`) connect from any AppContainer, so a worker able to start one [got network access](https://projectzero.google/2021/08/understanding-network-access-windows-app.html) [V]. [CVE-2021-41338](https://www.rapid7.com/db/vulnerabilities/msft-cve-2021-41338), patched 12 October 2021, matches this bug and is [credited to the same researcher](https://dbugs.ptsecurity.com/vulnerability/PT-2021-4424) [S]. No Microsoft statement linking the two was found. Forbid child processes anyway.
- **With admin:** `New-NetFirewallRule -Direction Outbound -Program <full path> -Action Block`, or `-Package <SID>` [[V]](https://learn.microsoft.com/en-us/powershell/module/netsecurity/new-netfirewallrule?view=windowsserver2025-ps). Path rules hit every use of that binary, so ship uniquely named executables. Adding WFP filters directly [needs Administrators or Network Configuration Operators](https://learn.microsoft.com/en-us/windows/win32/fwp/access-control) [V].
- **Proof:** try TCP, UDP, DNS, loopback, a UNC path and a child process from inside the worker, next to an unsandboxed control that succeeds. As admin, match [event 5157](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-5157) by process ID and filter ID [V].

### Inferences
- Low integrity alone, or a job alone, would leave every client document readable by a compromised parser.
- The main process handles keys and files and is not sandboxed, so without an installer firewall rule its "no network" rests on our code and libraries behaving.
- MXC and Win32 app isolation exclude Windows 10, and MXC's telemetry conflicts with an offline claim. Calling AppContainer directly avoids both.
- Windows Sandbox suits a one-off "inspect this suspicious file" feature, not 20,000 pages.
- Windows 10 support [ended on 14 October 2025, with paid updates for at most three years](https://learn.microsoft.com/en-us/windows/whats-new/extended-security-updates) [V]. A boundary is only as good as its patches, so check for a supported build at start-up.

### Gaps
- No source confirms CPython or ONNX Runtime running under win32k lockdown or ACG. TEST.

## Part 2. Key protection and encryption at rest

### Takeaway
Give each case its own random key. Wrap it once for this user (DPAPI combined with a passphrase or Windows Hello) and once for a firm-held recovery key. This protects a stolen disk and keeps out other standard users. Nothing here stops malware running as the user while a case is open.

### Cited findings

#### 2.1 Where the wrapping key comes from

| Option | Who can use it | Main limits |
|---|---|---|
| DPAPI CurrentUser | [Normally the same logon credential on the same computer](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata); roaming profiles work elsewhere [V] | "Does not protect against malicious applications able to execute code as the logged in user" ([Chrome team](https://security.googleblog.com/2024/07/improving-security-of-chrome-cookies-on.html?m=1)) [V] |
| DPAPI LocalMachine | Any user on the computer [V, same Learn page] | Never use for the case register |
| DPAPI on an AD domain | [Anyone holding the domain backup keys, for any domain user, even after a password change](https://learn.microsoft.com/en-us/windows/win32/seccng/cng-dpapi-backup-keys-on-ad-domain-controllers). No supported rotation [V] | The firm's IT provider may be able to read the register |
| TPM key (Platform Crypto Provider) | Private key [cannot be exported](https://learn.microsoft.com/en-us/windows/win32/seccertenroll/cng-key-storage-providers) [V] | Same-user code can probably still ask it to decrypt [U]. Lost with the device |
| VBS-protected key | `NCRYPT_REQUIRE_VBS_FLAG`; aimed at [admin-level key theft](https://techcommunity.microsoft.com/blog/windows-itpro-blog/advancing-key-protection-in-windows-using-vbs/4050988) [V] | Learn [still marks the flags prerelease](https://learn.microsoft.com/en-us/windows/win32/api/ncrypt/nf-ncrypt-ncryptcreatepersistedkey) [V] |
| Windows Hello `KeyCredentialManager` | Needs a PIN or biometric. ["An application can never use the keys from another application"](https://learn.microsoft.com/en-us/windows/apps/develop/security/windows-hello) [V] | Signs only. A PIN reset removes the keys. Software fallback without a TPM [V] |
| Passphrase with Argon2id | Whoever knows it | Offline guessing; forgotten passphrase |

- **Hello as a key source:** `RequestSignAsync` uses [RSA PKCS#1 v1.5 with SHA-256](https://learn.microsoft.com/en-us/windows/apps/develop/security/windows-hello) [V], which is deterministic [U]. Signing a fixed challenge and hashing the result yields a stable wrapping key, as [KeePassXC does](https://gitverse.ru/soldim/keepassxc/content/develop/src/quickunlock/WindowsHello.cpp) [S]. `UserConsentVerifier` is only a prompt and protects no key.
- **Argon2id parameters:** [RFC 9106](https://www.rfc-editor.org/rfc/rfc9106.html) recommends 1 pass, 4 lanes, 2 GiB, or 3 passes, 4 lanes, 64 MiB where memory is limited. Both use a 128-bit salt and 256-bit output [V].
- **AES-GCM:** use a 96-bit nonce and ["NEVER REUSE A NONCE"](https://cryptography.io/en/latest/hazmat/primitives/aead/) [V].
- DPAPI's prompt flow is [removed in April 2027](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata) [V]. Pass `NULL` for `pPromptStruct`.

#### 2.2 Encrypted storage

| Option | Facts |
|---|---|
| SQLCipher Community | [BSD-3-Clause style licence](https://github.com/sqlcipher/sqlcipher) [V]. [AES-256-CBC with HMAC-SHA512 per page; accepts a raw key; temporary files are **not** encrypted unless temp storage is in memory](https://www.zetetic.net/sqlcipher/design/) [V] |
| SQLite3MultipleCiphers | [MIT; 2.8.0 on 10 December 2026](https://github.com/utelle/SQLite3MultipleCiphers) [V]. [Defaults to ChaCha20-Poly1305 and also supports the SQLCipher scheme](https://utelle.github.io/SQLite3MultipleCiphers/docs/ciphers/cipher_overview/) [V]. Its sources [disagree on temp-file encryption](https://github.com/utelle/SQLite3MultipleCiphers/discussions/150) [S] |
| AES-GCM on fields and blobs | Needs only `cryptography`. Leaves table structure, row counts and lengths visible, and blocks SQL search (inference) |

| Library | Version seen | Licence |
|---|---|---|
| [`cryptography`](https://pypi.org/pypi/cryptography/json) | 51.0.1 | Apache-2.0 OR BSD-3-Clause [V] |
| [PyNaCl](https://pypi.org/pypi/PyNaCl/json) | 1.6.2 | Apache-2.0 [V]; bundled libsodium has its own licence [U] |
| [argon2-cffi](https://pypi.org/pypi/argon2-cffi/json) | 25.1.0 | MIT [V] |
| [pywin32](https://pypi.org/pypi/pywin32/json) | 312 | PSF [V] |
| [sqlcipher3](https://pypi.org/pypi/sqlcipher3/json) | 0.7.0; self-contained win_amd64 wheels seen for 0.6.2 and 0.6.3 | [zlib](https://raw.githubusercontent.com/coleifer/sqlcipher3/master/LICENSE) [V] |
| [apsw-sqlite3mc](https://pypi.org/pypi/apsw-sqlite3mc/json) | 3.54.1.1, Python 3.11+ | [Any OSI-approved licence](https://raw.githubusercontent.com/utelle/apsw-sqlite3mc/master/LICENSE) [V]. [Temp storage in memory and secure delete on](https://github.com/utelle/apsw-sqlite3mc) [V] |

#### 2.3 Recovery
- **Admin resets a local account's password:** old master keys [become undecryptable](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptupdateprotectedstate) [V]. Restoring the old password [restores access; reinstalling Windows loses the data](https://mskb.pkisolutions.com/kb/309408) [S].
- **Domain account:** a domain controller [can recover the master key](https://learn.microsoft.com/en-us/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/dpapi-masterkey-backup-failures). Local accounts only ever have a local backup [V].
- **Entra-joined account:** no Microsoft documentation on DPAPI recovery was found. Assume none.

#### 2.4 Secrets in memory
- `cryptography` [does not clear memory by default](https://cryptography.io/en/latest/limitations/), because Python `bytes` cannot be wiped [V].
- `VirtualLock` [keeps pages out of the pagefile while locked](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtuallock) [V], but hibernation [writes all memory to disk](https://learn.microsoft.com/en-us/windows/win32/power/system-power-states) [V].
- `CryptProtectMemory` [helps only while the secret is not in use](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectmemory) [V].

### Inferences: recommended envelope design
1. Per case, generate a random 256-bit data key. Use it as the raw key for that case's own database file in SQLCipher format, which both Python libraries should open (TEST). Encrypt page images and other blobs with AES-256-GCM, binding case ID, record type and version as associated data.
2. **Daily wrap:** derive the wrapping key from a DPAPI-protected random secret *and* a passphrase or Hello signature, so neither alone is enough.
3. **Recovery wrap:** encrypt the data key to a firm recovery public key whose private half stays offline. Make this mandatory at setup, because a lost Windows profile destroys the DPAPI and Hello wraps.
4. **Shredding:** destroy every wrapped copy. NIST SP 800-88r2 accepts cryptographic erase only when the data was [encrypted before storage and all key copies are sanitised](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-88r2.pdf) [S: search extracts, the PDF text was unreadable]. Source PDFs and exports held in plaintext are therefore **not** covered.
5. Recovery and shredding pull against each other: each backup of the wrapped-key file is another copy to destroy.
6. Close cases on lock, sleep and idle, and hold keys in a small native helper rather than Python objects where practical.

### Gaps
- Windows wheels for sqlcipher3 0.7.0 were not confirmed.

## Part 3. Operating-system leak channels

### Takeaway
The channels most likely to be missed are antivirus sample upload, synced folders, library telemetry, third-party code loaded by the file dialog, and client names on command lines. The app can fix some of these itself. Others need firm policy, so the product should detect and report them.

### Cited findings

| Channel | What happens | Mitigation | Limit |
|---|---|---|---|
| OneDrive and other sync clients | Policy can [move Desktop, Documents and Pictures silently](https://learn.microsoft.com/en-us/sharepoint/redirect-known-folders) [V]. Opening an online-only file [downloads it with no app changes](https://learn.microsoft.com/en-us/windows/win32/cfapi/build-a-cloud-file-sync-engine) [V], so an "offline" app can still cause traffic | [`CfGetSyncRootInfoByPath`](https://learn.microsoft.com/en-us/windows/win32/api/cfapi/nf-cfapi-cfgetsyncrootinfobypath) (Win 10 1709+) fails outside a sync root [V]. Check [`FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS`](https://learn.microsoft.com/en-us/windows/win32/fileio/file-attribute-constants) 0x400000 before opening [V]. Refuse such paths for working data | Misses clients that do not use the cloud files API (inference). Work accounts keep deleted files [93 days](https://learn.microsoft.com/en-us/sharepoint/onedrive-overview) by default [V] |
| Defender sample upload | Default is ["Send safe samples automatically"](https://learn.microsoft.com/en-us/defender-endpoint/cloud-protection-microsoft-antivirus-sample-submission); files likely to hold personal data trigger a user prompt. "Send all samples" uploads without asking. Defender for Endpoint has separate collection, on by default [V] | Read [`SubmitSamplesConsent`](https://learn.microsoft.com/en-us/powershell/module/defender/set-mppreference?view=windowsserver2025-ps) (0 prompt, 1 safe, 2 never, 3 all) [S] and warn unless it is 2. A standard user can read it [L] | No per-app opt-out found. A malicious disclosure PDF is exactly what gets flagged |
| Library telemetry | Official ONNX Runtime builds have it [on by default](https://raw.githubusercontent.com/microsoft/onnxruntime/main/docs/Privacy.md) and send events to Microsoft; [1.31.0](https://github.com/microsoft/onnxruntime/releases/tag/v1.31.0) made the network backend the native default [V] | Set `ORT_DISABLE_TELEMETRY=1` before it initialises, or build with `--no_telemetry` [V] | The API switch may be too late for one event [V] |
| Shell extensions | The common file dialog [loads third-party extensions into our process](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/legacy/dd758089(v=vs.85)) [V] | Show dialogs from a helper process that holds no keys and returns only a path (inference) | The helper still runs that code as the user |
| Command lines | If enabled, event 4688 [logs every command line in plain text](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/component-updates/command-line-process-auditing); off by default [V]. Endpoint security tools often record them too [U] | Send paths and names through a pipe, never as arguments | None if followed |
| Recall | [Removed by default on managed PCs; available but opt-in on unmanaged Copilot+ PCs](https://learn.microsoft.com/en-us/windows/client-management/manage-recall) [V] | [`SetWindowDisplayAffinity`](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowdisplayaffinity) with `WDA_EXCLUDEFROMCAPTURE` 0x11 (Win 10 2004+) on every top-level window. Microsoft says content then stays out of Recall and other screenshot apps [V] | No guarantee, for example against a photo of the screen [V]. The app-filter policy is Enterprise and Education only [V] |
| Click to Do, Copilot Vision | Click to Do is [on by default on Copilot+ PCs](https://learn.microsoft.com/en-us/windows/client-management/manage-click-to-do). Analysis is local, but web search sends the selection to Bing [V]. Copilot Vision [must be started by the user](https://support.microsoft.com/en-US/microsoft-copilot/using-copilot-vision-with-microsoft-copilot) [V] | `DisableClickToDo` policy [V]; the same window flag (TEST) | The policy does not cover Click to Do inside Recall [V] |
| Clipboard history and cloud | Copied text can be [kept and synced to other devices](https://learn.microsoft.com/en-us/windows/win32/dataxchg/clipboard-formats) [V] | Add format `ExcludeClipboardContentFromMonitorProcessing`, or `CanIncludeInClipboardHistory` and `CanUploadToCloudClipboard` as DWORD 0 [V] | Third-party clipboard tools may ignore these [U] |
| Error reports, crash dumps | Dumps can hold document text and keys | [`WerAddExcludedApplication(exe, FALSE)`](https://learn.microsoft.com/en-us/windows/win32/api/werapi/nf-werapi-weraddexcludedapplication) per user, without admin; [`WerSetFlags`](https://learn.microsoft.com/en-us/windows/win32/api/werapi/nf-werapi-wersetflags) with `NOHEAP`; [`WerRegisterExcludedMemoryBlock`](https://learn.microsoft.com/en-us/windows/win32/api/werapi/nf-werapi-werregisterexcludedmemoryblock) [V] | Admin-set LocalDumps [work even with error reporting off](https://learn.microsoft.com/en-us/windows/win32/wer/collecting-user-mode-dumps), and Task Manager can write a live dump [V] |
| Search index | Copilot+ PCs [index PDF and image content by default](https://support.microsoft.com/en-us/windows/privacy/windows-search-and-privacy), stored locally [V] | `FILE_ATTRIBUTE_NOT_CONTENT_INDEXED` 0x2000 [V]; encrypted containers | Not confirmed that semantic indexing honours it. No admin off-switch found |
| Thumbnails | One [cache shared across applications](https://learn.microsoft.com/en-us/windows/win32/api/thumbcache/nn-thumbcache-ithumbnailcache) [V] | Keep working files encrypted; [`DisableThumbnails`](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-thumbnails) policy [V] | The policy affects all of File Explorer |
| Recent files, jump lists | The shell [records files opened through dialogs or Explorer](https://learn.microsoft.com/en-us/windows/win32/api/shlobj_core/nf-shlobj_core-shaddtorecentdocs) [V] | [`FOS_DONTADDTORECENT`](https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/ne-shobjidl_core-_fileopendialogoptions) 0x2000000 [V] | Dialog history in the registry remains [U] |
| Pagefile, hibernation | Hibernation [writes all memory](https://learn.microsoft.com/en-us/windows/win32/power/system-power-states); fast startup logs the user off first [V] | Require BitLocker: ["No unencrypted data is ever stored"](https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/faq) on a protected drive [V]. Admins can also [encrypt the pagefile](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-behavior) [V] | No protection while Windows is running |
| Printing | Queues can [keep jobs after printing](https://learn.microsoft.com/en-us/windows/win32/printdocs/printer-info-2) [V]. Universal Print [stores data in Microsoft's cloud](https://learn.microsoft.com/en-us/universal-print/data-handling) [V] | Offer no print function, or warn | Users can print the export elsewhere |
| Temp files | `FILE_ATTRIBUTE_TEMPORARY` avoids disk writes only [if enough cache is free](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) [V]. PyInstaller one-file mode [leaves `_MEI` folders after a crash](https://pyinstaller.org/en/stable/operating-mode.html) [V] | Never write plaintext; if unavoidable, add `FILE_FLAG_DELETE_ON_CLOSE`. Ship one-folder builds | Deleted is not erased |
| SSD deletion | ["None of the existing hard drive-oriented techniques for individual file sanitization are effective on SSDs"](https://www.usenix.org/legacy/events/fast11/tech/techAbstracts.html) [V] | Encrypt first, destroy keys | Offer no "secure delete" of single files |
| Shadow copies, backup | `FilesNotToSnapshot` is [best-effort](https://learn.microsoft.com/en-us/windows/win32/vss/excluding-files-from-shadow-copies). `FilesNotToBackup` does not affect shadow copies [V] | Set both in the installer (HKLM) | Volume-level backups [copy everything](https://learn.microsoft.com/en-us/windows/win32/backup/registry-keys-for-backup-and-restore) [V] |
| Python itself | Tracebacks [omit locals by default but print the exception message](https://docs.python.org/3/library/traceback.html) [V], which may quote a name. `faulthandler` [prints only file, function and line](https://docs.python.org/3/library/faulthandler.html) [V]. `.pyc` files store build paths [V] | Redacting exception hook; never put document text in exceptions; [`compileall -s`](https://docs.python.org/3/library/compileall.html) [V]; on 3.14+ set [`PYTHON_DISABLE_REMOTE_DEBUG`](https://peps.python.org/pep-0768/) [V] | Third-party loggers |

### Worth checking on any PC
- Whether Desktop and Documents sit inside a synced folder. OneDrive often moves them there.
- Defender's sample setting. Value 1 sends some samples automatically, so a corpus of hostile test PDFs could be uploaded.

### Inferences
- Do not detect sync folders by looking for a reparse point. Windows [hides these from programs outside the Windows folder](https://learn.microsoft.com/en-us/windows/win32/cfapi/build-a-cloud-file-sync-engine) [V], so a check that works in PowerShell would fail in the product.
- An honest claim is "our processing makes no network connections", not "nothing leaves this PC".

### Conflicts and gaps
- Microsoft's admin page still calls Recall a preview, while its [developer page](https://learn.microsoft.com/en-us/windows/apps/develop/windows-integration/recall/) lists general availability from 25 April 2025 [V]. The developer page suggests `WDA_MONITOR`, the admin page `WDA_EXCLUDEFROMCAPTURE`.
- Not researched: other antivirus vendors' upload settings, and third-party sync clients.

## Hands-on tests, in priority order

Most of these have since been run. Results are in [FEASIBILITY.md](../FEASIBILITY.md).

1. Start Python as LPAC from a folder under `C:\Program Files` with no ACL changes. If it fails, add `registryRead`, then try plain AppContainer.
2. In the worker, confirm `GetTokenInformation(TokenIsAppContainer)` is 1 and integrity is 0x1000.
3. Read the PDF through the inherited handle, and confirm that opening the same path by name fails.
4. Confirm the worker cannot read Documents, another case, a mapped drive or an exFAT stick, or use the clipboard.
5. Confirm it cannot start `cmd.exe`, or a process through WMI.
6. Run the network matrix in 1.7 with an unsandboxed control.
7. With win32k disabled, render a PDF that has no embedded fonts, then run ONNX Runtime.
8. Apply ACG after imports, then repeat test 7.
9. Kill the broker, then crash the worker. Look for surviving processes, `AC\Temp` leftovers, crash dumps and error reports.
10. With the capture flag set, try Snipping Tool, and Click to Do on a Copilot+ PC. Include menus, tooltips and file dialogs.
11. Call `CfGetSyncRootInfoByPath` from `python.exe` on a synced and an unsynced path.
