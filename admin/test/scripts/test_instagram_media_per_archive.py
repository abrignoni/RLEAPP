"""An Instagram record shows the media of its own archive.

Two archives in one input can hold media at the same relative path. Each record names its
media by that relative path, so the file has to be looked for under the folders above the
record's own JSON file. All input here is made up.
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
TIME = 1600000000

STORY = 'media/stories/202001/one.jpg'
POST = 'media/posts/202001/one.jpg'
PHOTO = 'media/other/one.jpg'
INBOX = 'messages/inbox/thread_1/photos/one.jpg'
REQUEST = 'messages/message_requests/thread_1/photos/one.jpg'


def _message(uri):
    return {'participants': [{'name': 'a'}], 'messages': [
        {'sender_name': 'a', 'timestamp_ms': TIME * 1000, 'photos': [{'uri': uri}]}]}


# artifact: (record file, record data, media path the record names, media column)
CASES = {
    'instagramStories': (
        'content/stories.json',
        {'ig_stories': [{'title': 't', 'creation_timestamp': TIME, 'uri': STORY}]},
        STORY, 'Media'),
    'instagramPosts': (
        'content/posts_1.json',
        [{'media': [{'title': 't', 'creation_timestamp': TIME, 'uri': POST}]}],
        POST, 'Content'),
    'instagramPersinfo': (
        'personal_information/personal_information.json',
        {'profile_user': [{'media_map_data': {'Profile Photo': {
            'uri': PHOTO, 'title': 't', 'creation_timestamp': TIME}}}]},
        PHOTO, 'Media'),
    'instagramMessages': (
        'messages/inbox/thread_1/message_1.json', _message(INBOX), INBOX, 'Media'),
    'instagramMessageReq': (
        'messages/message_requests/thread_1/message_1.json', _message(REQUEST),
        REQUEST, 'Media'),
}


class InstagramMediaPerArchiveTests(unittest.TestCase):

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
        """Write files into an input folder and return {Source File: media bytes per row}."""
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

        module = importlib.import_module(f'scripts.artifacts.{artifact}')
        function = getattr(module, artifact)
        lavafuncs.initialize_lava(str(report), str(report), 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(
            media_folder=str(media_folder), html_media_folder=str(html_media),
            data_folder=str(data_folder), output_folder_base=str(report)))
        Context.set_module_name(artifact)
        Context.set_artifact_name(artifact)
        seeker = FileSeekerDir(str(source), str(data_folder))
        Context.set_seeker(seeker)
        patterns = module.__artifacts_v2__[artifact]['paths']
        patterns = (patterns,) if isinstance(patterns, str) else patterns
        Context.set_files_found(sorted(
            {str(hit) for pattern in patterns for hit in seeker.search(pattern)}))

        headers, rows, _ = function.__wrapped__(Context)

        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        column = names.index(CASES[artifact][3])
        self.assertIn('Source File', names)
        found = {}
        for row in rows:
            refs = row[column] or []
            refs = refs if isinstance(refs, list) else [refs]
            content = []
            for ref in refs:
                extraction_path = lavafuncs.lava_db.execute(
                    'SELECT extraction_path FROM _lava_media_info WHERE media_ref_id = ?',
                    (ref,)).fetchone()[0]
                self.assertEqual(pathlib.Path(extraction_path).suffix, '.jpg')
                content.append((report / extraction_path).read_bytes())
            found[row[names.index('Source File')]] = content
        return found

    @staticmethod
    def _record(artifact):
        record_file, data, _, _ = CASES[artifact]
        return record_file, json.dumps(data).encode()

    def test_each_record_shows_the_media_of_its_own_archive(self):
        for artifact, (_, _, uri, _) in CASES.items():
            record_file, record = self._record(artifact)
            for prefix in ('', 'your_instagram_activity/'):
                with self.subTest(artifact=artifact, record_folder=prefix):
                    files = {}
                    for tag in ('A', 'B'):
                        files[f'{tag}/{prefix}{record_file}'] = record
                        files[f'{tag}/{uri}'] = JPEG + tag.encode()

                    found = self._run(artifact, files)

                    self.assertEqual(found, {
                        f'{tag}/{prefix}{record_file}': [JPEG + tag.encode()]
                        for tag in ('A', 'B')})

    def test_another_archives_media_is_not_borrowed(self):
        for artifact, (_, _, uri, _) in CASES.items():
            record_file, record = self._record(artifact)
            with self.subTest(artifact=artifact):
                found = self._run(artifact, {
                    f'A/{record_file}': record,
                    f'A/{uri}': JPEG + b'A',
                    f'B/{record_file}': record,
                })

                self.assertEqual(found, {f'A/{record_file}': [JPEG + b'A'],
                                         f'B/{record_file}': []})

    def test_an_archive_inside_another_does_not_take_the_outer_media(self):
        for artifact, (_, _, uri, _) in CASES.items():
            record_file, record = self._record(artifact)
            for prefix in ('', 'your_instagram_activity/'):
                with self.subTest(artifact=artifact, record_folder=prefix):
                    outer = f'A/{prefix}{record_file}'
                    inner = f'A/B/{prefix}{record_file}'

                    found = self._run(artifact, {
                        outer: record, f'A/{uri}': JPEG + b'A', inner: record})

                    self.assertEqual(found, {outer: [JPEG + b'A'], inner: []})

    def test_a_folder_named_messages_above_the_archives_changes_nothing(self):
        record_file, record = self._record('instagramStories')
        outer = f'messages/A/{record_file}'
        inner = f'messages/A/B/{record_file}'

        found = self._run('instagramStories', {
            outer: record, f'messages/A/{STORY}': JPEG + b'A', inner: record})

        self.assertEqual(found, {outer: [JPEG + b'A'], inner: []})

    def test_media_in_a_folder_with_no_record_file_is_still_found(self):
        for artifact, (_, _, uri, _) in CASES.items():
            record_file, record = self._record(artifact)
            with self.subTest(artifact=artifact):
                found = self._run(artifact, {
                    f'part1/{record_file}': record,
                    f'part2/{uri}': JPEG + b'part2',
                })

                self.assertEqual(found, {f'part1/{record_file}': [JPEG + b'part2']})

    def test_two_possible_files_elsewhere_show_nothing(self):
        for artifact, (_, _, uri, _) in CASES.items():
            record_file, record = self._record(artifact)
            with self.subTest(artifact=artifact):
                found = self._run(artifact, {
                    f'part1/{record_file}': record,
                    f'part2/{uri}': JPEG + b'part2',
                    f'part3/{uri}': JPEG + b'part3',
                })

                self.assertEqual(found, {f'part1/{record_file}': []})

    def test_one_of_two_files_elsewhere_is_not_picked(self):
        for artifact, (_, _, uri, _) in CASES.items():
            record_file, record = self._record(artifact)
            with self.subTest(artifact=artifact):
                found = self._run(artifact, {
                    f'A/{record_file}': record,
                    f'A/{uri}': JPEG + b'A',
                    f'B/{record_file}': record,
                    f'part/{uri}': JPEG + b'part',
                })

                self.assertEqual(found, {f'A/{record_file}': [JPEG + b'A'],
                                         f'B/{record_file}': []})

    def test_a_skipped_facebook_thread_does_not_rule_out_its_folder(self):
        record_file, record = self._record('instagramMessages')
        found = self._run('instagramMessages', {
            f'part1/{record_file}': record,
            f'part2/{INBOX}': JPEG + b'part2',
            'part2/your_facebook_activity/messages/inbox/thread_2/message_1.json': record,
        })

        self.assertEqual(found, {f'part1/{record_file}': [JPEG + b'part2']})


if __name__ == '__main__':
    unittest.main()
