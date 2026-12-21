"""Snapchat chat_history.json: the older layout and the one with IsSender and Content (RLEAPP issue 535)."""
import json
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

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
