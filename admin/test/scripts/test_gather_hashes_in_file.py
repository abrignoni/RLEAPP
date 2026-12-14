"""Pin that gather_hashes_in_file reads an AirDrop NDJSON log of any length.

The helper sizes a progress interval from the file's line count divided by 100.
A log of fewer than 100 lines made that interval 0, and the modulo on it raised
ZeroDivisionError, so airdropEmails, airdropNumbers and airdropRealname failed
on short logs. Every record here is synthetic.
"""
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import scripts.ilapfuncs as ilapfuncs  # pylint: disable=wrong-import-position

REGEX = re.compile(r"Email=\[((\w{5}\.{3}\w{5}(, )?)+)\]")


def _record(message):
    return json.dumps({'timestamp': '2026-01-01 00:00:00.000000-0000',
                       'eventMessage': message, 'subsystem': 'com.example.sharing',
                       'category': 'Example', 'traceID': 1})


class TestGatherHashesInFile(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='leapp_gather_hashes_')
        self.addCleanup(shutil.rmtree, self.tmp, True)
        patcher = mock.patch.object(ilapfuncs, 'logfunc', lambda *_a, **_k: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _write(self, lines):
        path = os.path.join(self.tmp, 'airdrop.ndjson')
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write(''.join(line + '\n' for line in lines))
        return path

    def test_short_log_without_candidates(self):
        path = self._write([_record('Status update') for _ in range(5)])
        self.assertEqual(ilapfuncs.gather_hashes_in_file(path, REGEX), {})

    def test_short_log_with_candidate(self):
        path = self._write([_record('Status update'),
                            _record('Email=[abcde...vwxyz]')])
        found = ilapfuncs.gather_hashes_in_file(path, REGEX)
        self.assertEqual(list(found), [('abcde', 'vwxyz')])

    def test_empty_log(self):
        self.assertEqual(ilapfuncs.gather_hashes_in_file(self._write([]), REGEX), {})

    def test_long_log_without_candidates(self):
        path = self._write([_record('Status update') for _ in range(100)])
        self.assertEqual(ilapfuncs.gather_hashes_in_file(path, REGEX), {})


if __name__ == '__main__':
    unittest.main()
