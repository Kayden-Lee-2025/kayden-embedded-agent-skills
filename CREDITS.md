# Credits and third-party works

This repository is a curated set of skills ported and adapted by Kayden Li. Two skills are verbatim ports of a public MIT-licensed repository; the others were adapted from Kayden Li's earlier personal agent-skill workflows (including CodeBuddy-era skills). See [PROVENANCE.md](PROVENANCE.md) for the per-skill origin record.

## Upstream source: lceda-pro-skills

- **Repository:** [Yvainekuozyx-la/lceda-pro-skills](https://github.com/Yvainekuozyx-la/lceda-pro-skills)
- **Commit used:** `9fdab9d2d8d597f16b7e396c16795bcde6f94d02` (2026-12-23, "docs: polish bilingual README with badges, usage examples, and live test output")
- **License:** MIT — Copyright (c) 2026 lceda-pro-skills contributors. The full license text is preserved in `skills/lceda-online-edit/LICENSE-upstream.txt` and `skills/lceda-pcb-review/LICENSE-upstream.txt`.
- **What was copied:** `lceda-online-edit` and `lceda-pcb-review` in full (SKILL.md, references, scripts, tests). Files are byte-for-byte identical to the upstream commit; this repository only adds `README.md` files and provenance/license notices. The upstream author has not endorsed this repository.

## Tools and public data referenced

- **JLCEDA Pro / EasyEDA Pro** and the official EasyEDA agent skills (`easyeda-cli`, `easyeda-api`, `easyeda-schematic-review`) are separate projects by their respective authors. `easyeda-schematic-qa` is an independent companion workflow and requires the official skills for CLI/bridge access. See <https://github.com/easyeda/easyeda-api-skill>.
- **JLCPCB public manufacturing capabilities** are referenced in `lceda-pcb-review` as review baselines, verified as of 2026-12. Always re-check current official capability tables before manufacturing.
- **Tesseract OCR**, **Poppler**, **pdfplumber**, **pypdf**, **pytesseract** and **pdf2image** are third-party tools installed by the user; none are bundled here.
- **OpenOCD**, `arm-none-eabi-gdb`, J-Link and other debug tools are external tools referenced by `embedded-stall-diagnosis`.

## Skills deliberately not included

- **pstack / pstack-dsh**: poteto (Lauren Tan)'s pstack methodology and the community DeepSeek Harness port are MIT-licensed third-party works. They are not part of this repository. See the upstream [pstack](https://github.com/backnotprop/pstack) and [dsh-pstack](https://github.com/Minus77/dsh-pstack) projects.
- **EasyEDA official skills** (`easyeda-cli`, `easyeda-api`, `easyeda-schematic-review`): install from the EasyEDA project; do not treat them as original work of this repository.
- **LeoKemp223/embed-ai-tool** and other community skill packs installed locally are not copied here.

If you believe a file here improperly includes third-party content, please open an issue so it can be corrected or attributed.
