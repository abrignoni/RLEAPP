"""A WhatsApp exported chat shows the files its <attached: name> lines name.

The paths pattern finds only the _chat.txt, so the artifact stages each named file itself,
from the folder of that chat only. All input here is made up.
"""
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
from scripts.artifacts import whatsappExportedchats as module  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir  # pylint: disable=wrong-import-position

JPEG = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00' + b'\x00' * 64


def _chat(name):
    return f'[1/2/20, 10:00:00] Person: <attached: {name}>\n'.encode()


class WhatsappExportedMediaTests(unittest.TestCase):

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

    def _run(self, files):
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

        lavafuncs.initialize_lava(str(report), str(report), 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(
            media_folder=str(media_folder), html_media_folder=str(html_media),
            data_folder=str(data_folder), output_folder_base=str(report)))
        Context.set_module_name('whatsappExportedchats')
        Context.set_artifact_name('whatsappExportedchats')
        seeker = FileSeekerDir(str(source), str(data_folder))
        Context.set_seeker(seeker)
        patterns = module.__artifacts_v2__['whatsappExportedchats']['paths']
        Context.set_files_found(sorted(
            {str(hit) for pattern in patterns for hit in seeker.search(pattern)}))

        _, rows, _ = module.whatsappExportedchats.__wrapped__(Context)

        found = []
        for row in rows:
            if not row[4]:
                found.append(None)
                continue
            extraction_path = lavafuncs.lava_db.execute(
                'SELECT extraction_path FROM _lava_media_info WHERE media_ref_id = ?',
                (row[4],)).fetchone()[0]
            found.append((report / extraction_path).read_bytes())
        return found

    def test_each_chat_shows_the_file_in_its_own_folder(self):
        found = self._run({
            'A/_chat.txt': _chat('photo.jpg'), 'A/photo.jpg': JPEG + b'A',
            'B/_chat.txt': _chat('photo.jpg'), 'B/photo.jpg': JPEG + b'B'})

        self.assertEqual(found, [JPEG + b'A', JPEG + b'B'])

    def test_another_chats_file_is_not_borrowed(self):
        found = self._run({
            'A/_chat.txt': _chat('photo.jpg'), 'A/photo.jpg': JPEG + b'A',
            'B/_chat.txt': _chat('photo.jpg')})

        self.assertEqual(found, [JPEG + b'A', None])

    def test_a_chat_at_the_input_root(self):
        found = self._run({'_chat.txt': _chat('photo.jpg'), 'photo.jpg': JPEG + b'root'})

        self.assertEqual(found, [JPEG + b'root'])

    def test_a_name_holding_glob_characters_is_matched_literally(self):
        found = self._run({
            'A/_chat.txt': _chat('photo [1].jpg'), 'A/photo [1].jpg': JPEG + b'odd',
            'A/photo 1.jpg': JPEG + b'wrong'})

        self.assertEqual(found, [JPEG + b'odd'])

    def test_a_file_in_a_subfolder_is_not_taken(self):
        found = self._run({
            'A/_chat.txt': _chat('photo.jpg'), 'A/sub/A/photo.jpg': JPEG + b'deeper'})

        self.assertEqual(found, [None])


if __name__ == '__main__':
    unittest.main()
