import importlib.util
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "scripts" / "read-progress.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("read_progress", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ReadProgressTests(unittest.TestCase):
    def _run_with(self, args, gdb_vals):
        mod = load_module()
        buf = io.StringIO()
        with (
            patch.object(mod, "run_gdb", return_value=gdb_vals),
            patch.object(sys, "argv", ["read-progress.py", "--elf", "app.elf", *args]),
            redirect_stdout(buf),
        ):
            rc = mod.main()
        return rc, buf.getvalue()

    def test_all_tasks_stale_with_running_zero_reports_blocked_main_loop(self):
        # now=5000; 3 tasks all completed at 1000 (gap=4000 > timeout=500), running=0
        vals = [
            "5000", "0x7",
            "900", "1000", "0",
            "900", "1000", "0",
            "900", "1000", "0",
        ]
        rc, out = self._run_with(["--count", "3", "--timeouts", "500,500,500"], vals)
        self.assertEqual(rc, 0)
        self.assertIn("conclusion: the main loop was blocked", out)

    def test_stale_task_with_running_one_reports_stuck_inside_call(self):
        vals = [
            "5000", "0x2",
            "4900", "4950", "0",
            "1000", "1000", "1",
        ]
        rc, out = self._run_with(["--count", "2", "--timeouts", "500,500"], vals)
        self.assertEqual(rc, 0)
        self.assertIn("STALE (limit 500)", out)
        self.assertIn("conclusion: a task is stuck inside a call", out)

    def test_recent_tasks_report_no_task_stale(self):
        vals = [
            "5000", "0x0",
            "4800", "4900", "0",
            "4850", "4920", "0",
        ]
        rc, out = self._run_with(["--count", "2", "--timeouts", "500,500"], vals)
        self.assertEqual(rc, 0)
        self.assertIn("conclusion: no task is stale", out)

    def test_timeout_zero_or_missing_is_not_supervised_and_custom_names(self):
        vals = [
            "5000", "0x0",
            "1000", "1000", "0",
            "1000", "1000", "0",
        ]
        rc, out = self._run_with(
            ["--count", "2", "--names", "SAMPLER,LOGGER", "--timeouts", "0"],
            vals,
        )
        self.assertEqual(rc, 0)
        self.assertIn("SAMPLER", out)
        self.assertIn("LOGGER", out)
        self.assertEqual(out.count("not supervised"), 2)
        self.assertIn("conclusion: no task is stale", out)


if __name__ == "__main__":
    unittest.main()
