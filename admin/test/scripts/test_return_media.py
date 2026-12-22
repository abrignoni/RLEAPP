"""A return's records show the media of their own return, and every record file is a source.

Two returns, chats or libraries in one input can hold different files under one name. All
input here is made up.
"""
import base64
import importlib
import json
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import types
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir  # pylint: disable=wrong-import-position

JPEG = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00' + b'\x00' * 64
A, B = JPEG + b'A', JPEG + b'B'


def _chat(name):
    return f'[1/2/20, 10:00:00] Person: <attached: {name}>\n'.encode()


def _group(name, title=None):
    folder = {'messages.json': json.dumps({'messages': [{
        'creator': {'name': 'n', 'email': 'e', 'user_type': 'Human'},
        'created_date': 'Tuesday, 7 February 2023 at 17:13:43 UTC', 'text': 't',
        'attached_files': [{'original_name': name, 'export_name': name}]}]}).encode()}
    if title:
        folder['group_info.json'] = json.dumps({'name': title, 'members': []}).encode()
    return folder


def _library(name):
    return json.dumps([{'fields': {
        'filenameEnc': base64.b64encode(name.encode()).decode(),
        'originalCreationDate': 1600000000000}}]).encode()


def _tweet(name):
    return (f'**** id: 1 ****\n"created_at" : "Tue Feb 07 17:13:43 +0000 2023",\n'
            f'"full_text" : "t",\n"media_url" : "http://host/media/{name}",\n'
            '-----END PGP SIGNATURE-----\n').encode()


def _direct_message(name):
    return ('**** conversationId: 1 ****\n"text" : "t",\n"createdAt" : "2023-02-07T17:13:43Z",\n'
            f'"mediaUrls" : [\n"https://ton.host.com/dm/{name}"\n"urls" : [ ]\n').encode()


# artifact: (record file, record naming x.jpg or its content id, media file, media column)
KIK = '\t'.join
CASES = {
    'whatsappExportedchats': ('whatsappExportedchats', '_chat.txt', _chat('x.jpg'), 'x.jpg', 'Media'),
    'googleChat': ('googleChat', 'Google Chat/Groups/DM 1/messages.json',
                   _group('x.jpg')['messages.json'], 'Google Chat/Groups/DM 1/x.jpg', 'Attachment'),
    'icloudReturnsphotolibrary': ('icloudReturnsphotolibrary', 'cloudphotolibrary/Metadata.txt',
                                  _library('x.jpg'), 'cloudphotolibrary/x.jpg', 'Media'),
    'twitterTweet': ('twitterReturnsTip', '1-tweet.txt', _tweet('x.jpg'), 'x.jpg', 'Media'),
    'twitterDirectMessages': ('twitterReturnsTip', '1-direct-messages.txt', _direct_message('x.jpg'),
                              'x.jpg', 'Media'),
    'kikChatPlatformSent': (
        'kikReturns', 'logs/chat_platform_sent.txt',
        KIK(['1', 'u', 'o', 'app', 'x-id', 'ip', '1600000000000']).encode(), 'content/x-id', 'Content'),
    'kikGroupReceiveMsgPlatform': (
        'kikReturns', 'logs/group_receive_msg_platform.txt',
        KIK(['1', 'u', 'f', 'o', 'app', 'x-id', 'i', '1600000000000']).encode(), 'content/x-id', 'Content'),
    'kikGroupSendMsgPlatform': (
        'kikReturns', 'logs/group_send_msg_platform.txt',
        KIK(['1', 'u', 'f', 'o', 'app', 'x-id', 'i', '1600000000000']).encode(), 'content/x-id', 'Content'),
}


class ReturnMediaTests(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmpdir, ignore_errors=True)
        self.addCleanup(self._close)
        self.run_number = 0

    @staticmethod
    def _close():
        if lavafuncs.lava_db is not None:
            try:
                lavafuncs.lava_db.close()
            except sqlite3.ProgrammingError:
                pass
            lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        Context.clear()
        Context.set_output_params(None)

    def _run(self, artifact, files):
        """Run an artifact over files; return its rows as dicts, media as bytes, and its sources."""
        self._close()
        self.run_number += 1
        module = importlib.import_module(f'scripts.artifacts.{CASES[artifact][0]}')
        root = pathlib.Path(self.tmpdir) / str(self.run_number)
        source, report = root / 'input', root / 'report'
        folders = {'data': report / 'data', 'media': report / 'media', 'html': report / '_HTML' / 'media'}
        for folder in (source, *folders.values()):
            folder.mkdir(parents=True)
        for rel_path, content in files.items():
            path = source / rel_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)

        lavafuncs.initialize_lava(str(report), str(report), 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(
            media_folder=str(folders['media']), html_media_folder=str(folders['html']),
            data_folder=str(folders['data']), output_folder_base=str(report)))
        Context.set_module_name(CASES[artifact][0])
        Context.set_artifact_name(artifact)
        seeker = FileSeekerDir(str(source), str(folders['data']))
        Context.set_seeker(seeker)
        Context.set_files_found(sorted({
            str(hit) for pattern in module.__artifacts_v2__[artifact]['paths']
            for hit in seeker.search(pattern)}))

        headers, rows, sources = getattr(module, artifact).__wrapped__(Context)
        names = [header if isinstance(header, str) else header[0] for header in headers]
        found = []
        for row in rows:
            self.assertEqual(len(row), len(names))
            row = dict(zip(names, row))
            refs = row[CASES[artifact][4]]
            refs = refs if isinstance(refs, list) else [refs] if refs else []
            row['media bytes'] = [(report / lavafuncs.lava_db.execute(
                'SELECT extraction_path FROM _lava_media_info WHERE media_ref_id = ?',
                (ref,)).fetchone()[0]).read_bytes() for ref in refs]
            found.append(row)
        return found, sources.split('\n')

    def test_one_return_shows_its_media(self):
        for artifact, (_, record, body, media, _) in CASES.items():
            with self.subTest(artifact):
                rows, sources = self._run(artifact, {f'in/one/{record}': body, f'in/one/{media}': A})
                self.assertEqual([row['media bytes'] for row in rows], [[A]])
                self.assertEqual(len(sources), 1)

    def test_each_return_shows_its_own_media_and_is_a_source(self):
        for artifact, (_, record, body, media, _) in CASES.items():
            with self.subTest(artifact):
                rows, sources = self._run(artifact, {
                    f'in/one/{record}': body, f'in/one/{media}': A,
                    f'in/two/{record}': body, f'in/two/{media}': B})
                self.assertEqual([row['media bytes'] for row in rows], [[A], [B]])
                self.assertEqual(len(sources), 2)
                self.assertTrue(all(pathlib.Path(path).is_file() for path in sources))

    def test_a_return_without_the_file_does_not_show_another_returns(self):
        for artifact, (_, record, body, media, _) in CASES.items():
            with self.subTest(artifact):
                rows, _ = self._run(artifact, {
                    f'in/one/{record}': body, f'in/two/{record}': body, f'in/two/{media}': B})
                self.assertEqual([row['media bytes'] for row in rows], [[], [B]])

    def test_a_single_record_file_can_have_its_media_elsewhere(self):
        for artifact, (_, record, body, media, _) in CASES.items():
            if '/' in media:
                continue
            with self.subTest(artifact):
                rows, _ = self._run(artifact, {f'in/one/{record}': body, f'in/media/{media}': A})
                self.assertEqual([row['media bytes'] for row in rows], [[A]])

    def test_two_files_that_fit_show_none(self):
        for artifact, (_, record, body, media, _) in CASES.items():
            with self.subTest(artifact):
                folder, _, name = media.rpartition('/')
                base = f'in/one/{folder}/' if folder else 'in/one/'
                rows, _ = self._run(artifact, {
                    f'in/one/{record}': body, f'{base}p/{name}': A, f'{base}q/{name}': B})
                self.assertEqual([row['media bytes'] for row in rows], [[]])

    def test_only_a_record_without_an_extension_takes_any_extension(self):
        rows, _ = self._run('kikChatPlatformSent', {
            f'in/one/{CASES["kikChatPlatformSent"][1]}': CASES['kikChatPlatformSent'][2],
            'in/one/content/x-id.jpg': A})
        self.assertEqual([row['media bytes'] for row in rows], [[A]])

        rows, _ = self._run('whatsappExportedchats', {
            'in/one/_chat.txt': _chat('x.jpg'), 'in/one/x.jpg.png': A})
        self.assertEqual([row['media bytes'] for row in rows], [[]])

    def test_a_name_with_an_extension_takes_only_that_name(self):
        rows, _ = self._run('twitterDirectMessages', {
            'in/one/1-direct-messages.txt': _direct_message('x.jpg'), 'in/one/x.jpg.png': A})
        self.assertEqual([row['media bytes'] for row in rows], [[]])

    def test_the_own_return_wins_over_an_exact_name_elsewhere(self):
        _, record, body, media, _ = CASES['kikChatPlatformSent']
        rows, _ = self._run('kikChatPlatformSent', {
            f'in/one/{record}': body, f'in/one/{media}.jpg': A, f'in/two/{media}': B})
        self.assertEqual([row['media bytes'] for row in rows], [[A]])

    def test_the_row_names_its_chat_group_or_library(self):
        rows, _ = self._run('whatsappExportedchats', {
            'in/Chat one/_chat.txt': _chat('x.jpg'), 'in/Chat two/_chat.txt': b'loose text\n'})
        self.assertEqual([row['Chat Folder'].replace('\\', '/') for row in rows],
                         ['in/Chat one', 'in/Chat two'])

        rows, _ = self._run('icloudReturnsphotolibrary', {
            f'in/{name}/cloudphotolibrary/Metadata.txt': _library('x.jpg') for name in ('one', 'two')})
        self.assertEqual([row['Library Folder'] for row in rows], ['in/one', 'in/two'])

        files = {}
        for folder, title in (('DM 1', None), ('Space 2', 'Title')):
            files.update({f'in/Google Chat/Groups/{folder}/{name}': body
                          for name, body in _group('x.jpg', title).items()})
        rows, _ = self._run('googleChat', files)
        self.assertEqual([(row['Group Folder'], row['Group Name']) for row in rows],
                         [('DM 1', ''), ('Space 2', 'Title')])


if __name__ == '__main__':
    unittest.main()
