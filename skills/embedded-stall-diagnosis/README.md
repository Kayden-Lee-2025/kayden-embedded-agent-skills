# embedded-stall-diagnosis

Diagnose intermittent MCU firmware stalls where the obvious evidence methods (halting with GDB, adding printfs, widening timeouts) change or hide the fault.

## What it helps with

- A state register takes a value no code path seems to produce.
- A supervisor reports a stall the task cannot explain.
- The fault depends on timing or disappears when the CPU is halted.
- A rebuild temporarily hides the fault.

## Approach

1. Rule out neighbours and external host traffic.
2. Capture a timeline of every supervised task, not one snapshot.
3. Use watchpoints only to identify callers; for undisturbed timing use a RAM ring buffer.
4. Compute the gap and compare it with known blocking operations.
5. Enumerate every blocking call site, fix the root cause, then verify.

The full methodology is in [SKILL.md](SKILL.md). A generic illustrative worked example is in [references/worked-example.md](references/worked-example.md).

## Helper script

`scripts/read-progress.py` reads per-task progress entries from a halted MCU with `arm-none-eabi-gdb` and computes the gap for each task. Pass your own symbols, task names and timeouts:

```bash
python scripts/read-progress.py --elf build/app.elf \
  --now-sym g_now_ms --progress-sym s_progress --stalled-sym g_stall_mask \
  --names SAMPLER,CONTROL,LOGGER --timeouts 500,200,100
```

Requires `arm-none-eabi-gdb` and an OpenOCD server (or `--start-openocd`).

## Tests

```bash
python scripts/read-progress.py --help
```

The worked example is an illustrative composite, not a record of any real product incident. Verify the diagnosis on your own target before changing firmware.

## Provenance and license

Ported/adapted by Kayden Li from his earlier personal CodeBuddy skill workflow (AI-assisted) and sanitized for public release. No matching public upstream repository was located as of 2026-12-26; see [PROVENANCE.md](../../PROVENANCE.md). Original/adapted portions are [MIT](../../LICENSE) © 2026 Kayden Li.
