#!/usr/bin/env python3
"""Read per-task supervision progress from a halted MCU and compute the gap.

Purpose: distinguish the three stall signatures without a full debug session.

  all tasks stale + running=0   -> the main loop was blocked
  one task stale + running=1     -> that task is stuck inside a call
  all tasks recent, gap just over -> threshold too tight

Adjust symbols, task names and timeouts for the project under test. The
default symbol names match a layout of

    typedef struct { uint32_t started_ms; uint32_t completed_ms;
                     bool running; bool completed; } TaskProgress;
    static TaskProgress s_progress[APP_SCHEDULE_COUNT];

Usage:
    python read-progress.py --elf build/app.elf --count 6
    python read-progress.py --elf build/app.elf --now-sym g_now_ms \
        --progress-sym s_progress --stalled-sym g_stall_mask \
        --names SAMPLER,CONTROL,LOGGER --timeouts 500,200,100

Requires arm-none-eabi-gdb and an OpenOCD server already running
(`openocd -c "init" -c "halt"`), or pass --start-openocd to launch one.
"""

import argparse
import subprocess
import sys
import time

def build_openocd_cmd(interface, target):
    return ["openocd", "-f", "interface/%s.cfg" % interface,
            "-f", "target/%s.cfg" % target, "-c", "init", "-c", "halt"]


def run_gdb(elf, exprs, timeout=90):
    cmds = ["set pagination off", "target remote localhost:3333"]
    for e in exprs:
        cmds += ["-ex", "p %s" % e]
    cmds += ["-ex", "monitor resume"]
    cmd = ["arm-none-eabi-gdb", "-batch"] + cmds + [elf]
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return [l.strip().split("=", 1)[1].strip()
            for l in (r.stdout or "").splitlines() if l.strip().startswith("$")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--elf", required=True, help="ELF with debug symbols")
    ap.add_argument("--count", type=int, default=6,
                    help="how many progress entries to read")
    ap.add_argument("--now-sym", default="g_now_ms",
                    help="symbol holding the current tick")
    ap.add_argument("--progress-sym", default="s_progress")
    ap.add_argument("--stalled-sym", default="g_stall_mask")
    ap.add_argument("--names", default="",
                    help="comma-separated task names; default: task0, task1, ...")
    ap.add_argument("--timeouts", default="",
                    help="comma-separated per-task timeout in ms; 0 or missing means not supervised")
    ap.add_argument("--start-openocd", action="store_true")
    ap.add_argument("--interface", default="cmsis-dap")
    ap.add_argument("--target", default="stm32f4x")
    args = ap.parse_args()
    names = [x.strip() for x in args.names.split(",") if x.strip()]
    try:
        timeouts = [int(x.strip()) for x in args.timeouts.split(",") if x.strip()]
    except ValueError:
        print("--timeouts must be comma-separated integers in milliseconds", file=sys.stderr)
        return 2

    proc = None
    if args.start_openocd:
        proc = subprocess.Popen(build_openocd_cmd(args.interface, args.target),
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        time.sleep(3.0)

    try:
        exprs = [args.now_sym, args.stalled_sym]
        for i in range(args.count):
            for f in ("started_ms", "completed_ms", "running"):
                exprs.append("%s[%d].%s" % (args.progress_sym, i, f))

        vals = run_gdb(args.elf, exprs)
        if len(vals) < 2:
            print("no data returned; is the target halted and the symbol valid?",
                  file=sys.stderr)
            return 1

        now = int(vals[0])
        stalled = vals[1]
        print("now_ms        = %d" % now)
        print("stalled_mask  = %s" % stalled)
        print()
        print("  %-10s %-14s %-14s %-9s %-6s %s"
              % ("task", "completed_ms", "started_ms", "gap", "run", "verdict"))

        idx = 2
        stale_count = 0
        running_count = 0
        for i in range(args.count):
            try:
                started = int(vals[idx]); completed = int(vals[idx + 1])
                running = vals[idx + 2]
            except (IndexError, ValueError):
                break
            idx += 3
            timeout = timeouts[i] if i < len(timeouts) else 0
            name = names[i] if i < len(names) else "task%d" % i
            gap = now - completed if completed else 0
            run_flag = "1" if running in ("true", "1") else "0"
            if timeout == 0:
                verdict = "not supervised"
            elif completed == 0:
                verdict = "never completed"
            elif gap > timeout:
                verdict = "STALE (limit %d)" % timeout
                stale_count += 1
            else:
                verdict = "ok"
            if run_flag == "1":
                running_count += 1
            print("  %-10s %-14d %-14d %-9d %-6s %s"
                  % (name, completed, started, gap, run_flag, verdict))

        print()
        if stale_count == 0:
            print("conclusion: no task is stale")
        elif stale_count >= 3 and running_count == 0:
            print("conclusion: the main loop was blocked - "
                  "look for a synchronous write/erase/delay on the active path")
        elif running_count > 0:
            print("conclusion: a task is stuck inside a call - "
                  "the running flag with an old started_ms names it")
        else:
            print("conclusion: check whether these thresholds are realistic "
                  "for the current loop period")
        return 0
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()


if __name__ == "__main__":
    sys.exit(main())
