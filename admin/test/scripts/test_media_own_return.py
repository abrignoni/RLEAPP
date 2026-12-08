"""A return's record shows the media of its own return, when one input holds two returns.

Covers modules that find a record's media by file name across every found file:
Google Profile, Apple Notes (iCloud), Kik chat media, Twitter tweets and Synchronoss
MMS media. Each case writes the same made-up return into folders A and B, with media of
the same name but different bytes. All input here is made up.
"""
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
LCID = 'SYNTH001LCIDHASH'


def _google(root):
    return {f'{root}/Takeout/Profile/Profile.json': json.dumps(
                {'name': {'formattedName': 'n'}, 'displayName': 'd'}).encode(),
            f'{root}/Takeout/Profile/ProfilePhoto.jpg': None}


def _notes(root):
    return {f'{root}/Notes/Metadata.txt': json.dumps(
                [{'recordName': 'rec1', 'created': {'timestamp': 1600000000000}}]).encode(),
            f'{root}/Notes/rec1/attachment.jpg': None}


def _kik(root):
    header = 'id,filename,sender_id,receiver_id,sent_at,sent_at_ts,app_name,message\n'
    return {f'{root}/package/content/data-media.csv':
                (header + '1,f1.jpg,s,r,2020-09-13 12:26:40 UTC,1600000000000,app,m\n').encode(),
            f'{root}/package/content/medias/f1.jpg': None}


def _tweets(root):
    tweet = {'tweet': {'created_at': 'Sun Sep 13 12:26:40 +0000 2020', 'id_str': '123',
                       'id': '123', 'full_text': 't', 'edit_info': {'initial': {}},
                       'retweeted': False, 'entities': {}}}
    return {f'{root}/account-tweets.txt': ('header\n\n' + json.dumps([tweet])).encode(),
            f'{root}/account_tweets_media/123-abc.jpg': None}


def _synchronoss(root):
    csv_text = ('Date,Type,Direction,Attachments,Body,Sender,Recipients,Message ID\n'
                '2025-12-01T00:00:00.000Z,mms,in,smil;image000000.jpg,,+12085551111,'
                '+12085550000,m1\n')
    return {f'{root}/{LCID}/messages/20251201.csv': csv_text.encode(),
            f'{root}/{LCID}/messages/attachments/mms/in/2025-12-01/image000000.jpg': None}


# artifact: (module, fixture, media column, column naming the row's return file)
CASES = {
    'googleProfile': ('googleProfile', _google, 'Profile Pic', 'Source File'),
    'iNotes': ('iNotes', _notes, 'Attachments', 'Source'),
    'kik_chat_media': ('kik', _kik, 'Media', 'Source File'),
    'tweets': ('twitterReturns', _tweets, 'Image', 'File Source'),
    'synchronoss_mms_received': ('synchronoss', _synchronoss, 'Media', 'Source File'),
}


class MediaOwnReturnTests(unittest.TestCase):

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

    def _run(self, artifact, roots, media_in=None, records_in=None, extra=None):
        """Return sorted (row's return folder, [media bytes]) for each output row."""
        module_name, fixture, media_column, source_column = CASES.get(
            artifact, CASES['synchronoss_mms_received'])
        if artifact not in CASES:
            media_column, source_column = 'Media', 'Source File'
        files = {}
        for root in roots:
            for rel_path, content in fixture(root).items():
                if content is not None:
                    if root in (records_in or roots):
                        files[rel_path] = content
                elif root in (media_in or roots):
                    files[rel_path] = JPEG + root.encode()

        files.update(extra or {})
        self._close()
        self.run_number += 1
        base = pathlib.Path(self.tmpdir) / str(self.run_number)
        source = base / 'input'
        report = base / 'report'
        data_folder = report / 'data'
        media_folder = report / 'media'
        html_media = report / '_HTML' / 'media'
        for folder in (source, data_folder, media_folder, html_media):
            folder.mkdir(parents=True)
        for rel_path, content in files.items():
            path = source / rel_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)

        module = importlib.import_module(f'scripts.artifacts.{module_name}')
        lavafuncs.initialize_lava(str(report), str(report), 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(
            media_folder=str(media_folder), html_media_folder=str(html_media),
            data_folder=str(data_folder), output_folder_base=str(report)))
        Context.set_module_name(module_name)
        Context.set_artifact_name(artifact)
        seeker = FileSeekerDir(str(source), str(data_folder))
        Context.set_seeker(seeker)
        patterns = module.__artifacts_v2__[artifact]['paths']
        patterns = (patterns,) if isinstance(patterns, str) else patterns
        found = []
        for pattern in patterns:
            for hit in seeker.search(pattern):
                if str(hit) not in found:
                    found.append(str(hit))
        Context.set_files_found(found)

        headers, rows, _ = getattr(module, artifact).__wrapped__(Context)

        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        result = []
        for row in rows:
            refs = row[names.index(media_column)] or []
            refs = refs if isinstance(refs, list) else [refs]
            content = []
            for ref in refs:
                extraction_path = lavafuncs.lava_db.execute(
                    'SELECT extraction_path FROM _lava_media_info WHERE media_ref_id = ?',
                    (ref,)).fetchone()[0]
                content.append((report / extraction_path).read_bytes())
            result.append((str(row[names.index(source_column)]).split('/')[0], content))
        return sorted(result)

    def test_each_row_shows_the_media_of_its_own_return(self):
        for artifact in CASES:
            with self.subTest(artifact=artifact):
                self.assertEqual(self._run(artifact, ('A', 'B')),
                                 [('A', [JPEG + b'A']), ('B', [JPEG + b'B'])])

    def test_another_returns_media_is_not_borrowed(self):
        for artifact in CASES:
            with self.subTest(artifact=artifact):
                rows = self._run(artifact, ('A', 'B'), media_in=('A',))
                self.assertIn(('A', [JPEG + b'A']), rows)
                self.assertNotIn(JPEG + b'A', [m for tag, media in rows if tag != 'A'
                                               for m in media])

    def test_one_return_still_shows_its_media(self):
        for artifact in CASES:
            with self.subTest(artifact=artifact):
                self.assertEqual(self._run(artifact, ('A',)), [('A', [JPEG + b'A'])])


    def test_a_return_with_media_only_lends_none(self):
        for artifact in CASES:
            with self.subTest(artifact=artifact):
                rows = self._run(artifact, ('A', 'B'), media_in=('B',), records_in=('A',))
                self.assertNotIn(JPEG + b'B', [m for _, media in rows for m in media])

    def test_its_own_file_wins_over_one_in_a_media_only_return(self):
        for artifact in CASES:
            with self.subTest(artifact=artifact):
                rows = self._run(artifact, ('A', 'B'), records_in=('A',))
                self.assertEqual([m for _, media in rows for m in media], [JPEG + b'A'])

    def test_a_header_only_csv_still_marks_its_return(self):
        header_only = {f'B/{LCID}/messages/20251201.csv':
                       b'Date,Type,Direction,Attachments,Body,Sender,Recipients,Message ID\n'}
        rows = self._run('synchronoss_mms_received', ('A', 'B'), media_in=('B',),
                         records_in=('A',), extra=header_only)
        self.assertNotIn(JPEG + b'B', [m for _, media in rows for m in media])

    def test_media_not_linked_to_its_return_is_listed_as_unlinked(self):
        rows = self._run('synchronoss_mms_unlinked', ('A', 'B'), media_in=('B',),
                         records_in=('A',))
        self.assertEqual([m for _, media in rows for m in media], [JPEG + b'B'])

    def test_a_txt_file_in_a_media_folder_does_not_take_the_media(self):
        stray = {'A/account_tweets_media/readme.txt': b'x'}
        rows = self._run('tweets', ('A',), extra=stray)
        self.assertEqual(rows, [('A', [JPEG + b'A'])])

    def test_a_folder_named_in_above_the_return_does_not_change_the_date(self):
        # The input sits under a folder named "in"; the date folder is still read.
        other_day = {f'in/A/{LCID}/messages/attachments/mms/in/2025-12-02/image000000.jpg':
                     JPEG + b'other day'}
        rows = self._run('synchronoss_mms_received', ('in/A',), extra=other_day)
        self.assertEqual([m for _, media in rows for m in media], [JPEG + b'in/A'])


    def test_windows_long_paths_resolve_to_their_own_return(self):
        # pylint: disable=protected-access
        # On Windows the seeker keys files by their \\?\ path. The CSV and the media
        # must be looked up the same way, or no MMS file is linked.
        from scripts.artifacts import synchronoss  # pylint: disable=import-outside-toplevel,protected-access
        prefix = '\\\\?\\'
        evidence = {
            'A/L/messages/20251201.csv', 'A/L/messages/attachments/mms/in/2025-12-01/i.jpg',
            'B/L/messages/20251201.csv', 'B/L/messages/attachments/mms/in/2025-12-01/i.jpg'}
        staged = {prefix + 'C:/out/data/' + path: path for path in evidence}
        Context.clear()
        Context.set_seeker(types.SimpleNamespace(file_infos={
            raw: types.SimpleNamespace(source_path=path) for raw, path in staged.items()}))
        Context.set_files_found(sorted(staged))
        folders = synchronoss._mms_record_folders(Context)
        media = [raw for raw, path in staged.items() if path.endswith('.jpg')]
        name_paths, _ = synchronoss._index_mms_media(media)
        for root in ('A', 'B'):
            csv_raw = next(raw for raw, path in staged.items()
                           if path == f'{root}/L/messages/20251201.csv')
            found, _ = synchronoss._resolve_mms_token(
                folders, name_paths, 'i.jpg', csv_raw, '2025-12-01')
            self.assertEqual(staged.get(found), f'{root}/L/messages/attachments/mms/in/2025-12-01/i.jpg')


if __name__ == '__main__':
    unittest.main()
