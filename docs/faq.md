# Frequently asked questions

## What does this repository contain?

This repository contains agent skills for embedded firmware debugging and JLCEDA or EasyEDA Pro workflows. Some skills are ports or adaptations, with upstream attribution recorded in the repository.

## Where should I start?

Start with the README for installation and usage, then browse the `skills` directory for the skill that matches your task. Check each skill for its own prerequisites, supported tools and safety notes before using it with hardware.

## Why is attribution important here?

Ports and adaptations should keep credit for the original work and make their provenance clear. See `CREDITS.md` and `PROVENANCE.md` for attribution and origin details, and preserve those notices when adapting a skill.

## Can a skill replace hardware testing?

No. Agent guidance can help structure debugging, but firmware and board workflows still need verification on the target hardware. Check voltages, pin assignments, tool settings and generated outputs before flashing firmware or ordering boards.

## What should I include in a bug report?

Name the skill, agent or tool version, target board or chip, relevant tool versions, steps to reproduce the problem, expected behaviour and actual behaviour. Remove credentials, private designs and other sensitive material from logs or screenshots.

## How can I contribute?

Read `CONTRIBUTING.md` before opening a pull request. For a port or adaptation, include the upstream source and attribution, explain what changed and note how you tested the skill.
