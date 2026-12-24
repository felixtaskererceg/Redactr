# 0013. Cloud processing is a reserved interface, not code

Status: proposed, 24 December 2026

## Context

The brief asks for confidential cloud processing to be documented for the future and not built. A dormant network path would weaken the promise that documents stay on the device.

## Decision

- Ship no network client, attestation check, key broker or cloud setting.
- Reserve three things in the data model, all useful offline today:
  - `execution_location` on every result, where only `local_device` is accepted
  - a per-case rule on data leaving the device, fixed at `deny_all`
  - an empty `evidence_ref` field
- Any future processor must fit the OCR interface, which passes a picture and a task, and never a path, client name or case name.

## Why

Confidential computing is improving but is not a reason to stop being careful. Several attacks in 2025 and 2026 broke the hardware protections. In November 2026 an attested service was breached through a flaw in the software running inside it.

## If this is ever built

- A server the firm controls removes more trust, with less effort, and should come first.
- Customers would need attestation checked by our own program, published and reproducible server software, a public log, keys in their own account, an outside audit and legal advice.
- An encrypted connection to an ordinary cloud service is not confidential computing, because the provider can read documents while processing them. No text or marketing may suggest otherwise.

## Revisit if

A customer asks for it, the offline product has passed independent review, and the owner approves.
