"""snapIPd gives one column per field when a return spells a name with spaces and with underscores."""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import snapIPd  # pylint: disable=wrong-import-position

_CSV = '''"Legend"
"=========="
"ip","timestamp"
"10.0.0.1","Wed Aug 19 12:00:00 UTC 2021"
"10.0.0.2","Wed Aug 19 12:00:00 PDT 2021"
"Second legend"
"=========="
"ip","first seen time","last seen time","country"
"10.0.0.3","2026-04-11 04:02:00 UTC","2026-04-12 05:03:00 UTC","US"
"Third legend"
"=========="
"ip","first_seen_time","last_seen_time","country"
"10.0.0.4","2026-04-13 06:04:00 UTC","2026-04-14 07:05:00 UTC","CA"
'''


def _run(text):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / 'ip_data.csv'
        path.write_text(text, encoding='utf-8')
        context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda p: pathlib.Path(p).name)
        headers, rows, _ = snapIPd.snapIPd.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return names, [dict(zip(names, row)) for row in rows]


class SnapIPdColumnsTest(unittest.TestCase):
    def test_both_spellings_fill_one_column(self):
        names, rows = _run(_CSV)
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(names.count('First Seen Time'), 1)
        by_ip = {row['IP']: row for row in rows}
        self.assertEqual(str(by_ip['10.0.0.3']['First Seen Time']), '2026-04-11 04:02:00+00:00')
        self.assertEqual(str(by_ip['10.0.0.4']['First Seen Time']), '2026-04-13 06:04:00+00:00')
        self.assertEqual(str(by_ip['10.0.0.4']['Last Seen Time']), '2026-04-14 07:05:00+00:00')

    def test_older_form_is_read_as_utc_only_when_it_says_utc(self):
        _, rows = _run(_CSV)
        by_ip = {row['IP']: row for row in rows}
        self.assertEqual(str(by_ip['10.0.0.1']['Timestamp']), '2021-08-19 12:00:00+00:00')
        self.assertEqual(by_ip['10.0.0.2']['Timestamp'], 'Wed Aug 19 12:00:00 PDT 2021')

    def test_both_spellings_in_one_section(self):
        text = ('"Legend"\n"=========="\n"ip","first seen time","first_seen_time"\n'
                '"10.0.0.5","2026-04-15 08:06:00 UTC",""\n'
                '"10.0.0.6","2026-04-15 08:06:00 UTC","2026-04-16 09:07:00 UTC"\n')
        names, rows = _run(text)
        self.assertEqual(names.count('First Seen Time'), 1)
        by_ip = {row['IP']: row for row in rows}
        self.assertEqual(str(by_ip['10.0.0.5']['First Seen Time']), '2026-04-15 08:06:00+00:00')
        self.assertEqual(str(by_ip['10.0.0.6']['First Seen Time']), '2026-04-16 09:07:00+00:00')


if __name__ == '__main__':
    unittest.main()
