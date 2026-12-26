# Kayden's Embedded & EDA Agent Skills

A curated collection of practical [Agent Skills](https://agentskills.io/) for embedded firmware debugging and JLCEDA Pro / EasyEDA Pro workflows. Most skills are ports or adaptations; see [PROVENANCE.md](PROVENANCE.md) for the verified origin of every skill.

一套面向嵌入式固件调试和嘉立创 EDA 专业版（JLCEDA Pro / EasyEDA Pro）工作流的 Agent Skills 集合，来自真实项目和调试现场的实践总结。

> These are community skills, not official EasyEDA, JLCEDA, ITECH or other vendor products. Product names and trademarks belong to their respective owners.

## Included skills

| Skill | What it helps with | Requirements |
|---|---|---|
| [lceda-online-edit](skills/lceda-online-edit/README.md) | Safely inspect, annotate and edit a live JLCEDA Pro / EasyEDA Pro desktop session through its CLI: snapshots, API lookup, guarded edits, PCB transactions, session protection | JLCEDA Pro / EasyEDA Pro desktop client, Node.js 18+ |
| [lceda-pcb-review](skills/lceda-pcb-review/README.md) | Evidence-driven four-stage schematic & PCB review: structured evidence bundle, deterministic mechanical pre-checks, pin-by-pin datasheet matrix, layout/SI/PI/thermal/DFM checks and a severity-ranked report | Node.js 18+ (no npm deps); online extraction also needs `lceda-online-edit` and the desktop CLI |
| [easyeda-schematic-qa](skills/easyeda-schematic-qa/README.md) | Practical schematic QA and repair recipes on top of the official `easyeda-cli` / `easyeda-api` skills: netlist baseline checks, DRC cleanup, visual review, symbol/relayout guidance and evidence export | Official `easyeda-cli` + `easyeda-api` skills, desktop client, Node.js, Windows PowerShell |
| [embedded-stall-diagnosis](skills/embedded-stall-diagnosis/README.md) | Diagnose intermittent MCU stalls and watchdog-like faults without perturbing timing: progress timelines, watchpoints, RAM ring buffers and gap arithmetic | Python 3, `arm-none-eabi-gdb`, OpenOCD for the helper script |
| [pdf-parser](skills/pdf-parser/README.md) | Turn technical PDFs (datasheets, manuals, register maps, protocol specs) into page-by-page Markdown with tables and OCR fallback | Python 3.9+; optional Tesseract + Poppler for OCR |

The **ITECH power control** skill is maintained as a separate public repository (`itech-power-skill-public`) and is intentionally not duplicated here.

## Provenance

[PROVENANCE.md](PROVENANCE.md) records where each skill came from, the upstream commit where applicable, and what was changed for this repository.

- `lceda-online-edit` and `lceda-pcb-review` are **verbatim ports** of [Yvainekuozyx-la/lceda-pro-skills](https://github.com/Yvainekuozyx-la/lceda-pro-skills) at commit `9fdab9d2d8d597f16b7e396c16795bcde6f94d02`, licensed **MIT © 2026 lceda-pro-skills contributors**. The upstream license is included in each skill directory as `LICENSE-upstream.txt`; only the `README.md` files were added here.
- `easyeda-schematic-qa`, `embedded-stall-diagnosis` and `pdf-parser` were ported/adapted by Kayden Li from his earlier CodeBuddy personal workflows (AI-assisted), then sanitized for public release. No verbatim public upstream was located for these three as of 2026-12-26; see [PROVENANCE.md](PROVENANCE.md) for search notes.

## Installation

Each directory under `skills/` is a standard Agent Skill bundle (`SKILL.md` + optional `scripts/`, `references/`, `test/`).

### DeepSeek Harness (DSH)

Copy the skill directory into a DSH skills root, for example:

```powershell
# User-level skills root for DSH Desktop on this machine:
#   $env:DSH_HOME\skills\<skill-name>\
Copy-Item -Recurse .\skills\lceda-online-edit "$env:DSH_HOME\skills\lceda-online-edit"
```

DSH also discovers `~/.dsh/skills` and `~/.agents/skills`. Start a new session (or reload the catalog) if the skill does not appear immediately.

### Other Agent Skills clients

Copy the desired `skills/<name>` folder into the client's skills directory (for example `~/.claude/skills/<name>` or `~/.codex/skills/<name>`). For the LCEDA pair, copy **both** `lceda-online-edit` and `lceda-pcb-review` so the sibling dependency resolves.

`easyeda-schematic-qa` is a companion to the official EasyEDA skills. Install `easyeda-cli` and `easyeda-api` from the [EasyEDA skills repository](https://github.com/easyeda/easyeda-api-skill) first.

## Verification

Run from the repository root:

```powershell
node --test skills/lceda-online-edit/test/lceda-ctl.test.mjs
node --test skills/lceda-pcb-review/test/review-pipeline.test.mjs
python skills/pdf-parser/scripts/pdf_parser_v2.py --help
python skills/embedded-stall-diagnosis/scripts/read-progress.py --help
```

The two LCEDA test suites run fully offline with synthetic fixtures. Hardware-facing scripts are not exercised against a live board or a live EDA project by these tests.

## Safety and privacy

- Read the skill's `SKILL.md` and safety rules before letting an agent modify a real project or target.
- `lceda-online-edit` protects user-opened GUI sessions and refuses unsafe operations by default; keep snapshots and review every write.
- `lceda-pcb-review` is a review aid, not a substitute for EasyEDA/JLCEDA DRC, manufacturer capabilities or engineering sign-off. Missing evidence is reported as `BLOCKED`, not as a pass.
- Do not put real customer projects, firmware dumps, netlists, credentials or unredacted logs in issues or pull requests. See [CONTRIBUTING.md](CONTRIBUTING.md).
- No vendor PDFs, third-party skill packs or internal company materials are bundled.

## Contributing

Issues and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. For changes to hardware-facing behaviour, include the tool versions and the actual evidence you observed.

## Credits and third-party works

See [CREDITS.md](CREDITS.md) and [PROVENANCE.md](PROVENANCE.md). Third-party skills installed locally (for example the pstack-dsh port of poteto's skills, EasyEDA's official skills, or community embedded skill packs) are not redistributed here unless explicitly identified as an upstream source above.

## License

[MIT](LICENSE) © 2026 Kayden Li for original and adapted portions; `lceda-online-edit` and `lceda-pcb-review` remain MIT © 2026 lceda-pro-skills contributors. Third-party tools and trademarks referenced by name remain under their own terms.
