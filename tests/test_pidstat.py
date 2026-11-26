"""Accounting and CLI checks, including a real FreeBSD process sample."""
import importlib.machinery
import importlib.util
import math
from pathlib import Path
import subprocess
import sys
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "src" / "pidstat"
loader = importlib.machinery.SourceFileLoader("pidstat", str(SOURCE))
spec = importlib.util.spec_from_loader(loader.name, loader)
pidstat = importlib.util.module_from_spec(spec)
sys.modules[loader.name] = pidstat
loader.exec_module(pidstat)

class Accounting(unittest.TestCase):
    def test_long_cpu_time(self):
        self.assertAlmostEqual(pidstat.parse_clock("2-03:04:05.123456"), 183845.123456)

    def test_missing_reset_counters_and_pid_reuse(self):
        args = pidstat.parser().parse_args(["-u", "-d"])
        proc = pidstat.Process(42, 1, "1001", "S", 4096, 0.1, "start A", "worker")
        before = {42: {"utime": 1.0, "stime": 0.5, "inblock": 2, "oublock": 4}}
        now = {42: {"utime": 2.0, "stime": 1.0, "inblock": 4, "oublock": 10}}
        def rows(current=now, current_proc=proc):
            return list(pidstat.formatted_rows(args, 2, {42: current_proc}, current, {42: proc}, before, {42}))
        self.assertEqual(rows()[0][3:8], ["50.00", "25.00", "75.00", "1.00", "3.00"])
        missing = {42: dict(now[42])}
        del missing[42]["inblock"]
        self.assertEqual(rows(missing), [])
        self.assertEqual(rows({42: dict(now[42], utime=0.0)}), [])
        replacement = pidstat.Process(42, 1, "1001", "S", 4096, 0.1, "start B", "worker")
        self.assertEqual(rows(current_proc=replacement), [])

    def test_memory_selection(self):
        args = pidstat.parser().parse_args(["-r"])
        self.assertIn("RSS_KiB", pidstat.header(args))
        self.assertNotIn("%CPU", pidstat.header(args))

@unittest.skipUnless(sys.platform.startswith("freebsd"), "FreeBSD accounting")
class FreeBSDIntegration(unittest.TestCase):
    def test_bad_intervals(self):
        for interval in ["nan", "inf", "0", "-1"]:
            with self.subTest(interval=interval):
                result = subprocess.run([sys.executable, str(SOURCE), "--", interval, "1"], capture_output=True, text=True, timeout=5)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)

    def test_live_busy_process(self):
        worker = subprocess.Popen([sys.executable, "-c", "while True: pass"])
        try:
            result = subprocess.run([sys.executable, str(SOURCE), "-p", str(worker.pid), "-u", "-r", "-d", "-w", "0.2", "2"], capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            lines = result.stdout.splitlines()
            self.assertEqual(len(lines), 3, result.stdout)
            header = lines[0].split()
            for line in lines[1:]:
                values = line.split()
                self.assertEqual(values[2], str(worker.pid))
                self.assertGreater(float(values[header.index("%CPU")]), 0)
                self.assertGreater(int(values[header.index("RSS_KiB")]), 0)
                for metric in ["minflt/s", "majflt/s", "read_ops/s", "write_ops/s", "cswch/s", "nvcswch/s"]:
                    number = float(values[header.index(metric)])
                    self.assertTrue(math.isfinite(number) and number >= 0)
        finally:
            worker.terminate()
            worker.wait(timeout=5)

if __name__ == "__main__":
    unittest.main()
