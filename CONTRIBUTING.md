# Contributing

Thanks for helping improve these skills. Bug reports, better checklists, real-world failure modes and small focused patches are all welcome.

## Before you open an issue or PR

- **Do not include company or customer secrets.** Remove IP addresses, serial numbers, MAC addresses, usernames, local paths, API keys, project names and anything under NDA. Use synthetic examples or redact them as `<serial>`, `<private-ip>`, `<project>`.
- **Do not attach vendor manuals or copyrighted PDFs.** Link to the vendor's official download page instead.
- **Do not include real board archives, firmware images, netlists or logs** unless they are your own synthetic fixtures and contain no third-party sensitive data.
- For hardware-facing behaviour, report the tool version and what you actually observed. A plausible explanation without a read-back or a test is not evidence.

## Pull requests

1. Keep each PR focused on one skill or one clear improvement.
2. Preserve the YAML frontmatter keys `name` and `description` in `SKILL.md`. Keep names kebab-case and descriptions trigger-oriented.
3. For script changes, add or update offline tests where practical:

   ```powershell
   node --test skills/lceda-online-edit/test/lceda-ctl.test.mjs
   node --test skills/lceda-pcb-review/test/review-pipeline.test.mjs
   python skills/pdf-parser/scripts/pdf_parser_v2.py --help
   python skills/embedded-stall-diagnosis/scripts/read-progress.py --help
   ```

4. For changes to commands that touch real hardware or a live EDA project, state in the PR:
   - tool / firmware / datasheet version,
   - what you ran (redacted if needed),
   - what the tool returned before and after the change,
   - any safety impact (writes, deletes, electrical output, state restoration).
5. Do not claim a live-hardware verification you did not perform. Pure documentation changes can say "no hardware verification needed".
6. By contributing you agree your contribution is licensed under the repository's MIT License and that you have the right to submit it.

## Reporting security issues

If a script could damage a project, close a user's unsaved editor session, or expose credentials, please report it privately to the maintainer rather than posting exploit details in a public issue. Do not paste real secrets into a report.
