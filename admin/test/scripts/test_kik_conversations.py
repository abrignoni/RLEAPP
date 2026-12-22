"""Group the text and media of a Kik return by parent_id, one return package at a time.

Every value is made up. The column names are the ones scripts/artifacts/kik.py documents.
"""
import csv
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import kik  # pylint: disable=wrong-import-position

COLUMNS = ('id', 'content_id', 'filename', 'message', 'sender_id', 'receiver_id', 'ip', 'port',
           'parent_id', 'sent_at', 'sent_at_ts', 'app_name')


def write_csv(path, columns, rows):
    """A CSV with the columns, each row given as a dictionary."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, columns, restval='')
        writer.writeheader()
        writer.writerows(rows)


def message(number, parent, at, **more):
    """One row, sent the given number of milliseconds into 2024."""
    return {'id': str(number), 'parent_id': parent, 'sender_id': 'a', 'receiver_id': 'same',
            'sent_at': '2024-01-01 00:00:00', 'sent_at_ts': str(1704067200000 + at), **more}


class KikConversations(unittest.TestCase):
    """Returns written to a temporary folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        self.sources = []

    def write_return(self, name, picture):
        """A direct chat, a group chat with a picture, and a message with no parent_id."""
        package = self.root / name / 'package'
        write_csv(package / 'content' / 'data-text.csv', COLUMNS, [
            message(2, 'direct', 20, message='second'), message(1, 'direct', 10, message='first'),
            message(3, 'group', 30, message='hello'), message(5, ' ', 50, message='alone')])
        write_csv(package / 'content' / 'data-media.csv', COLUMNS, [
            message(4, 'group', 40, filename='pic.jpg'), message(6, 'group', 60, filename='gone.jpg')])
        write_csv(package / 'group-legend-x_1.csv', ('gid', 'name'),
                  [{'gid': 'group', 'name': f'Group of {name}'}])
        (package / 'content' / 'medias').mkdir()
        (package / 'content' / 'medias' / 'pic.jpg').write_bytes(picture)

    def run_on(self, artifact):
        """The rows as dictionaries, a media cell given as the bytes of its file."""
        files = [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]
        context = SimpleNamespace(
            get_files_found=lambda: files,
            get_relative_path=lambda path: str(pathlib.Path(path).relative_to(self.root)))
        with mock.patch.object(kik, 'check_in_media',
                               lambda path, name: pathlib.Path(path).read_bytes()):
            headers, rows, sources = artifact.__wrapped__(context)
        self.sources = [pathlib.Path(path).name for path in sources.split('\n')]
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_one_return(self):
        self.write_return('one', b'1')
        rows = self.run_on(kik.kik_conversations)
        self.assertEqual([(row['ID'], row['Conversation'], row['Conversation Label'], row['Media'])
                          for row in rows],
                         [('1', 'direct', 'direct', ''), ('2', 'direct', 'direct', ''),
                          ('3', 'group', 'Group of one (group)', ''),
                          ('4', 'group', 'Group of one (group)', b'1'),
                          ('5', '', '(no Parent ID)', ''),
                          ('6', 'group', 'Group of one (group)', '')])
        self.assertEqual(rows[5]['Media Filename'], 'gone.jpg')
        self.assertEqual(sorted(self.sources),
                         ['data-media.csv', 'data-text.csv', 'group-legend-x_1.csv'])
        self.assertEqual(rows[0]['Sent At'].isoformat(), '2024-01-01T00:00:00.010000+00:00')

    def test_two_returns_are_kept_apart(self):
        self.write_return('one', b'1')
        self.write_return('two', b'2')
        rows = self.run_on(kik.kik_conversations)
        self.assertEqual(len(rows), 12)
        self.assertEqual({row['Conversation'] for row in rows},
                         {'', 'one/package: direct', 'one/package: group', 'two/package: direct', 'two/package: group'})
        self.assertEqual([row['Source'] for row in rows if not row['Conversation']],
                         ['one/package: data-text.csv', 'two/package: data-text.csv'])
        self.assertEqual({(row['Conversation Label'], row['Media']) for row in rows if row['Media']},
                         {('Group of one (one/package: group)', b'1'), ('Group of two (two/package: group)', b'2')})

    def test_a_return_at_the_top_is_kept_apart_from_one_in_a_folder_named_package(self):
        self.write_return('.', b'1')
        self.write_return('package', b'2')
        self.assertEqual({row['Conversation'] for row in self.run_on(kik.kik_conversations)},
                         {'', 'package: direct', 'package: group',
                          'package/package: direct', 'package/package: group'})

    def test_the_media_table_reads_every_return(self):
        self.write_return('one', b'1')
        self.write_return('two', b'2')
        rows = self.run_on(kik.kik_chat_media)
        self.assertEqual([row['Media'] for row in rows], [b'1', '', b'2', ''])

    def test_a_media_file_with_other_columns_does_not_drop_the_rest(self):
        self.write_return('one', b'1')
        write_csv(self.root / 'two' / 'package' / 'content' / 'data-media.csv', ('odd',), [{'odd': 'x'}])
        self.assertEqual([row['Media'] for row in self.run_on(kik.kik_chat_media)], [b'1', ''])
        (self.root / 'one' / 'package' / 'content' / 'data-media.csv').unlink()
        self.assertEqual(self.run_on(kik.kik_chat_media), [{'odd': 'x'}])


if __name__ == '__main__':
    unittest.main()
