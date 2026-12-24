# 0009. One encrypted store and one key per case

Status: proposed, 24 December 2026

## Context

The link between real names and pseudonyms is the most sensitive data in the product. Cases must not leak into each other, and some criminal documents must be destroyed when a case ends.

## Decision

- Give each case its own folder, encrypted database and random 256-bit key.
- Encrypt every file in that folder, including checkpoints, the search index and quarantined exports.
- Use SQLite3 Multiple Ciphers for the database, through `apsw-sqlite3mc`, and AES-256-GCM for page pictures. Keep quarantined exports in an encrypted database too, so that no file format of our own is needed.
- Store the case key only in encrypted form. Encrypting a key with another key is called wrapping it, and it is done twice:
  - **Daily use:** needs a passphrase *and* a secret that Windows keeps for this account (through its DPAPI service), so neither is enough alone. That secret sits outside the case folder.
  - **Recovery:** sealed so that only a recovery key kept offline by the firm can open it. This uses HPKE (RFC 9180), a published standard for encrypting something to a key that somebody else holds.
- **Save the recovery copy where the firm chooses, never in the case folder.** Setting it up is required, because a lost Windows profile would otherwise destroy the case.
- **Delete a case** by destroying its files, its wrapped keys and the Windows secret.
- **Move a case to another PC** only by a hand-over step. The new PC makes a one-time key, and the case key is sealed to it with HPKE.
- Take all cryptography from the `cryptography` library, Windows and SQLite3 Multiple Ciphers. Design no algorithms.
- Store under `%LOCALAPPDATA%`, and refuse synced folders.
- Reference originals by path and hash. Do not copy them.

## Why

- Both database options tested kept names off the disk and detected tampering. `apsw-sqlite3mc` has a current SQLite and Python 3.14 builds. The SQLCipher package tested carried a 14-month-old OpenSSL.
- Destroying a case key makes the working copies unreadable, which matters because single files cannot be reliably erased from an SSD.
- Keeping the Windows secret outside the case folder means that an old copy of the folder cannot be opened after deletion, even by someone who knows the passphrase.

## Limits

- Malicious software running as the user while a case is open can read it. So can an administrator who controls the PC.
- **The recovery copy still opens a deleted case,** if someone has the recovery key and an old copy of the folder. The program lists the recovery copy as something else to destroy.
- Whole-PC backups may hold the case folder and the Windows secret together. The firm must decide how long to keep them.
- Originals and released files are outside this protection.

## Consequences

- A forgotten passphrase and a lost recovery key mean the case is gone. The setup screen must say so.
- Copying the case folder to a new PC does not work by itself. The program must explain the hand-over step.
- `apsw-sqlite3mc` has few maintainers. The same library can also read the SQLCipher format, which leaves a way out.

## Revisit if

An independent security review prefers SQLCipher, or firms need shared cases on a server.
