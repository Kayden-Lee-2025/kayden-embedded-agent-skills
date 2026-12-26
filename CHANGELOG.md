# Changelog

All notable changes to this project are documented here. Versions follow a simple `vMAJOR.MINOR.PATCH` scheme for the skill collection.

## v0.1.0 - 2026-12-26

### Added

- Initial public collection of five Agent Skills: `lceda-online-edit`, `lceda-pcb-review`, `easyeda-schematic-qa`, `embedded-stall-diagnosis` and `pdf-parser`.
- Per-skill README files and a bilingual root README with installation and verification steps.
- `PROVENANCE.md` and `CREDITS.md` recording upstream sources, copyright notices and licenses.
- Upstream MIT license for `Yvainekuozyx-la/lceda-pro-skills` preserved in both verbatim LCEDA skills.
- CI workflow covering the upstream LCEDA Node tests on Windows (their target platform), Python syntax/help checks and PowerShell syntax checks.
- Issue forms and pull request template for community contributions.
- Demo screenshot generated from the repository's offline verification results.

### Changed / sanitized for public release

- Removed company-specific material from the public versions: internal case notes, private-network proxy defaults, personal paths and project-specific fixture data.
- Replaced the internal stall-diagnosis case with a clearly labelled fictional worked example and generic script defaults.
- Documented AI-assisted origin for the adapted skills and the separate ITECH power skill.

### Verification

- `lceda-online-edit`: 10/10 offline tests pass.
- `lceda-pcb-review`: 9/9 offline tests pass.
- Python helpers pass syntax and `--help` checks; the `read-progress.py` verdict logic was smoke-tested with synthetic GDB values.
- `pdf-parser` was smoke-tested on a synthetic PDF (inspect, extract, verify).

See [Releases](https://github.com/Kayden-Lee-2025/kayden-embedded-agent-skills/releases) for downloadable release notes.
