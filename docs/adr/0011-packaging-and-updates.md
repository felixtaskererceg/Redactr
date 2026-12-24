# 0011. Signed installer, no updater inside the program

Status: proposed, 24 December 2026

## Context

Customers are firms with managed PCs and strict rules about network traffic. A built-in updater would be a network client inside an offline product, and a target for attackers.

## Decision

- Build with PyInstaller as a folder of separate files, never a single self-unpacking file.
- Ship a per-machine MSI installed under Program Files, with the models inside it.
- Sign every program file and the installer.
- Sign a list of all file and model hashes with an offline key. The program checks it at start-up, and refuses changed files and older versions. If Qt is used under its free licence, Qt's own files must be left out of that refusal, because customers have a right to replace them.
- Publish updates as new signed installers. The program contains no update check.
- Leave Python's and Qt's networking modules out of the build, so our own code has nothing to connect with.
- Let the installer add a firewall rule that blocks the product's own programs from the network, as a second layer.
- Switch on UTF-8 mode at build time.

## Why

- A frozen worker ran correctly inside the sandbox on Python 3.14.
- Without UTF-8 mode, the frozen worker crashed on the first macron.
- The trial window still ran with every networking module removed, and shrank from 98 to 59 MB along with other unused files. A few libraries keep unused links to Windows networking, so the firewall rule and the tests stay.
- Program Files is writable only by administrators and already readable by sandboxed programs.
- Separate files keep the LGPL libraries replaceable.

## Rejected

- **Nuitka.** AGPL since version 4.0. Its exception adds conditions we do not need.
- **MSIX.** Tamper protection conflicts with replaceable LGPL files.
- **One-file builds.** They unpack to a temporary folder and leave copies behind after a crash.

## Consequences

- Signing needs a registered company. Microsoft's service lists New Zealand organisations, but its own pages disagree about the conditions. Apply early.
- WiX, the usual MSI tool, asks small companies earning US$10,000 or more for US$120 a year.
- Until signed builds exist, Windows and antivirus warnings are likely.

## Revisit if

A customer needs a different installer, or signing is refused.
