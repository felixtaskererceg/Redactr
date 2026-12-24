# 0001. Python engine, PySide6 window, separate programs

Status: proposed, 24 December 2026

## Context

The brief asks for a comparison of Python, .NET and a mix of both. OCR, PDF and language libraries matter most, followed by safe handling of hostile files and a professional review screen.

| | Python with PySide6 | C#/.NET throughout | WPF window over a Python engine |
|---|---|---|---|
| OCR, PDF and language libraries | Strong | Weak for finding names | Strong |
| Screen-reader support | Fair, with known bugs | Best | Best |
| Licence cost | LGPL duties, or €546 a year | None | None |
| Languages to maintain | One | One | Two |
| Effort to first product | Least | Most | Middle |

## Decision

- Write the engine in Python 3.14 and the window in PySide6.
- Run them as separate programs from the first day. The window talks to the engine through typed messages and never opens a document.
- The command line uses the same engine interface as the window.
- Before any window work, build the page viewer in both PySide6 and WPF and test each with NVDA, Narrator and keyboard only. If PySide6 fails, use WPF.

## Why

The document-reading code is C and C++ in every option, so the sandbox matters more than the language around it. Python has the strongest libraries and keeps one person in one language. The separate programs keep WPF available as a later swap.

## Decision needed from the owner

Qt must be used under one licence for the whole project, and the choice comes before window code is written:

- **LGPL:** free, but customers must be able to replace the Qt files, and the installer must carry notices and offer Qt's source.
- **Qt small business:** €546 a year for companies up to €1 million in revenue or funding. It removes those duties and brings long-term security fixes.

The engine and command line do not use Qt, so this can wait until the window slice.

## Consequences

- Messages between programs need schemas and versions.
- Depend on `PySide6-Essentials`, never the larger `PySide6`, and ship only an approved list of Qt files. Even Essentials contains 24 program files from modules that Qt offers only under the GPL or a paid licence. The trial window needed none of them.

## Revisit if

The gate test fails, a lawyer rejects the LGPL terms and the company does not qualify for the cheaper licence, or a C# developer joins.
