# lceda-online-edit

An Agent Skill for safely driving a running **JLCEDA Pro / EasyEDA Pro** desktop client through its `lceda-pro` CLI. It is aimed at live online/offline projects and existing user-opened GUI windows.

## What it covers

- Read-only inspection of the active project, boards, schematic pages, PCBs and the active document.
- Persistent pre-change snapshots (netlist, DRC, component positions) with completeness checks.
- Looking up the real `eda.*` API instead of guessing method names, enums or coordinates.
- Guarded script execution with a static safety filter and explicit confirmation for destructive operations.
- PCB edits inside a command-group transaction with business-result read-back and rollback checks.
- Canvas markers (`mark` / `unmark`) and careful handling of window focus.
- Protection of user-opened windows: `session close` is allowed only for sessions with `origin === "cli"`.

## Requirements

- JLCEDA Pro / EasyEDA Pro desktop client. Full capability checks require version **4.1.118+**; base support starts at 4.1.94.
- Node.js 18+ (no npm dependencies).
- The `lceda-pro` or `easyeda-pro` CLI in `PATH`, or set `LCEDA_PRO_CLI` / `EASYEDA_PRO_CLI` to its executable path.

## Quick start

```powershell
node .\scripts\lceda-ctl.mjs doctor
node .\scripts\lceda-ctl.mjs sessions
node .\scripts\lceda-ctl.mjs inspect --session <id>
node .\scripts\lceda-ctl.mjs snapshot --session <id> --out <snapshotDir>
```

See [SKILL.md](SKILL.md) for the non-negotiable rules and the full workflow, and [references/cli-and-api-cheatsheet.md](references/cli-and-api-cheatsheet.md) for API details and troubleshooting.

## Tests

```powershell
node --test .\test\lceda-ctl.test.mjs
```

The tests are offline and use synthetic fixtures; they do not modify any EDA project.

## Safety

This skill can issue write operations when explicitly requested by the user. Always save the user's unsaved work first, take a snapshot, review the planned change list and keep the user's GUI window open. The static guard is an application-level misuse guard, not an OS sandbox.

## License and provenance

This skill is a verbatim port of [`lceda-online-edit`](https://github.com/Yvainekuozyx-la/lceda-pro-skills/tree/9fdab9d2d8d597f16b7e396c16795bcde6f94d02/lceda-online-edit) from `Yvainekuozyx-la/lceda-pro-skills` at commit `9fdab9d2d8d597f16b7e396c16795bcde6f94d02`. The upstream files are MIT © 2026 lceda-pro-skills contributors; the full upstream license is in [LICENSE-upstream.txt](LICENSE-upstream.txt). This repository added only this README and the provenance notice; the skill content is unchanged.

The upstream author has not endorsed this repository.
