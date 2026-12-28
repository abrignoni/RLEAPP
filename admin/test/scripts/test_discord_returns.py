"""Discord return messages: columns by name, attachments by ID, one return at a time.

Every value is made up. The message and attachment layouts are the ones reported in issue
837, and user.json is from PR 587.
"""
import csv
import json
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import discord_returns  # pylint: disable=wrong-import-position
from scripts.artifacts import discordReturnsdms, discordReturnsserver  # pylint: disable=wrong-import-position

HEADER = ('Channel ID', 'ID', 'Author ID', 'Timestamp', 'Username', 'Contents', 'Attachments',
          'Reactions', 'Type', 'Mentions')
CHANNEL, OWNER, OTHER = '1' * 18, '2' * 18, '5' * 18
ADDRESS = 'https://cdn.discordapp.com/attachments/{}/{}/{}?ex=a&is=b&hm=c'


class DiscordReturns(unittest.TestCase):
    """Returns written to a temporary folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def write(self, path, data):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def write_csv(self, path, rows, header=HEADER):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='') as out:
            csv.writer(out).writerows([header, *rows])

    def run_on(self, module=discordReturnsdms, name='discordReturnsdms'):
        files = [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]
        context = SimpleNamespace(
            get_files_found=lambda: files, get_seeker=lambda: None,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(discord_returns, 'check_in_media',
                               lambda path, name: pathlib.Path(path).read_bytes()):
            headers, rows, _ = getattr(module, name).__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    @staticmethod
    def row(message, author, attachments='', contents='text'):
        return (CHANNEL, message, author, '2025-12-01T17:38:01+00:00', 'name', contents, attachments,
                '', '0', '')

    def test_file_in_an_author_folder(self):
        self.write_csv(f'r/messages/dms/{CHANNEL}.csv',
                       [self.row('3' * 18, OWNER, ADDRESS.format(CHANNEL, '4' * 18, 'photo.jpg'))])
        self.write(f'r/attachments/{CHANNEL}/{OWNER}/{CHANNEL}_{"3" * 18}_{"4" * 18}_20251201_173801.jpg', b'new')
        row = self.run_on()[0]
        self.assertEqual(row['Media'], [b'new'])
        self.assertEqual((row['Channel ID'], row['ID'], row['Author ID']), (CHANNEL, '3' * 18, OWNER))
        self.assertEqual(row['Timestamp'].isoformat(), '2025-12-01T17:38:01+00:00')

    def test_file_named_by_attachment_id_first(self):
        self.write_csv('r/messages/dms/a.csv',
                       [self.row('3' * 18, OWNER, '\n'.join(ADDRESS.format(CHANNEL, number * 18, 'x.jpg')
                                                            for number in '467'))])
        self.write(f'r/attachments/{CHANNEL}/{"4" * 18}_20251201_173801.jpg', b'one')
        self.write(f'r/attachments/{CHANNEL}/{"6" * 18}.jpg', b'two')
        self.assertEqual(self.run_on()[0]['Media'], [b'one', b'two'])

    def test_two_returns_keep_their_own_files_and_accounts(self):
        for name, owner, inner in (('one', OWNER, ''), ('two', OTHER, 'content/')):
            self.write_csv(f'{name}/{inner}messages/dms/a.csv',
                           [self.row('3' * 18, OWNER, ADDRESS.format(CHANNEL, '4' * 18, 'x.jpg'))])
            self.write(f'{name}/attachments/{CHANNEL}/{OWNER}/{CHANNEL}_{"3" * 18}_{"4" * 18}_x.jpg', name.encode())
            self.write(f'{name}/content/user_metadata/user.json', json.dumps({'id': owner}).encode())
        self.assertEqual([(row['Direction'], row['Account ID'], row['Media']) for row in self.run_on()],
                         [('Sent', OWNER, [b'one']), ('Received', OTHER, [b'two'])])

    def test_attachment_without_a_file_stays_on_the_row(self):
        address = ADDRESS.format(CHANNEL, '4' * 18, 'x.jpg')
        self.write_csv('r/messages/dms/a.csv', [self.row('3' * 18, OWNER, address)])
        row = self.run_on()[0]
        self.assertEqual((row['Media'], row['Attachments'], row['Direction']), ([], address, ''))

    def test_number_account_id_and_damaged_account_file(self):
        self.write_csv('r/messages/dms/a.csv', [self.row('3' * 18, OWNER), self.row('4' * 18, OTHER)])
        self.write('r/user_metadata/user.json', json.dumps({'id': int(OWNER)}).encode())
        self.assertEqual([row['Direction'] for row in self.run_on()], ['Sent', 'Received'])
        self.write('r/user_metadata/user.json', b'{"id": ')
        with mock.patch.object(discord_returns, 'logfunc') as log:
            self.assertEqual([row['Direction'] for row in self.run_on()], ['', ''])
        log.assert_called_once()

    def test_columns_by_name_then_by_position(self):
        self.write_csv('r/messages/servers/a.csv', [self.row('3' * 18, OWNER)])
        row = self.run_on(discordReturnsserver, 'discordReturnsserver')[0]
        self.assertEqual((row['Channel ID'], row['ID']), (CHANNEL, '3' * 18))
        self.write_csv('r/messages/servers/a.csv', [self.row('3' * 18, OWNER)], ('a', 'b', 'c', 'd', 'e', 'f', 'g'))
        row = self.run_on(discordReturnsserver, 'discordReturnsserver')[0]
        self.assertEqual((row['ID'], row['Channel ID']), (CHANNEL, '3' * 18))


if __name__ == '__main__':
    unittest.main()
