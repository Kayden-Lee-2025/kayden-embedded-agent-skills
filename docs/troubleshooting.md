# Troubleshooting

Use this guide when a skill does not load, gives advice for the wrong board or tool, or a firmware debugging step does not work as expected.

## A skill is not picked up by your agent

- Confirm the skill folder was copied into the skills directory your agent actually reads, not only cloned somewhere on disk.
- Check that the skill folder contains its `SKILL.md` file and that the file name has not been changed.
- Restart the agent after installing or updating skills, then ask a question that clearly matches the skill description.
- Note the agent name and version when you report the problem.

## Advice does not match your board or toolchain

- Tell the agent the exact board, microcontroller, toolchain and version before asking for steps.
- Check pin names, clock settings and peripheral names against your board documentation, as these differ between similar boards.
- Do not apply register values or wiring advice from a different chip family without verifying them in the datasheet.

## Firmware does not build or flash

- Read the first compiler or linker error and fix that before later errors.
- Confirm the selected board, target chip and programmer match your hardware.
- Check cable, power and reset wiring before changing code.
- Copy the exact error, toolchain version and board name when you ask for help.

## JLCEDA or EasyEDA steps do not match the interface

- Note the JLCEDA or EasyEDA Pro version, as menus and tool names change between releases.
- Check whether the skill describes the web version or the desktop client.
- Include a screenshot with private project details removed if a menu or option is missing.

## Still stuck

Search existing issues first. If you open a new issue, include the skill name, agent and version, board or tool involved, steps to reproduce, expected behaviour, actual behaviour and relevant logs with secrets removed.
