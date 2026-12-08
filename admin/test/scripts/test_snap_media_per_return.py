"""A Snapchat return record shows the media of its own return.

Media files are named by media id, so two returns in one input can hold files of the same
name. All input here is made up.
"""
import importlib
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import types
import unittest
import zipfile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir, FileSeekerZip  # pylint: disable=wrong-import-position

JPEG = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00' + b'\x00' * 64
V4 = 'image~media_v4~2026-01-01~a~b~saved~b~ABC~v4.jpg'

# artifact: record file name
CASES = {
    'snapConvN': 'conversations.csv',
    'snapAiConvN': 'ai_conversations.csv',
    'snapMemN': 'memories.csv',
    'snapRepconN': 'reported_conversations.csv',
    'snapStoryN': 'story.csv',
}


def _csv(media_id):
    return ('"legend"\n"=========="\n"timestamp","id","media_id","message_type"\n'
            f'"2026-01-01 00:00:00 UTC","1","{media_id}","MEDIA"\n').encode()


class SnapMediaPerReturnTests(unittest.TestCase):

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

    def _run(self, artifact, files, as_zip=False):
        """Return ({Source File: [media bytes]}, source path) for one run over files."""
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
        if as_zip:
            archive = root / 'input.zip'
            with zipfile.ZipFile(archive, 'w') as zipped:
                for rel_path, content in files.items():
                    zipped.writestr(rel_path, content)
        else:
            for rel_path, content in files.items():
                path = source / rel_path
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)

        module = importlib.import_module(f'scripts.artifacts.{artifact}')
        lavafuncs.initialize_lava(str(report), str(report), 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(
            media_folder=str(media_folder), html_media_folder=str(html_media),
            data_folder=str(data_folder), output_folder_base=str(report)))
        Context.set_module_name(artifact)
        Context.set_artifact_name(artifact)
        seeker = (FileSeekerZip(str(archive), str(data_folder)) if as_zip
                  else FileSeekerDir(str(source), str(data_folder)))
        Context.set_seeker(seeker)
        patterns = module.__artifacts_v2__[artifact]['paths']
        found = []
        for pattern in patterns:
            for hit in seeker.search(pattern):
                if str(hit) not in found:
                    found.append(str(hit))
        Context.set_files_found(found)

        headers, rows, source_path = getattr(module, artifact).__wrapped__(Context)

        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        media = names.index('Media')
        result = {}
        for row in rows:
            refs = row[media] or []
            refs = refs if isinstance(refs, list) else [refs]
            content = []
            for ref in refs:
                extraction_path = lavafuncs.lava_db.execute(
                    'SELECT extraction_path FROM _lava_media_info WHERE media_ref_id = ?',
                    (ref,)).fetchone()[0]
                content.append((report / extraction_path).read_bytes())
            result[row[names.index('Source File')]] = content
        return result, [Context.get_relative_path(p) for p in source_path.split('\n')]

    def test_each_record_shows_the_media_of_its_own_return(self):
        for artifact, record in CASES.items():
            for media_id, media_name in (('m1', 'm1.jpg'), ('b~ABC', V4)):
                with self.subTest(artifact=artifact, media=media_name):
                    files = {}
                    for tag in ('A', 'B'):
                        files[f'{tag}/{record}'] = _csv(media_id)
                        files[f'{tag}/{media_name}'] = JPEG + tag.encode()

                    found, sources = self._run(artifact, files)

                    self.assertEqual(found, {f'{tag}/{record}': [JPEG + tag.encode()]
                                             for tag in ('A', 'B')})
                    self.assertEqual(sorted(sources), [f'A/{record}', f'B/{record}'])

    def test_another_returns_media_is_not_borrowed(self):
        for artifact, record in CASES.items():
            with self.subTest(artifact=artifact):
                found, _ = self._run(artifact, {
                    f'A/{record}': _csv('m1'), 'A/m1.jpg': JPEG + b'A',
                    f'B/{record}': _csv('m1')})

                self.assertEqual(found, {f'A/{record}': [JPEG + b'A'], f'B/{record}': []})

    def test_a_return_inside_another_does_not_take_the_outer_media(self):
        for artifact, record in CASES.items():
            with self.subTest(artifact=artifact):
                found, _ = self._run(artifact, {
                    f'A/{record}': _csv('m1'), 'A/m1.jpg': JPEG + b'A',
                    f'A/B/{record}': _csv('m1')})

                self.assertEqual(found, {f'A/{record}': [JPEG + b'A'], f'A/B/{record}': []})

    def test_an_outer_return_does_not_take_the_inner_media(self):
        for artifact, record in CASES.items():
            for both in (False, True):
                with self.subTest(artifact=artifact, outer_has_file=both):
                    files = {f'A/{record}': _csv('m1'), f'A/B/{record}': _csv('m1'),
                             'A/B/m1.jpg': JPEG + b'B'}
                    if both:
                        files['A/m1.jpg'] = JPEG + b'A'

                    found, _ = self._run(artifact, files)

                    self.assertEqual(found, {f'A/{record}': [JPEG + b'A'] if both else [],
                                             f'A/B/{record}': [JPEG + b'B']})

    def test_a_return_with_only_another_csv_keeps_its_media(self):
        for artifact, record in CASES.items():
            other = 'memories.csv' if record != 'memories.csv' else 'story.csv'
            with self.subTest(artifact=artifact):
                found, _ = self._run(artifact, {
                    f'A/csv/{record}': _csv('m1'),
                    f'B/csv/{other}': _csv('x'), 'B/media/m1.jpg': JPEG + b'B'})

                self.assertEqual(found, {f'A/csv/{record}': []})

    def test_another_csv_above_the_return_does_not_claim_its_media(self):
        for artifact, record in CASES.items():
            with self.subTest(artifact=artifact):
                found, _ = self._run(artifact, {
                    'manifest.csv': b'"a","b"\n"1","2"\n',
                    f'R/csv/{record}': _csv('m1'), 'R/media/m1.jpg': JPEG + b'R'})

                self.assertEqual(found, {f'R/csv/{record}': [JPEG + b'R']})

    def test_folders_joined_by_the_copy_stay_apart(self):
        # 'A:B' cannot be a folder name on every system, so its copy can share a folder
        # with 'A_B'; the two are still different folders in the evidence.
        found, _ = self._run('snapConvN', {
            'A:B/conversations.csv': _csv('m1'),
            'A_B/memories.csv': _csv('x'), 'A_B/m1.jpg': JPEG + b'B'}, as_zip=True)

        self.assertEqual(list(found.values()), [[]])

    def test_a_dot_folder_in_a_member_name_is_the_same_folder(self):
        found, _ = self._run('snapMemN', {
            'R/conversations.csv': _csv('x'), 'R/./memories.csv': _csv('m1'),
            'R/m1.jpg': JPEG + b'R'}, as_zip=True)

        self.assertEqual(list(found.values()), [[JPEG + b'R']])

    def test_its_own_file_wins_over_one_elsewhere(self):
        for artifact, record in CASES.items():
            with self.subTest(artifact=artifact):
                found, _ = self._run(artifact, {
                    'A/m1.jpg': JPEG + b'A',
                    f'B/{record}': _csv('m1'), 'B/m1.jpg': JPEG + b'B'})

                self.assertEqual(found, {f'B/{record}': [JPEG + b'B']})

    def test_media_in_a_folder_of_its_own_is_still_found(self):
        for artifact, record in CASES.items():
            with self.subTest(artifact=artifact):
                found, _ = self._run(artifact, {
                    f'R/csv/{record}': _csv('m1'), 'R/media/m1.jpg': JPEG + b'R'})

                self.assertEqual(found, {f'R/csv/{record}': [JPEG + b'R']})

    def test_media_beside_another_returns_record_is_not_taken(self):
        for artifact, record in CASES.items():
            with self.subTest(artifact=artifact):
                found, _ = self._run(artifact, {
                    f'A/csv/{record}': _csv('m1'), 'A/media/m1.jpg': JPEG + b'A',
                    f'B/csv/{record}': _csv('m1')})

                self.assertEqual(found, {f'A/csv/{record}': [JPEG + b'A'],
                                         f'B/csv/{record}': []})


if __name__ == '__main__':
    unittest.main()
