# Provenance and attribution

Verified on 2026-12-26. This file records where each skill came from, what was changed, and which license/copyright applies. If you believe an attribution is missing or incorrect, please open an issue.

| Skill in this repo | Origin | Upstream license / copyright | Changes in this repo |
|---|---|---|---|
| `lceda-online-edit` | Verbatim port of `lceda-online-edit` from [Yvainekuozyx-la/lceda-pro-skills](https://github.com/Yvainekuozyx-la/lceda-pro-skills), commit `9fdab9d2d8d597f16b7e396c16795bcde6f94d02` | MIT, Copyright (c) 2026 lceda-pro-skills contributors. Full text: `skills/lceda-online-edit/LICENSE-upstream.txt` | Upstream SKILL.md, references, scripts and test are byte-for-byte identical. Added README.md, LICENSE-upstream.txt and provenance notice. |
| `lceda-pcb-review` | Verbatim port of `lceda-pcb-review` from the same upstream repository and commit | MIT, Copyright (c) 2026 lceda-pro-skills contributors. Full text: `skills/lceda-pcb-review/LICENSE-upstream.txt` | Upstream SKILL.md, references, scripts and test are byte-for-byte identical. Added README.md, LICENSE-upstream.txt and provenance notice. |
| `easyeda-schematic-qa` | Ported/adapted by Kayden Li from his earlier personal CodeBuddy skill workflow; AI-assisted practical notes from real schematic QA sessions. Uses the official EasyEDA CLI/API skills as external dependencies, not bundled here. | Original/adapted portions: MIT, Copyright (c) 2026 Kayden Li. EasyEDA official tools/skills remain under their own licenses. | Sanitized for public release: removed a personal install path, CodeBuddy-specific config paths and project-specific netlist counts; added README/LICENSE. |
| `embedded-stall-diagnosis` | Ported/adapted by Kayden Li from his earlier personal CodeBuddy skill workflow; AI-assisted synthesis from bench debugging. | Original/adapted portions: MIT, Copyright (c) 2026 Kayden Li. | Sanitized for public release: removed the internal worked case and project-specific defaults; replaced with a clearly fictional generic example; added README/LICENSE. |
| `pdf-parser` | Ported/adapted by Kayden Li from his earlier personal CodeBuddy skill workflow; AI-assisted. | Original/adapted portions: MIT, Copyright (c) 2026 Kayden Li. | Sanitized for public release: removed a private-network proxy default and company-network wording, changed defaults to portable paths/no proxy, converted SKILL.md to UTF-8; added README/LICENSE. |

## Public-upstream search notes for the three adapted skills

For `easyeda-schematic-qa`, `embedded-stall-diagnosis` and `pdf-parser`, GitHub repository search, SkillsMP/web search, Sourcegraph, grep.app and direct text-similarity comparison against a set of candidate public repositories (including EasyEDA official skills and several community LCEDA/embedded skill collections) did not locate a matching public implementation as of 2026-12-26. They are therefore recorded as AI-assisted adaptations from Kayden Li's earlier personal workflows, not as copies of a named public repository. If you know an upstream source for any of them, please open an issue with the repository URL and commit so attribution can be corrected.

## ITECH power skill

The separate `itech-power-skill-public` repository contains an AI-assisted skill written by Kayden Li from ITECH's official public programming documentation and bench observations. It does not redistribute the vendor PDF. See that repository's `PROVENANCE.md`.

## License scope

The repository's [MIT license](LICENSE) covers Kayden Li's original and adapted portions. The two verbatim `lceda-*` skills remain under the upstream MIT license and copyright (c) 2026 lceda-pro-skills contributors; the upstream license text is preserved verbatim in each skill directory. Third-party tools, trademarks and referenced skills remain under their own terms.
