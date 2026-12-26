# lceda-pcb-review

An evidence-driven four-stage schematic and PCB review SOP for **JLCEDA Pro / EasyEDA Pro**. It works with a live desktop session or an offline `.eprj3` project directory.

## The four stages

1. **Structured extraction + deterministic mechanical audit** — produces a `lceda-review-bundle/2` evidence bundle, netlist, DRC, geometry, ratlines and mechanical checks.
2. **Pin-by-pin datasheet matrix** — core ICs are checked against the original manufacturer datasheet; missing manuals keep pins `UNVERIFIED` and block sign-off.
3. **Layout / SI / PI / thermal / DFM review** — cross-checks geometry, stackup, rules and screenshots against public JLCPCB capability baselines.
4. **Severity-ranked report** — `BLOCKER` / `P0` / `P1` / `P2` / `INFO` findings with evidence anchors, and an overall verdict of `BLOCKED`, `CONDITIONAL` or `PASS`.

## Requirements

- Node.js 18+; no npm dependencies.
- For online extraction: the sibling `lceda-online-edit` skill and the JLCEDA Pro / EasyEDA Pro desktop CLI.
- For offline `.eprj3` review: the extraction script is standalone; no live client is required.

## Quick start

```powershell
# Online project (read-only extraction)
node .\scripts\extract-bundle.mjs --session <id> --out <workDir>\review-bundle

# Offline project
node .\scripts\extract-bundle.mjs --eprj3 <projectDir> --out <workDir>\review-bundle

# Deterministic mechanical audit
node .\scripts\audit-bundle.mjs --bundle <workDir>\review-bundle --out <workDir>\audit --layers 2 --profile jlc-basic
```

See [SKILL.md](SKILL.md) for the full SOP and the reference files under [references/](references/) for checklists and the report template.

## Tests

```powershell
node --test .\test\review-pipeline.test.mjs
```

The test suite expects the `lceda-online-edit` skill to be a sibling directory (as it is in this repository). All fixtures are synthetic and offline.

## Limitations

This is a review aid, not a replacement for the EDA tool's DRC, a licensed engineer's sign-off or the manufacturer's current capabilities. Never treat a missing evidence item as a pass. Verify JLCPCB capability numbers against current official documentation before fabrication.

## License and provenance

This skill is a verbatim port of [`lceda-pcb-review`](https://github.com/Yvainekuozyx-la/lceda-pro-skills/tree/9fdab9d2d8d597f16b7e396c16795bcde6f94d02/lceda-pcb-review) from `Yvainekuozyx-la/lceda-pro-skills` at commit `9fdab9d2d8d597f16b7e396c16795bcde6f94d02`. The upstream files are MIT © 2026 lceda-pro-skills contributors; the full upstream license is in [LICENSE-upstream.txt](LICENSE-upstream.txt). This repository added only this README and the provenance notice; the skill content is unchanged.

The upstream author has not endorsed this repository.
