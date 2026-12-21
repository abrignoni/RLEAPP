"""Snapchat chat_history.json: the older layout and the one with IsSender and Content (RLEAPP issue 535)."""
import json
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import snapChathistory as module  # pylint: disable=wrong-import-position


def _new(sender, is_sender, content, title=None):
    return {'From': sender, 'Media Type': 'TEXT', 'Created': '2026-06-19 08:55:01 UTC', 'Content': content,
            'Conversation Title': title, 'IsSender': is_sender, 'Created(microseconds)': 1781859301378,
            'IsSaved': False, 'Media IDs': ''}


def _run(data):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / 'chat_history.json'
        path.write_text(json.dumps(data), encoding='utf-8')
        context = SimpleNamespace(get_files_found=lambda: [str(path)], get_relative_path=lambda p: p)
        headers, rows, _ = module.snapChathistory.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    assert all(len(row) == len(names) for row in rows)
    return names, [dict(zip(names, row)) for row in rows]


def _run_media(function, exports):
    """exports: {folder: (chat_history data, [chat_media file names])}; a check-in returns export/name."""
    with tempfile.TemporaryDirectory() as tmp:
        found = []
        for folder, (data, names) in exports.items():
            root = pathlib.Path(tmp) / folder
            (root / 'json').mkdir(parents=True)
            (root / 'chat_media').mkdir()
            (root / 'json' / 'chat_history.json').write_text(json.dumps(data), encoding='utf-8')
            for name in names:
                (root / 'chat_media' / name).write_bytes(b'x')
            found += [str(p) for p in root.rglob('*')]
        context = SimpleNamespace(get_files_found=lambda: found, get_relative_path=lambda p: p)
        with mock.patch.object(module, 'check_in_media', lambda path, name: f'{pathlib.Path(path).parents[1].name}/{name}'):
            headers, rows, _ = function.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    assert all(len(row) == len(names) for row in rows)
    return [dict(zip(names, row)) for row in rows]


def _with_ids(ids):
    return dict(_new('friend-a', False, ''), **{'Media IDs': ids})


class SnapChatMediaTest(unittest.TestCase):
    TWO = {'one': ({'friend-a': [_with_ids('b~A_1 | b~B'), _with_ids('b~C'), _with_ids('b~gone')]},
                   ['2026-06-19_b~A_1.jpeg', '2026-06-19_b~B.mp4', '2026-06-20_media~D.mp4']),
           'two': ({'friend-b': [_with_ids('b~B')]}, ['2026-06-19_b~B.mp4', '2026-06-19_b~C.png'])}

    def test_media_is_on_the_message_that_names_it(self):
        rows = _run_media(module.snapChathistory, self.TWO)
        self.assertEqual([r['Media'] for r in rows],
                         [['one/2026-06-19_b~A_1.jpeg', 'one/2026-06-19_b~B.mp4'], 'two/2026-06-19_b~C.png', '',
                          'two/2026-06-19_b~B.mp4'])

    def test_every_file_has_a_row_and_its_own_exports_message(self):
        rows = _run_media(module.snapChatMedia, self.TWO)
        self.assertEqual([(r['Date (from file name)'], r['Media'], r['Conversation'], r['Direction']) for r in rows],
                         [('2026-06-19', 'one/2026-06-19_b~A_1.jpeg', 'friend-a', 'Received'),
                          ('2026-06-19', 'one/2026-06-19_b~B.mp4', 'friend-a', 'Received'),
                          ('2026-06-20', 'one/2026-06-20_media~D.mp4', '', ''),
                          ('2026-06-19', 'two/2026-06-19_b~B.mp4', 'friend-b', 'Received'),
                          ('2026-06-19', 'two/2026-06-19_b~C.png', 'friend-a', 'Received')])


class SnapChatHistoryTest(unittest.TestCase):
    def test_newer_layout(self):
        _, rows = _run({'friend-a': [_new('owner', True, 'one'), _new('friend-a', False, 'two')],
                        'group-id': [_new('friend-b', False, 'three', 'A group'), _new('owner', True, None, 'A group')]})
        self.assertEqual([(r['Direction'], r['Conversation'], r['Other Party'], r['Text']) for r in rows],
                         [('Sent', 'friend-a', 'friend-a', 'one'), ('Received', 'friend-a', 'friend-a', 'two'),
                          ('Received', 'group-id', 'friend-b', 'three'), ('Sent', 'group-id', 'group-id', '')])
        self.assertEqual(str(rows[0]['Timestamp']), '2026-06-19 08:55:01+00:00')
        self.assertEqual((rows[0]['Directionality'], rows[0]['Message Type'], rows[0]['Saved (IsSaved)']),
                         ('From: owner', '', 'No'))
        self.assertEqual(rows[2]['Conversation Title'], 'A group')

    def test_older_layout_is_read_as_before(self):
        _, rows = _run({'Received Saved Chat History': [{'From': 'friend-a', 'Media Type': 'TEXT',
                                                         'Created': '2021-08-19 12:00:00 UTC', 'Text': 'one'}],
                        'Sent Saved Chat History': [{'To': 'friend-a', 'Media Type': 'TEXT',
                                                     'Created': '2021-08-19 12:00:01 UTC', 'Text': 'two'}]})
        self.assertEqual([(r['Direction'], r['Conversation'], r['Other Party'], r['Text'], r['Directionality'],
                           r['Message Type']) for r in rows],
                         [('Received', 'friend-a', 'friend-a', 'one', 'From: friend-a', 'Received Saved Chat History'),
                          ('Sent', 'friend-a', 'friend-a', 'two', 'To: friend-a', 'Sent Saved Chat History')])

    def test_the_conversation_view_names_real_columns(self):
        names, _ = _run({})
        view = module.__artifacts_v2__['snapChathistory']['data_views']['conversation']
        for key, value in view.items():
            if key.endswith('Column'):
                self.assertIn(value, names)


if __name__ == '__main__':
    unittest.main()
