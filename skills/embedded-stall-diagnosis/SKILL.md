---
name: embedded-stall-diagnosis
description: Diagnose intermittent firmware faults on an MCU target over a debug probe (CMSIS-DAP / J-Link / OpenOCD) - a state register that jumps for no visible reason, a supervised task that reports a stall it cannot explain, a watchdog reset loop, or a bug that reproduces in one build and not the next. Use when a fault is timing-dependent, when halting the CPU with GDB changes the symptom, or when the same code paths pass in review but fail on the bench.
---

# Diagnosing an intermittent firmware stall

## When this applies

Use this skill when a target misbehaves in a way that is not a plain crash:

- A status register takes a value that no code path obviously produces
- A supervision / health monitor reports a stall the task itself cannot explain
- The fault appears only after a specific user action, or only sometimes
- Reading the state with GDB halt-then-inspect makes the fault disappear
- A rebuild fixes it, then it comes back

The core difficulty is always the same: **the evidence you need lives in the
Timing pattern, and every naive way of looking at it perturbs that timing.**
This skill is about getting evidence without disturbing the thing being measured.

## Order of investigation

Do these in order. Each one rules out a whole class of causes cheaply.

### 1. Prove the fault is internal, not a neighbour

Before touching code, confirm nothing else is driving the device:

- Is another host, script, or agent connected to the same Modbus / HTTP / shell?
- Does the fault survive a cold power cycle with **no** host traffic at all?
- Has the firmware changed since the fault was first seen? Compare the artefact
  hash, not the filename.

Idle the target for 30-60 s and sample the suspect register. If it stays
nominal, the fault is triggered by an action - note which one, that is the
first real clue. Only several concurrent actors on one bench is enough to
produce results that look like a code bug. Rule this out before suspecting code.

### 2. Capture a timeline, not a snapshot

A single halted read cannot distinguish these three causes:

| Cause | Signature |
|---|---|
| A task is stuck inside one call | `running = true`, `started_ms` old, `completed_ms` old |
| The whole loop was blocked | all tasks have stale `completed_ms`, `running = false` |
| A threshold is too tight | `completed_ms` recent but the gap just exceeds it |

Sample the progress structure of **every** supervised task, not just the one
that complained. If all of them share the same stale timestamp, the main loop
was blocked and the individual tasks are victims.

`scripts/read-progress.py` does this for a common layout; adapt the symbol
names.

### 3. Watch the write, not the value

Reading the variable tells you it changed. A hardware watchpoint tells you
**who** changed it and from where:

```
watch <symbol>
continue
bt
```

On Cortex-M the debug unit usually offers 4-6 hardware comparators, which is
enough for one or two variables. Two cautions:

- A watchpoint halts the CPU each time it fires, so the run is no longer
  real-time. Use it to identify the **caller**, then stop using it for timing.
- Batch GDB with six `continue` commands and only the last `bt` is printed.
  To attribute every write, either print `bt` after each hit or record into a
  ring buffer in RAM (next step).

### 4. Add a temporary ring buffer when the fault needs undisturbed timing

When halting changes the behaviour, write the evidence into RAM and read it
out afterwards:

```c
/* TEMP_DEBUG_BEGIN  (delete the whole block when done) */
#define LOG_N 32U
typedef struct {
    uint32_t now, completed_ms, started_ms;
    uint16_t task, timeout;
    uint8_t  running, from;
} Event;
static Event s_log[LOG_N];
static uint8_t s_log_idx;
/* TEMP_DEBUG_END */
```

Record immediately before the suspicious assignment, never after - by then the
state you want to explain has already been overwritten. Keep the block clearly
delimited so removing it is mechanical, and remove it in the same session; a
debug hook left in place becomes a future reader's wrong assumption.

Read it out with GDB, field by field:

```
p s_log_idx
p s_log[0].now
p s_log[0].completed_ms
p s_log[0].task
```

Printing a whole struct relies on GDB's formatting and is easy to truncate;
per-field reads survive odd encodings and struct padding.

### 5. Compute the gap, do not eyeball it

The decisive number is almost always a difference:

```
gap = now - completed_ms
```

Compare it against the threshold for that task. A gap that matches a known
blocking operation (an EEPROM page write, a flash erase, a synchronous
network call, a `HAL_Delay`) identifies the culprit immediately. In the case
that motivated this skill, six tasks all had `gap ≈ 2280 ms` while `running`
was false for every one - the loop was blocked by a synchronous EEPROM write,
not six tasks doing too much work.

### 6. Find every path that blocks, not just the obvious one

Once a blocking call is identified, enumerate **all** call sites of the
pattern - do not fix the first one found. A single subsystem commonly has two
or three:

- parameter save
- calibration save
- boot / statistics record
- factory reset

The original fault typically comes from the path that was overlooked. Search
by the blocking primitive (`save_`, `Write`, `Erase`, `Delay`), not by the
feature name.

## Tooling notes

**Rebuild discipline.** A replaced static library frequently does not trigger
a relink, so `ninja` reports success while the ELF still contains the old code.
If a change has no effect, delete the executable and the final binary and
rebuild before concluding anything:

```bash
rm build/app.elf build/app.bin
```

Confirm the change is really in the image by checking a symbol disappears or
appears:

```bash
arm-none-eabi-nm build/app.elf | grep <symbol>
arm-none-eabi-objdump -d --disassemble=<func> build/app.elf | grep <pattern>
```

**Probe setup.** For OpenOCD batch work a persistent server plus a thin client
is more reliable than one openocd per operation, because each openocd start
costs several seconds and briefly halts the target:

```bash
openocd -f interface/cmsis-dap.cfg -f target/stm32f4x.cfg -c "init" -c "halt"
arm-none-eabi-gdb -batch -ex "target remote localhost:3333" \
  -ex "p s_state" -ex "monitor resume" app.elf
```

Always `monitor resume` before exiting, or the target is left halted and the
next measurement is meaningless.

**Timing of the first sample.** A stall that only appears at start-up will be
gone by the time a human has read the log. Start sampling immediately after
reset, not after the usual settling delay.

## Anti-patterns

| Temptation | Why it misleads |
|---|---|
| Trust a single halted read | Hides whether the value was latched, and when |
| Widen a timeout to make the fault vanish | The fault becomes rarer, not fixed; the root cause still exists |
| Treat "cannot measure" as "not running" | A supervision layer that latches a fault when its clock is unavailable will blame innocent tasks |
| Fix the first blocking path found | The observed fault often comes from the second one |
| Leave the debug ring buffer in | A later reader trusts stale instrumentation |
| Assume a neighbour's traffic is irrelevant | Two hosts on one bench produce convincing but useless evidence |

## Reference

- `references/worked-example.md` - illustrative composite example: a start
  command that fell into a fault, traced to an unwrapped synchronous storage
  write through watchpoint, ring buffer, and gap arithmetic. The example is
  generic and not a real product incident.
- `scripts/read-progress.py` - sample per-task progress and compute the gap
  against each threshold. Pass `--now-sym`, `--names`, and `--timeouts` for
  your project's symbols and supervision limits.
