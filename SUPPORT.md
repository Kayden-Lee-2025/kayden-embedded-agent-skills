# Support

Thanks for using these embedded agent skills. This page explains where to
ask for help and what to include so problems can be reproduced.

## Before you open an issue

1. Read the skill instructions in the relevant folder under `skills/` and
   check the README for the supported workflows.
2. Search the existing issues to see whether your problem is already
   reported.
3. Try the smallest example that still shows the problem. For firmware
   debugging skills, note the exact board, chip and probe or adapter. For
   JLCEDA and EasyEDA Pro skills, note the application version and whether
   you used the desktop or web version.

## Opening an issue

Include the following where relevant:

- The skill name and the agent or tool you ran it with, including versions.
- Your operating system and, for hardware problems, the board, chip,
  debugger or serial adapter, and how they are connected.
- The prompt or command you used, with secrets, keys and private project
  details removed.
- The output you expected and the output or error you actually saw.
- Logs, screenshots or a minimal project that reproduces the problem.

Please do not post passwords, API keys, private schematics or other
sensitive material in an issue.

## Questions about upstream material

Some skills are ports or adaptations of upstream work. See `CREDITS.md`
and `PROVENANCE.md` for attribution. If your question is about the
original upstream project rather than this adaptation, the upstream
project may be the better place to ask, but feel free to open an issue
here if you are unsure.

## Contributing a fix

If you already have a fix, a pull request is welcome. Please follow
`CONTRIBUTING.md` and explain how you tested the change, including the
hardware or application version you tested with.
