"""A record shows the media of its own export when two exports share a file name.

These three modules look media up by a file name, or by a path taken as relative to the
record file. Two exports in one input can hold that same name, so the file has to be looked
for beside the record file first. All input here is made up.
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

CHAT = 'Google Chat/Groups/DM 1/'
LIBRARY = 'return/cloudphotolibrary/'

# artifact: (record file, record bytes, media beside it, media elsewhere, media column)
CASES = {
    'googleChat': (
        CHAT + 'messages.json',
        json.dumps({'messages': [{
            'creator': {'name': 'n'}, 'created_date': 'Tuesday, 7 February 2021 at 17:13:43 UTC',
            'attached_files': [{'export_name': 'File-image.jpg'}]}]}).encode(),
        CHAT + 'File-image.jpg', 'Google Chat/Groups/DM 1 part/File-image.jpg', 'Attachment'),
    'get_fb_messages': (
        'messenger/thread_1.json',
        json.dumps({'participants': ['n', 'o'], 'threadName': 't', 'messages': [{
            'senderName': 'o', 'timestamp': 1600000000000,
            'media': [{'uri': './media/one.jpg'}]}]}).encode(),
        'messenger/media/one.jpg', 'loose/media/one.jpg', 'Attachment File'),
    'icloudReturnsphotolibrary': (
        LIBRARY + 'Metadata.txt',
        json.dumps([{'fields': {'filenameEnc': base64.b64encode(b'IMG_0001.JPG').decode(),
                                'originalCreationDate': 1600000000000}}]).encode(),
        LIBRARY + 'IMG_0001.JPG', 'loose/cloudphotolibrary/IMG_0001.JPG', 'Media'),
}


class MediaPerExportTests(unittest.TestCase):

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
        """Write files into an input folder and return the media bytes of each row, in order."""
        self._close()
        self.run_number += 1
        root = pathlib.Path(self.tmpdir) / str(self.run_number)
        source = root / 'input'
        report = root / 'report'
        data_folder = report / 'data'
        media_folder = report / 'media'
        html_media = report / '_HTML' / 'media'
        for folder in (source, data_folder, media_folder, html_media):
            folder.mkdir(parents=True)
        for rel_path, content in files.items():
            path = source / rel_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)

        module_name = {'get_fb_messages': 'facebookE2EMessages'}.get(artifact, artifact)
        module = importlib.import_module(f'scripts.artifacts.{module_name}')
        function = getattr(module, artifact)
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
        Context.set_files_found(sorted(
            {str(hit) for pattern in patterns for hit in seeker.search(pattern)}))

        headers, rows, _ = function.__wrapped__(Context)

        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        column = names.index(CASES[artifact][4])
        found = []
        for row in rows:
            refs = row[column] or []
            refs = refs if isinstance(refs, list) else [refs]
            content = []
            for ref in refs:
                extraction_path = lavafuncs.lava_db.execute(
                    'SELECT extraction_path FROM _lava_media_info WHERE media_ref_id = ?',
                    (ref,)).fetchone()[0]
                content.append((report / extraction_path).read_bytes())
            found.append(content)
        return found

    def test_each_record_shows_the_media_of_its_own_export(self):
        for artifact, (record_file, record, beside, _, _) in CASES.items():
            with self.subTest(artifact=artifact):
                found = self._run(artifact, {
                    f'A/{record_file}': record, f'A/{beside}': JPEG + b'A',
                    f'B/{record_file}': record, f'B/{beside}': JPEG + b'B'})

                self.assertEqual(found, [[JPEG + b'A'], [JPEG + b'B']])

    def test_another_exports_media_is_not_borrowed(self):
        for artifact, (record_file, record, beside, _, _) in CASES.items():
            with self.subTest(artifact=artifact):
                found = self._run(artifact, {
                    f'A/{record_file}': record, f'A/{beside}': JPEG + b'A',
                    f'B/{record_file}': record})

                self.assertEqual(found, [[JPEG + b'A'], []])

    def test_media_in_a_folder_with_no_record_file_is_still_found(self):
        for artifact, (record_file, record, _, elsewhere, _) in CASES.items():
            with self.subTest(artifact=artifact):
                found = self._run(artifact, {
                    f'A/{record_file}': record, f'A/{elsewhere}': JPEG + b'loose'})

                self.assertEqual(found, [[JPEG + b'loose']])

    def test_a_file_under_another_record_folder_is_not_taken(self):
        for artifact in ('googleChat', 'icloudReturnsphotolibrary'):
            record_file, record, beside, _, _ = CASES[artifact]
            with self.subTest(artifact=artifact):
                other = pathlib.PurePosixPath(beside).parent / 'sub' / pathlib.PurePosixPath(beside).name
                found = self._run(artifact, {
                    f'A/{record_file}': record,
                    f'B/{record_file}': record, f'B/{other}': JPEG + b'B'})

                self.assertEqual(found, [[], []])

    def test_an_export_inside_another_does_not_take_the_outer_media(self):
        record_file, record, beside, _, _ = CASES['get_fb_messages']
        found = self._run('get_fb_messages', {
            f'A/{record_file}': record, f'A/{beside}': JPEG + b'A',
            f'A/messenger/B/{record_file}': record})

        # Rows follow the sorted record paths, and the inner thread sorts first.
        self.assertEqual(found, [[], [JPEG + b'A']])

    def test_a_uri_cannot_climb_into_an_outer_export(self):
        record_file, record, beside, _, _ = CASES['get_fb_messages']
        climbing = json.dumps({'participants': ['n', 'o'], 'threadName': 't', 'messages': [{
            'senderName': 'o', 'timestamp': 1600000000000,
            'media': [{'uri': '../../media/one.jpg'}]}]}).encode()
        found = self._run('get_fb_messages', {
            f'A/{record_file}': record, f'A/{beside}': JPEG + b'A',
            f'A/messenger/B/{record_file}': climbing})

        # Rows follow the sorted record paths, and the inner thread sorts first.
        self.assertEqual(found, [[], [JPEG + b'A']])

    def test_a_uri_that_climbs_to_a_parent_folder_is_found(self):
        thread = json.dumps({'participants': ['n', 'o'], 'threadName': 't', 'messages': [{
            'senderName': 'o', 'timestamp': 1600000000000,
            'media': [{'uri': '../media/one.jpg'}]}]}).encode()
        for tag in ('A', 'AB'):
            with self.subTest(exports=tag):
                files = {}
                for export in tag:
                    files[f'{export}/messenger/threads/thread_1.json'] = thread
                    files[f'{export}/messenger/media/one.jpg'] = JPEG + export.encode()

                found = self._run('get_fb_messages', files)

                self.assertEqual(found, [[JPEG + export.encode()] for export in tag])

    def test_two_possible_files_elsewhere_show_nothing(self):
        for artifact, (record_file, record, _, elsewhere, _) in CASES.items():
            with self.subTest(artifact=artifact):
                found = self._run(artifact, {
                    f'A/{record_file}': record,
                    f'A/{elsewhere}': JPEG + b'one', f'B/{elsewhere}': JPEG + b'two'})

                self.assertEqual(found, [[]])


if __name__ == '__main__':
    unittest.main()
