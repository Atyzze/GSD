from __future__ import annotations

import os
import subprocess
import sys
import time


class Child:
    pid, returncode = os.getpid(), None

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        return self.returncode

    def over_within(self, seconds: float):
        code = self.poll()
        if code is None:
            time.sleep(min(float(seconds), 0.05))
        return code


class Running(Child):
    def __init__(self, program: str = "import time; time.sleep(60)", *argv: str):
        self.process = subprocess.Popen([sys.executable, "-c", program, *argv], start_new_session=True)
        self.pid = self.process.pid

    @property
    def returncode(self):
        return self.process.returncode

    def poll(self):
        return self.process.poll()

    def wait(self, timeout=None):
        return self.process.wait(timeout)
