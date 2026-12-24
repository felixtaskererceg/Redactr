# 0003. Open documents only inside a Windows sandbox

Status: proposed, 24 December 2026

## Context

PDF readers have a steady flow of serious security bugs. The US vulnerability database holds 34 records from 2026 that name PDFium. The maintainers of pypdfium2 say not to expose it to untrusted files outside a sandbox. Separate processes alone do not help: in our test an ordinary child process could still reach the internet and read another case's file.

## Decision

Open documents, run OCR, run the name model and check exports only in helper programs, called workers. Each worker is held in by three layers:

1. **LPAC,** the stricter form of AppContainer, which is Windows' container for untrusted programs. No network permission, no child programs, limited memory and time, and only the pipes and file handle it needs.
2. **A hidden desktop of its own,** so it cannot see the user's screen, windows or clipboard.
3. **A restricted identity.** Windows then refuses the worker anything that only the signed-in user may open, including that user's settings.

Also:

- Use a new throwaway identity for each worker and delete it afterwards.
- Start one PDF worker per document. OCR workers and the name finder restart when the case changes.
- Pass the original in as a read-only handle, never a path.
- If any layer cannot be set up, refuse to process. Never fall back to an open process.

## Why

- AppContainer is the only per-process option here that Microsoft commits to fix as a security boundary. Microsoft's list does not name LPAC separately. It is a tighter AppContainer, so the same commitment should apply, but that is our reading.
- **LPAC alone leaked.** Python cannot start in it without permission to read the registry, where Windows keeps settings. That permission also let the worker read the user's list of recently opened files. The worker could copy the screen too. Layers 2 and 3 closed both gaps, and PDF drawing and OCR still ran.
- It all worked without administrator rights, on Python 3.14. LPAC alone was also tried with a standalone build.
- Reading through a handle worked on a 1.1 GB file, using 108 MB of memory.

## Rejected

- **Job objects or low integrity alone.** Useful extras, but neither stops a worker reading other files.
- **LPAC without the registry permission.** Python did not start.
- **Windows Sandbox.** Strong, but only one can run at a time, and it is missing from Windows Home.
- **Microsoft's newer isolation packages.** They need recent Windows 11 builds, and one sends telemetry that cannot be turned off.

## Consequences

- The launcher is Windows-only and sits behind an interface. macOS or Linux would need its own.
- Install under Program Files, which ordinary users and LPAC programs can already read. Development folders need two read permissions set once.
- **A worker can still read** settings that apply to the whole PC, including the names of its user accounts.
- **A hijacked PDF reader still controls the picture it returns, and that picture is exported.** It could leave text out, or hide text from the same document in it. One worker per document keeps this to that document.
- Files over 4 GB are refused, because PDFium cannot read them through a handle.

## Revisit if

Windows changes AppContainer behaviour, office security software blocks the sandbox, or an external review recommends a stronger boundary.
