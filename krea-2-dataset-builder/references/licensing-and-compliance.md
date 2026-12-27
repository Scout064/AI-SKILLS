# Krea 2 Licensing, Acceptable Use, and Privacy

> Note: This summary reflects publicly reported terms as of late 2026 and is not legal advice. Always inspect the official license PDF at `https://www.krea.ai/krea-2-licensing` and the Acceptable Use Policy at `https://www.krea.ai/acceptable-use-policy` before shipping derivatives or commercial products.

## Krea 2 Community License Key Provisions

Krea 2 is **not** Apache-2.0 or MIT licensed. The Community License applies to the base weights **as well as derivatives (including trained LoRAs) and generated outputs**.

| Provision | Summary | Practical Dataset / Deployment Impact |
| --- | --- | --- |
| Commercial Threshold (§2.3) | Free commercial use only below **USD $1,000,000** trailing twelve-month (TTM) company-wide annual revenue (including affiliates). Above that, stop and obtain an Enterprise License (`opensource@krea.ai`). | Verify total group revenue before commercial use. Note: several third-party blogs incorrectly cite "<50 seats"; the license text specifies revenue. Reported self-hosting Enterprise entry (Oct 2026): from $1,000/month/model (10,000 images, 1 domain, 10 users, non-downstream). |
| Modification, Naming & Liability | Redistribution allowed under the same license. You keep ownership of outputs/derivatives, but **indemnification obligations run one-way from you to Krea**. | Third-party summaries note a 30-day termination notice and a **"Krea" naming prefix** requirement for distributed derivatives (e.g., "Krea Retro Film" with `NOTICE.txt`). Confirm exact wording in the official PDF before publishing. |
| Content Filters (§4.2) & Labeling (§4.3) | Mandatory reasonable content filters or equivalent review (classifier or human review) plus AI-content labeling per applicable law. | Applies to deployed products regardless of company size. |
| Acceptable Use Policy (§4.4) | Bans CSAM (§1), NCII (§2), unlawful impersonation/election interference (§3), **infringing third-party copyright, publicity, and digital-replica rights** (§4), military use (§5), mass surveillance (§6), fraud/defamation (§7), filter bypass (§8), deceptive "human-created" claims (§9), and **privacy/biometric violations** (§10). | Do not build or publish datasets containing unauthorized real people's faces or copyrighted works of living artists. Prefer private-first testing until rights are documented. |

## GDPR and EU Hosting Considerations

- Krea AI is a US provider with no documented EU hosting option. Enterprise API workspaces offer Zero Data Retention (ZDR) for Krea 2 API calls (excluded for certain Krea 3 Ultra/4K modes).
- For sensitive personal data, client likenesses, or strict EU/GDPR compliance, favor **local self-hosted training on `Krea-2-Raw`**, **local inference on `Krea-2-Turbo`**, and **local captioners** (`Qwen3-VL-4B-Instruct` or `JoyCaption`) over cloud trainers or cloud caption APIs.
