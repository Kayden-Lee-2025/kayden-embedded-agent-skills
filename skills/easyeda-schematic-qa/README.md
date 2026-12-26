# easyeda-schematic-qa

A practical companion workflow for **schematic quality review and repair** in JLCEDA Pro / EasyEDA Pro, on top of the official `easyeda-cli` and `easyeda-api` skills.

This skill captures hands-on recipes and pitfalls that are not in the official CLI/API reference: netlist baseline verification, DRC rule cleanup, visual review for overlapping text/objects, symbol replacement (including QFN exposed pads), page re-layout, and high-resolution evidence export.

## Requirements

- JLCEDA Pro / EasyEDA Pro desktop client.
- Official `easyeda-cli` and `easyeda-api` skills installed separately. See <https://github.com/easyeda/easyeda-api-skill>.
- Node.js for the editor-side script templates and PowerShell for the two helper scripts.

## Optional environment variables

| Variable | Purpose |
|---|---|
| `LCEDA_PRO_EXE` | Path to `lceda-pro.exe` if it is not on `PATH` and not in a standard install location. |
| `EASYEDA_API_SKILL_DIR` | Path to the official `easyeda-api` skill directory when it is not a sibling of this skill. |

## How to use

1. Install the official EasyEDA skills and connect the desktop client / API bridge.
2. Read [SKILL.md](SKILL.md) before editing a real schematic. The script files are templates: replace `__PROJECT_ID__`, page UUIDs and expected netlist counts with values from your own project.
3. Use `scripts/ensure-bridge.ps1` / `scripts/ensure-mcp.ps1` to start the optional bridge or MCP service, then run the recipes with `lceda-pro invoke`.

No project IDs, UUIDs or real board netlists are included in this skill.

## Provenance and license

Ported/adapted by Kayden Li from his earlier personal CodeBuddy skill workflow (AI-assisted) and sanitized for public release. No matching public upstream repository was located as of 2026-12-26; see [PROVENANCE.md](../../PROVENANCE.md). Original/adapted portions are [MIT](../../LICENSE) © 2026 Kayden Li. The official EasyEDA skills and tools are separate third-party projects and are not bundled here.
