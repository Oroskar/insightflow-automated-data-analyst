# Publication security and privacy audit

Date: 13 December 2026. Scope: the dedicated InsightFlow project files selected for public publication and the history reachable from its main branch. This is a publication audit for a trusted local portfolio application, not a penetration test or a certification.

## Current privacy status — 25 December 2026

The earlier audit below checked credential patterns but did not exclude personal career material. Interview preparation and career drafts were publicly committed. They have now been removed from the current branch and preserved privately. Earlier commits still expose those documents; this remains open until a separately approved history cleanup. A clean credential scan does not establish that documentation is suitable for publication.

## Files and Git history

- Scanned tracked code, documentation, data, workflow configuration and main-branch historical blobs for credential formats, personal absolute paths and email addresses.
- Replaced the personal email in all three unpublished commits with the account's GitHub noreply address. Future commits use that address through repository-local Git configuration; global Git settings were not changed.
- Decoded the sample Excel workbook's XML and the sample PDF's text/metadata for privacy review. Reviewed actual application screenshots; they show only this project and its demonstration data.
- No credential/token/private-key or sensitive absolute-path finding remained in the audited payload. Public professional name and GitHub account are intentional attribution.
- detect-secrets 1.5.0 found three high-entropy strings. All three were independently verified as dataset/archive SHA-256 checksums, not credentials. [Machine-readable audit evidence](security-audit.json).
- Only main is pushed. Local backup refs, `.venv`, runtime uploads/history, temporary n8n profile, n8n encryption keys and unrelated files are excluded.

## Dataset redistribution

[UCI's source page](https://archive.ics.uci.edu/dataset/352/online+retail) explicitly identifies Online Retail as CC BY 4.0. The [license](https://creativecommons.org/licenses/by/4.0/) permits sharing and adaptation with attribution and an indication of changes. This project supplies the author, title, DOI, source link, license link and sampling/adapter changes in `DATA_SOURCES.md`, the dataset manifest and the dataset's own license notice. UCI data remains under CC BY 4.0; project code and fictional data use MIT.

The real sample contains the public source's customer/invoice/product identifiers, transaction values and countries. It contains no added customer names, contact details or private business data. No attempts were made to identify source customers. Synthetic records are fictional.

## Application boundaries

SQL exploration accepts one SELECT/WITH statement, disables DuckDB external access, locks configuration, limits memory/results and interrupts long queries. Excel export neutralizes formula-like untrusted text. The reporting receiver binds to localhost and restricts datasets to basenames in its configured input directory. Optional Ollama receives calculated evidence at localhost; displayed explanations are selected from approved wording. No API key, mail sender, telemetry account or paid API is configured.

The product remains a trusted single-user local application. It has no authentication, multi-user authorization or Internet-facing deployment. Original uploads are deliberately preserved and are not sanitized into safe business values; handle them as source files. This audit does not establish the absence of every possible vulnerability or every possible secret format.
