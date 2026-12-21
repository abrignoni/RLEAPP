"""Snapchat call_logs.csv: the participants listed under each call (abrignoni/RLEAPP issue 770)."""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import snapCalllogsN as module  # pylint: disable=wrong-import-position

_HEADER = ('call_id,call_creator_username,call_type,number_of_participants,call_start,call_end,duration,'
           'network,connection_result')
_CSV = f'''call_id is a made-up legend line
Talk History
"==========================="
{_HEADER}
1001,user-a,AUDIO,2,Nov 02 2026 16:14:02 UTC,Nov 02 2026 16:17:31 UTC,3m28s,WIFI,SUCCESS
"---------------------------"
participant_username
username,joined_timestamp,leave_timestamp
user-b,Nov 02 2026 16:14:02 UTC,Nov 02 2026 16:17:31 UTC
user-c,Nov 02 2026 16:15:00 UTC,
"==========================="
{_HEADER}
1002,user-a,VIDEO,1,Nov 03 2026 16:14:02 UTC,Nov 03 2026 16:14:12 UTC,10s,WIFI,FAILED
"==========================="
{_HEADER}
1003,user-d,AUDIO,2,Nov 04 2026 16:14:02 UTC,Nov 04 2026 16:14:12 UTC,10s,WIFI,SUCCESS
"---------------------------"
something_else
name,value
x,y
"---------------------------"
participant_username
leave_timestamp,username,joined_timestamp
Nov 04 2026 16:14:12 UTC,user-a,Nov 04 2026 16:14:02 PST
'''


def _run(function, *texts):
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for number, text in enumerate(texts):
            folder = pathlib.Path(tmp) / str(number)
            folder.mkdir()
            (folder / 'call_logs.csv').write_text(text, encoding='utf-8')
            paths.append(str(folder / 'call_logs.csv'))
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=lambda p: p)
        headers, rows, source = function.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    assert all(len(row) == len(names) for row in rows)
    return [dict(zip(names, row)) for row in rows], source


class SnapCallLogsTest(unittest.TestCase):
    def test_one_row_per_call_with_its_participants(self):
        rows, _ = _run(module.snapCalllogsN, _CSV)
        self.assertEqual([(r['Call_id'], r['Participants (listed under the call)']) for r in rows],
                         [('1001', 'user-b, user-c'), ('1002', ''), ('1003', 'user-a')])
        self.assertEqual(str(rows[0]['Call_end']), '2026-11-02 16:17:31+00:00')
        self.assertEqual(rows[0]['Connection_result'], 'SUCCESS')

    def test_participants_carry_their_times_and_call(self):
        rows, _ = _run(module.snapCallParticipants, _CSV)
        self.assertEqual([(r['Username'], r['Call ID'], r['Call Creator Username']) for r in rows],
                         [('user-b', '1001', 'user-a'), ('user-c', '1001', 'user-a'), ('user-a', '1003', 'user-d')])
        self.assertEqual(str(rows[0]['Joined Timestamp']), '2026-11-02 16:14:02+00:00')
        self.assertEqual(rows[1]['Leave Timestamp'], '')
        self.assertEqual(rows[2]['Joined Timestamp'], 'Nov 04 2026 16:14:02 PST')
        self.assertEqual(str(rows[2]['Leave Timestamp']), '2026-11-04 16:14:12+00:00')

    def test_every_file_is_read_and_named(self):
        rows, source = _run(module.snapCalllogsN, _CSV, _CSV.replace('1001', '2001'))
        self.assertEqual(len(rows), 6)
        self.assertEqual(len(source.split('\n')), 2)


if __name__ == '__main__':
    unittest.main()
