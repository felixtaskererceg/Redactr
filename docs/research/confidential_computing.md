# Confidential computing and verifiable privacy as a future option

> **Research note, 24 December 2026: background and sources.** Where it differs from the main documents in `docs/`, follow those. They include later tests. See the [index](README.md) for what the tags mean and what has been overtaken.

Researched 24 December 2026. Nothing here is proposed for the first, offline release.

**Evidence tags.** [V]: I opened the primary source and it says this; for a vendor's own system, that confirms its documentation, not its behaviour. [S]: secondary source, vendor assurance, or search excerpt only. *Inference*: my reasoning. No claim rests on memory alone [U]. Many pages were read through an extracting tool, so check quotations before reuse. For readable Apple guide pages, remove `/data` and `.json` from the links.

**Terms.** A trusted execution environment (TEE) is hardware-isolated memory that the machine's operator is not supposed to be able to read. A confidential VM is a virtual machine run that way, usually on AMD SEV-SNP or Intel TDX. Attestation is a signed report of which software was loaded. The trusted computing base (TCB) is everything that must be sound for the protection to hold.

## Bottom line

- Attested cloud processing is real and much stronger than a contract. It still cannot support a claim that nobody could see the data. In November 2026 an attested-inference provider was breached through software running inside its TEE (section 4).
- In my judgement, matching Apple or Meta is unrealistic for a small vendor soon. Staying local, or using a server the firm controls, removes more trust for less effort.
- CPU-only confidential processing inside New Zealand looks possible. I found no confidential GPU offering there.
- Seven small interface and data-field choices keep the option open (section 10). Six are useful offline anyway.

## 1. Apple Private Cloud Compute (PCC)

**Takeaway.** PCC is the reference design. Devices refuse unpublished software, and outsiders can check much of the system, but not all of it.

| Requirement | How it is achieved ([Apple, 2024](https://security.apple.com/blog/private-cloud-compute/)) [V] |
|---|---|
| Stateless computation | Storage keys are regenerated at every reboot and never saved; request data is deleted after processing |
| Enforceable guarantees | Secure boot and code signing; load balancers and gateways hold no decryption keys |
| No privileged runtime access | No remote shell or debugger; only pre-specified, audited logs leave a node |
| Non-targetability | Anonymous single-use credentials, a third-party relay that hides the IP address, encryption to only some nodes |
| Verifiable transparency | Production builds are published and their measurements logged; devices send data only to logged builds |

**2026 changes.** In June Apple [extended PCC to Google Cloud](https://security.apple.com/blog/expanding-pcc), using Intel TDX, NVIDIA GPUs and Google's Titan chip [V]. The guide [now also requires](https://security.apple.com/data/documentation/private-cloud-compute/corerequirements.json) side-channel resistance, a record of outbound calls, and a ledger of admitted hardware [V].

**Outsiders can** [recompute published binaries' measurements and compare them with the log](https://security.apple.com/data/documentation/private-cloud-compute/verifiabletransparency.json) [V], and [apply for test instances](https://security.apple.com/data/documentation/private-cloud-compute/googlecloudresearch.json) [V].

**They cannot check everything:**
- Builds are not reproducible, "so [it is not possible to prove](https://security.apple.com/data/documentation/private-cloud-compute/attacks.json) that the published PCC binaries are compiled from the published source code" [V].
- On Google Cloud nodes, [network-card and PCIe-switch firmware](https://security.apple.com/data/documentation/private-cloud-compute/googlecloudrootsoftrust.json) is checked by Google but absent from the evidence [V], and GPU memory is [isolated but not encrypted](https://security.apple.com/data/documentation/private-cloud-compute/googlecloudnodearchitecture.json) [V].
- The first production Google Cloud release [did not enforce](https://security.apple.com/data/documentation/private-cloud-compute/releasenotes.json) log checks on node identity certificates. The 27.2 operating systems add the check on devices; a related node-to-node check was still listed as open [V].

## 2. Comparable systems: what is attested, and to whom

**Takeaway.** Ask who checks the evidence. In several offerings it is the operator's own service.

| System | What is attested, and who checks | Limits |
|---|---|---|
| Google Private AI Compute | In November 2025 [NCC Group found](https://www.fox-it.com/media/cbuhuhuu/ncc_group_google_e025353p_report_2025-11-08_v14.pdf) that "only Google, and external auditors granted access by Google, can verify" whether it was compromised [V]. In September 2026 Google [announced](https://deepmind.google/blog/advancing-private-ai-compute-with-secure-server-side-memory/) a "tamper-proof public record" of its server software and said devices "will be able to verify" it [V] | NCC Group: risk is limited "unless Google, as a whole organization, decides to do so" [V]. I could not confirm that device checks are live |
| Meta Private Processing (WhatsApp) | The phone checks the AMD report, firmware floor, nonce and [Cloudflare-signed log proofs](https://ai.meta.com/static-resource/private-processing-technical-whitepaper) [V] | The log is "not a Merkle-tree-based transparency ledger but a simple log"; some executables are withheld and only audited [V]. [Trail of Bits](https://blog.trailofbits.com/2026/04/07/what-we-learned-about-tee-security-from-auditing-whatsapps-private-inference/) found 28 issues before launch, 8 high severity; 16 were fully fixed and 4 partly [V] |
| OpenAI Private Inference | [Alpha](https://openai.com/business/private-intelligence/); the page promises "strict verifiable controls" but describes no attestation or verifier [V] | Cannot be assessed yet |
| Anthropic | [2025 research design](https://www.anthropic.com/research/confidential-inference-trusted-vms), not a product [V] | October 2026 Opaque Systems deal reported as [an acquisition](https://securityweek.com/anthropic-acquires-confidential-ai-startup-opaque-systems) and as [a licence](https://constellationr.com/insights/news/anthropic-licenses-releases-opaque-acquihire) [S] |
| Cohere Model Vault Encrypted | A [customer-side proxy](https://docs.cohere.com/docs/model-vault/encrypted/confidential-computing) checks AMD deployments; Intel's service checks Intel ones [V] | Regions not stated there |
| Azure confidential VMs | The hardware report covers [Microsoft's own firmware layer](https://learn.microsoft.com/en-us/azure/confidential-computing/guest-attestation-confidential-virtual-machines-design); a virtual TPM certified by Azure covers the guest. Microsoft's service usually verifies [V] | Microsoft stays in the TCB (*inference*) |
| AWS Nitro Enclaves | Image hashes, [signed by AWS's own certificate authority](https://docs.aws.amazon.com/enclaves/latest/user/verify-root.html) [V] | AWS is both operator and root of trust (*inference*) |
| Google Cloud confidential VMs | Older AMD SEV has [only a Google-managed virtual TPM](https://docs.cloud.google.com/confidential-computing/confidential-vm/docs/attestation); SEV-SNP and TDX have hardware-signed reports [V] | Strength depends on the type chosen |
| NVIDIA GPUs | GPU state only: it "[does not validate the CPU TEE or the tenant's workload](https://docs.nvidia.com/confidential-computing/virtual-machines/threat-model.md)" [V] | Needs separate CPU evidence |

A 2025 [academic survey](https://arxiv.org/abs/2503.08256) found that the major providers' confidential VMs all leave the provider controlling critical parts of the trusted stack [V].

## 3. What a desktop client would have to verify

**Takeaway.** Checking a signature is the easy part. Reviews of real systems found gaps in patch-level checks, unmeasured inputs, and tying evidence to the connection.

1. The report chains to a pinned CPU-vendor root, with [revocation lists](https://ai.meta.com/static-resource/private-processing-technical-whitepaper) [V].
2. The firmware patch level meets a minimum, read from the vendor's certificate. Before an audit, Meta [trusted the self-reported value](https://blog.trailofbits.com/2026/04/07/what-we-learned-about-tee-security-from-auditing-whatsapps-private-inference/) [V].
3. [Debug mode and migration are off](https://security.apple.com/data/documentation/private-cloud-compute/googlecloudnodeattestation.json) [V].
4. Measurements match a published release and cover every input. Auditors found that unmeasured environment variables at Meta could have let an insider run code while attestation still passed (same post) [V].
5. The evidence is fresh, usually through [a client nonce](https://www.rfc-editor.org/rfc/rfc9334.html) [V].
6. The evidence is bound to this connection. [CVE-2026-33697](https://cveawg.mitre.org/api/cve/CVE-2026-33697) (CVSS 7.5) showed that evidence bound to a key, but not to the TLS channel, can be relayed once that key leaks [V]. No standard is settled: the IETF's [SEAT working group](https://datatracker.ietf.org/wg/seat/documents/) has adopted only a use-cases document so far [V].
7. The release is in the transparency log, with [consistency and expiry checks](https://security.apple.com/data/documentation/private-cloud-compute/releasetransparency.json) [V].
8. GPU evidence is checked separately and tied to the same machine. Researchers have ["borrowed" GPU reports](https://tee.fail/) from other devices [V].
9. The hardware is where it should be. Apple keeps a ledger; Intel is [developing owner endorsements](https://www.intel.com/content/www/us/en/security-center/announcement/intel-security-announcement-2026-08-11-001.html) [V].
10. Any failure stops the upload, and rules can be updated quickly (*inference*).

**Who publishes the reference measurements?** Normally the service vendor. Attestation then proves only "this is the vendor's build", unless the build is also public, logged, and reproducible or audited (*inference*).

**Building blocks.** [RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html) (RATS) defines the roles [V]. [Confidential Containers](https://confidentialcontainers.org/docs/attestation/) provides a verifier and key broker [V]. An academic [open PCC equivalent](https://arxiv.org/html/2606.11145v1) still lacked a reproducible image and a transparency log in 2026 [V]. One vendor, [Tinfoil](https://docs.tinfoil.sh/verification/attestation-architecture), says it offers both [S].

## 4. Honest limits

**Takeaway.** Physical and software-only attacks have both defeated attestation, and the CPU vendors exclude the physical ones.

| Attack | Access needed | Result | Response |
|---|---|---|---|
| [BadRAM](https://badram.eu/) (CVE-2024-21944) | Tampered memory module, under US$10 | Replayed a good AMD measurement | Firmware fix, which a later interposer attack bypassed [V] |
| [TEE.fail](https://tee.fail/), Oct 2025 | Physical, under US$1,000 | Extracted Intel attestation keys; forged reports passed as up to date | Intel: [out of scope](https://www.intel.com/content/www/us/en/security-center/announcement/intel-security-announcement-2025-10-28-001.html) [V]. AMD: no fix planned, per the researchers [S] |
| [DDRop](https://research.google/pubs/ddrop-generic-memory-interposer-attacks-on-confidential-vms-by-dropping-ddr5-writes/), 2026 | Physical, under US$200, plus privileged software | Forced debug mode and forged reports on up-to-date Intel TDX | Intel: [outside its standard threat model](https://www.intel.com/content/www/us/en/security-center/announcement/intel-security-announcement-2026-08-11-001.html) [V] |
| [Staleus](https://xca-attacks.github.io/staleus/), 2026 | Malicious host software | Read and wrote an attested AMD VM | AMD advisory [V] |
| [BadFuse](https://arxiv.org/html/2605.12990v1), May 2026 | Host root on EPYC Milan, building on an earlier flaw | Extracted the AMD signing seed; reports forgeable for any firmware version | AMD saw no action needed, per the paper [V] |
| [Mior](https://xca-attacks.github.io/mior/), Nov 2026 | Malicious BIOS and host | Read, wrote and forged attestation on AMD | Firmware fix [V]; BIOS updates [due December](https://labs.cloudsecurityalliance.org/research/csa-research-note-mior-skyfall-sev-snp-confidential-ai-20261/) [S] |
| [Skyfall](https://skyfall-attack.github.io/), Nov 2026 | Malicious host | Leaked AMD VM registers, including a disk key in a demonstration with a modified guest kernel | Microcode fix [V] |
| [Intel TDX firmware flaws](https://docs.cloud.google.com/confidential-computing/confidential-vm/docs/security-bulletins), Aug 2026 | Privileged host | Could bypass attestation checks | Google patched its fleet [V] |

**The software inside is exposed too.** From as early as 8 November 2026 an attacker exploited NEAR AI's inference engine and "[could also have observed user requests](https://near.ai/blog/security-incident-report-sglang-vulnerability)", including confidential-mode ones. NEAR AI says confidential computing "does not protect against a vulnerability in the software running inside the environment" [V].

NVIDIA [excludes](https://docs.nvidia.com/confidential-computing/virtual-machines/threat-model.md) invasive package probing, fault injection and availability [V].

*Inference:* a truthful claim must name three residual risks: flaws in the enclosed software, physical access at the data centre, and failure of the chip maker's security.

## 5. Customer-controlled keys

**Takeaway.** A key can be withheld until a machine proves what it is running. Whoever administers the release policy holds the real control.

- **Azure:** Key Vault Premium or Managed HSM [releases a key when Microsoft Azure Attestation claims match its policy](https://learn.microsoft.com/en-us/azure/confidential-computing/concept-skr-attestation). A policy can also accept ordinary Trusted Launch VMs, so attested key release does not by itself mean confidential computing [V].
- **AWS:** its key service [compares the attestation document with the key policy](https://docs.aws.amazon.com/kms/latest/developerguide/conditions-attestation.html) and encrypts the reply to the enclave's public key. The default policy gives the owning account full access, so it must be tightened [V].
- **Google:** [Confidential Space](https://docs.cloud.google.com/confidential-computing/confidential-space/docs/confidential-space-overview) grants access after Google's or Intel's verifier approves the workload [V].

*Inference:* "customer-controlled" is true only if the key sits in the firm's own account. After release, plaintext is only as safe as the TEE.

## 6. New Zealand availability

| Region | Offered now |
|---|---|
| Azure New Zealand North | **Unresolved.** Microsoft's blog [lists AMD confidential VMs there from 3 June 2026](https://techcommunity.microsoft.com/blog/azureconfidentialcomputingblog/ga-dcasv6-and-ecasv6-confidential-vms-based-on-4th-generation-amd-epyc%E2%84%A2-processo/4451460) [V]. Its [price feed](https://prices.azure.com/api/retail/prices?$filter=armRegionName%20eq%20%27newzealandnorth%27%20and%20armSkuName%20eq%20%27Standard_DC4as_v6%27) shows none, though it lists other VMs there [V]. The feed also omits [Malaysia West](https://prices.azure.com/api/retail/prices?$filter=armRegionName%20eq%20%27malaysiawest%27%20and%20armSkuName%20eq%20%27Standard_DC4as_v6%27), announced the same day, so it may simply lag. Confirm with `az vm list-skus` |
| Azure Australia East | AMD confidential VMs, [priced](https://prices.azure.com/api/retail/prices?$filter=armRegionName%20eq%20%27australiaeast%27%20and%20armSkuName%20eq%20%27Standard_DC4as_v6%27) [V]. Confidential [H100 GPUs](https://prices.azure.com/api/retail/prices?$filter=serviceName%20eq%20%27Virtual%20Machines%27%20and%20contains%28armSkuName,%27Standard_NCC%27%29) are priced only in West Europe and three US regions [V] |
| AWS New Zealand | [Nitro Enclaves](https://aws.amazon.com/about-aws/whats-new/2025/10/aws-nitro-enclaves-available-in-all-regions/) since October 2025 [V]. The [region list](https://docs.aws.amazon.com/ec2/latest/instancetypes/ec2-instance-regions.html) shows no GPU families and none of the types [SEV-SNP requires](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/sev-snp.html) [V] |
| AWS Sydney | Nitro Enclaves, plus SEV-SNP on dedicated hosts (same sources) [V] |
| Google Cloud | [No New Zealand region](https://docs.cloud.google.com/compute/docs/regions-zones), and no Australian zones listed for [TDX or SEV-SNP](https://docs.cloud.google.com/confidential-computing/confidential-vm/docs/supported-configurations) [V]. Confidential G4 GPU machines, [released in August](https://docs.cloud.google.com/confidential-computing/confidential-vm/docs/release-notes), were announced for [every region with standard G4](https://cloud.google.com/blog/products/identity-security/verifiable-trust-in-the-ai-era-whats-new-in-confidential-computing), which [includes Melbourne](https://docs.cloud.google.com/compute/docs/gpus/gpu-regions-zones) [V], but on older AMD SEV with no hardware-signed CPU report |

**Would data leave New Zealand?** CPU-only work could stay, on AWS now and on Azure if confirmed. GPU work would go to Australia or further. The Privacy Commissioner's [2020 guidance](https://www.privacy.org.nz/assets/New-order/Your-responsibilities/Sending-information-overseas/2020-10-23-Principle-12-Guidance-A715314.pdf) says offshore processing by a cloud provider is not a disclosure under privacy principle 12 (sending personal information overseas) if the provider does not use the data for its own purposes [V]. The firm [generally remains responsible](https://www.privacy.org.nz/disclosing-personal-information-outside-new-zealand/) [V].

## 7. Alternatives that need less trust

- **Firm-controlled server** (*inference*): removes the third-party operator and needs no attestation. It costs hardware and patching, and relies on the firm's own IT security. It is the better first step beyond one PC.
- **Sending only low-confidence crops** cuts volume and context, not sensitivity. *Inference:* unreadable regions are disproportionately names and handwriting, so the crop is often the identifier itself. Handwriting also identifies its author: a [2020 study](https://arxiv.org/pdf/2003.07212) named the right writer from one word image 69–90% of the time, among 105–657 known writers [V].

## 8. Verifiable releases and signed reports for a small vendor

**Takeaway.** Signed builds with provenance are achievable now. Fully reproducible Windows installers take more work.

- [SLSA](https://slsa.dev/spec/v1.2/build-track-basics) grades build integrity. Level 2 needs signed provenance from a hosted builder; level 3 also hardens the build itself [V].
- GitHub attestations [reach level 2 by default, and level 3 with reusable workflows](https://docs.github.com/en/actions/concepts/security/artifact-attestations). Private repositories get no public transparency log [V].
- Customers can [verify offline](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/verify-attestations-offline), but will not learn of later key revocations [V].
- PyInstaller output can be [made repeatable](https://pyinstaller.org/en/stable/advanced-topics.html) with a fixed hash seed and timestamp [V]. [Embedded signatures](https://reproducible-builds.org/docs/embedded-signatures/) prevent byte-for-byte comparison [V], so also publish the unsigned payload's digest (*inference*).
- Microsoft's [Artifact Signing](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart) accepts New Zealand organisations, but not individual developers there [V].
- Processing reports can use the [in-toto](https://github.com/in-toto/attestation/blob/main/spec/README.md) statement format [V]. *Inference:* a report signed on the user's PC shows which version produced it and that it is unaltered, not that every identifier was found.

## 9. Four things that must not be confused

Entries without links are *inference* from sections 1–5. In the second column, each row adds to the one above.

| Mode | Protects against | Does NOT protect against | Customer's evidence |
|---|---|---|---|
| **Conventional encrypted cloud API** | Network eavesdropping; stolen disks | Provider staff, a breach of the provider, logging, legal demands. Documents are readable in server memory | TLS certificate, audit reports |
| **Zero-retention API contract** | Risks from stored copies. OpenAI's zero-retention endpoints fell [outside a 2025 court preservation order](https://openai.com/index/response-to-nyt-data-demands/) covering other API content [V] | Access during processing; [stated exceptions](https://openai.com/index/offering-zero-data-retention-for-frontier-models/), such as flagged images [V]; breach of contract | A promise and audits |
| **Confidential computing without independent verification** | Other tenants and ordinary host administrators, if hardware and firmware are sound | Whoever controls the image, reference values or verifier; all section 4 risks | A token from the vendor's own service |
| **Attested confidential computing with public transparency** | Secret software changes: clients refuse unpublished builds, and outsiders can inspect published ones | Flaws in published code, physical attacks, forged attestation, side channels, data leaving the country, missed redactions | Signed measurements, log proof, inspectable binaries |

## 10. Extension points worth reserving now

| Reserve | Shape | Offline use today |
|---|---|---|
| Processing backend interface, one local implementation | Takes a region image and task type; never a path, client or matter name | Engine swapping, sandboxing, benchmarks |
| `execution_location` on every result | Accepts only `local_device`; reserve `firm_server`, `remote_conventional` and `remote_attested` as separate values | Audit report states where each region was processed |
| Per-matter egress policy | `deny_all` by default, with approver and date | Makes the offline promise testable |
| Component manifest | SHA-256 of each binary, model and configuration; results cite its digest | Repeatable results, tamper detection |
| Key envelope | `key_id`, `wrap_scheme`, `wrap_version` around each matter's data key | Key rotation, secure disposal |
| Signed, versioned report | Input and output digests, manifest digest, unprocessed pages, mandatory limitations text | Tamper-evident audit |
| One nullable `evidence_ref` | Digest and media type of an external evidence file | None; it only reserves space |

**Do not build now:** an attestation verifier, key broker, relay, transparency log or any network client. A dormant remote code path would weaken the offline claim.

**A cloud mode would really require** (*inference*): a small, published, reproducible server image; a public log that outsiders monitor; every check in section 3; keys in the firm's account; an independent relay if anonymity is claimed; an external audit before launch; prompt firmware-floor updates; and legal approval.

## 11. Wording rules for claims

New Zealand businesses need [reasonable grounds when they make a claim, whether or not it proves false](https://www.comcom.govt.nz/__data/assets/pdf_file/0030/89850/Unsubstantiated-representations-Fact-sheet-July-2018.pdf) [V]. A 2020 US settlement with [Zoom](https://www.ftc.gov/news-events/news/press-releases/2020/11/ftc-requires-zoom-enhance-its-security-practices-part-settlement) concerned allegations that it advertised "end-to-end" encryption while holding the keys [V].

1. Never offer encryption in transit or at rest as evidence of confidential computing. For a conventional API, say: "The provider can technically access content while processing it."
2. Name the section 9 category. Do not substitute "private cloud", "secure enclave", "zero-knowledge" or "end-to-end encrypted".
3. Attribute contract promises and state exceptions: "Under its agreement, the provider does not retain…"
4. Say "attested" only if our client checks the evidence and refuses on failure, and "independently verifiable" only if outsiders can check published binaries against a public log.
5. Never say "nobody can access" or "even we cannot see". Say "designed to prevent our staff and the cloud operator from reading documents during processing", then name the three residual risks in section 4.
6. Location claims must cover logs, backups and support access.
7. For the offline release: "Documents are processed on this computer, and the application makes no network connections during processing." Test this for every release, and note that Windows, sync tools and other software are outside the claim.
8. A signed report "shows which version processed which files". It never certifies complete redaction.

## Gaps and conflicts

- Price listings in section 6 do not prove capacity.
- Google's technical brief was too large to open. AMD's bulletins timed out, so AMD's positions come from researchers.
- I found no Azure or AWS statement on exposure to Mior or Skyfall.
- One search found nothing on New Zealand-owned clouds offering confidential VMs, which is not evidence of absence.
- Melbourne GPU availability is pieced together from Google pages, not tested.
- Privilege, suppression orders and criminal disclosure rules were not researched and need legal advice.
