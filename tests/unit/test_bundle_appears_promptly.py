from __future__ import annotations

import json


class _Counter:
    def __init__(self):
        self.flushes = 0

    def payload(self):
        self.flushes += 1
        return {"reads": 0}

    def reset(self):
        pass


