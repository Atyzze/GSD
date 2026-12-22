from __future__ import annotations



MISSED, CLEAN, OPEN, BOUGHT_NOTHING = "missed", "clean", "open", "bought_nothing"
UNTESTED = "ended_untested"
CHEAP, DEEP = "up to 4,096", "from 16,384"
CONFIRM_AFTER = {CHEAP: 1000, DEEP: 300}
SALT_WHILE_TESTING = {CHEAP: 0.5, DEEP: 0.1}
SALT_CONFIRMED = 0.01

