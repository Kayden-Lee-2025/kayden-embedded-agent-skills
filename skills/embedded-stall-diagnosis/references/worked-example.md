# Illustrative worked example: a start command blocks the main loop

> This is a generic composite example, not a record of any real product or
> customer incident. Names, numbers and timing are illustrative.

## Symptom

A start command is accepted by a controller but the state machine never reaches
RUNNING. Instead it reports a generic stop/fault condition and stays there until
the next power cycle. Idle operation looks normal. No single task obviously
overruns its deadline.

## Step 1: rule out external actors

Leave the target idle for 30-60 s with **no** host traffic and sample the
supervision state. If the idle samples are clean, the trigger is an action.
Record which action. Also check that no other host or agent is talking to the
same board: two actors on one bench can produce contradictory evidence.

## Step 2: capture a timeline, not a single snapshot

Read every supervised task's progress entry, not only the one that complained:

| task | completed_ms | timeout_ms | running |
|---|---:|---:|---:|
| SAMPLER | 1 000 | 500 | 0 |
| CONTROL | 1 010 | 200 | 0 |
| LOGGER | 1 010 | 200 | 0 |

`now_ms = 3 200`. All three completed timestamps are stale by about the same
amount, and every `running` flag is clear. A single task stuck inside a call
would have `running = 1` and its own old `started_ms`; here the whole loop
stopped making progress.

## Step 3: use a watchpoint to find the caller, not to measure timing

Set a watchpoint on the stall-latch mask, continue a few times, and print a
backtrace at each hit. A watchpoint halts the CPU and changes real-time
behaviour, so use it only to identify the code path. For undisturbed timing,
write evidence to a small RAM ring buffer and read it out afterwards.

## Step 4: find the blocking call

A gap of hundreds of milliseconds to a few seconds with `running = 0` is the
signature of a synchronous operation in the main loop or a scheduler hook -
for example an EEPROM/flash page write, a blocking bus transaction, or a long
delay. Enumerate **every** call site of that primitive, not only the obvious
one. In this composite, a parameter-save path was wrapped to suspend
supervision while it wrote storage, but a second state-save path called the
same blocking write without the wrapper. The start command triggered the
second path.

## Step 5: fix and verify

Wrap or defer every blocking path consistently, then verify:

1. Idle for 20 s with no stall latch.
2. Issue the start action and confirm the state reaches RUNNING.
3. Exercise each save/erase path while running and confirm the loop keeps its
   progress timestamps current.
4. Confirm the stall mask is clear after each test.

If a path still blocks, check for a second call site rather than only widening
the timeout: a wider timeout hides the fault but leaves the root cause in place.
