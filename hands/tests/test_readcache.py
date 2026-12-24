"""teeny_hands.readcache: a store that cannot be written is a miss, never
a failed read -- the fetched answer goes back to the caller even when it
cannot be written down, and an ordinary answer is still cached."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))

from teeny_hands import hand, readcache  # noqa: E402


class ReadCacheTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        (root / "secrets").mkdir()
        (root / "secrets" / "teeny.env").write_text("")
        self._env = dict(os.environ)
        self.addCleanup(self._restore)
        os.environ["TEENY_ROOT"] = str(root)
        os.environ["TEENY_NOW"] = "1789369200"
        hand._ENV_CACHE = None
        self.cache = readcache.ReadCache("probe_cache", "PROBE_KEY", {"thing": 60}, "PROBE_CACHE")

    def _restore(self):
        os.environ.clear()
        os.environ.update(self._env)
        hand._ENV_CACHE = None

    def test_an_answer_json_cannot_hold_still_reaches_the_caller(self):
        calls = []

        def fetch():
            calls.append(1)
            return {"tags": {"a", "b"}}

        self.assertEqual(self.cache.cached("thing", ("x",), fetch), {"tags": {"a", "b"}})
        # Not kept, so the next read asks again -- but neither read failed.
        self.assertEqual(self.cache.cached("thing", ("x",), fetch), {"tags": {"a", "b"}})
        self.assertEqual(len(calls), 2)

    def test_an_ordinary_answer_is_cached(self):
        calls = []

        def fetch():
            calls.append(1)
            return {"n": 1}

        self.assertEqual(self.cache.cached("thing", ("y",), fetch), {"n": 1})
        self.assertEqual(self.cache.cached("thing", ("y",), fetch), {"n": 1})
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
