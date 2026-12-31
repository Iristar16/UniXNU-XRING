"""Replay the one-byte range probe. Never download or concatenate data."""
import json
from pathlib import Path
import re
import unittest


HERE = Path(__file__).resolve().parent
OBS = json.loads((HERE / "probe.json").read_bytes())
N = OBS["retained_bytes"]


def matches(offset, *, http, content_range, received_bytes, curl_exit):
    """Test the response shape only. This cannot establish archive identity."""
    if http != 206 or curl_exit != 0 or received_bytes != 1 or not isinstance(content_range, str):
        return False
    m = re.fullmatch(r"bytes ([0-9]{1,20})-([0-9]{1,20})/([0-9]{1,20})", content_range)
    return bool(m and int(m[1]) == offset == int(m[2]) < int(m[3]))


class RangeProbe(unittest.TestCase):
    def test_record(self):
        pins = json.loads((HERE.parent / "2q" / "sources.json").read_bytes())
        prior = json.loads((HERE.parent / "2q" / "checks.json").read_bytes())
        self.assertEqual(OBS["revision"], pins["llvm"]["revision"])
        self.assertEqual(N, prior["full_archive_transfer"]["received_bytes"])
        self.assertEqual(OBS["requested_range"], f"bytes={N}-{N}")
        self.assertFalse(matches(N, **OBS["probe"]))
        self.assertEqual(OBS["appended_bytes"], 0)

    def test_controls(self):
        sample = dict(http=206, content_range="bytes 7-7/9", received_bytes=1, curl_exit=0)
        self.assertTrue(matches(7, **sample))
        for change in (dict(http=200), dict(content_range=None), dict(content_range="bytes 6-6/9"),
                       dict(content_range="bytes 7-8/9"), dict(content_range="bytes 7-7/7"),
                       dict(received_bytes=0), dict(curl_exit=63)):
            with self.subTest(change=change):
                self.assertFalse(matches(7, **(sample | change)))


if __name__ == "__main__":
    unittest.main()
