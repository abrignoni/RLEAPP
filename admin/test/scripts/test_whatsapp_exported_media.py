"""A WhatsApp exported chat shows the files its attachment lines name.

All input here is made up.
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

    def test_an_attached_file_shows_as_media(self):
        found = self._run({'export/_chat.txt': _chat('photo.jpg'),
                           'export/photo.jpg': JPEG + b'A'})

        self.assertEqual(found, [JPEG + b'A'])

    def test_a_missing_attached_file_shows_no_media(self):
        found = self._run({'export/_chat.txt': _chat('photo.jpg')})

        self.assertEqual(found, [None])

    def test_a_tag_in_the_sender_name_shows_no_media(self):
        chat = '[1/2/20, 10:00:00] <attached: photo.jpg>: Hello\n'.encode()
        found = self._run({'export/_chat.txt': chat, 'export/photo.jpg': JPEG + b'H'})

        self.assertEqual(found, [None])

    def test_an_ios_tag_in_another_language_shows_as_media(self):
        chat = '\u200e[1/2/20, 10:00:00] Person: \u200e<adjunto: photo.jpg>\n'.encode()
        found = self._run({'export/_chat.txt': chat, 'export/photo.jpg': JPEG + b'B'})

        self.assertEqual(found, [JPEG + b'B'])

    def test_android_attachment_lines_in_german_english_and_thai_show_as_media(self):
        chat = ('1/2/20, 10:00 - Person: \u200ephoto.jpg (Datei angehängt)\n'
                '1/2/20, 10:01 - Person: \u200eclip.mp4 (file attached)\n'
                'a caption\n'
                '1/2/20, 10:02 - Person: \u200enote.opus (ไฟล์แนบ)\n'
                '1/2/20, 10:03 - Person: report.pdf (not sent yet)\n').encode()
        found = self._run({'export/WhatsApp Chat with Person.txt': chat,
                           'export/photo.jpg': JPEG + b'C', 'export/clip.mp4': JPEG + b'D',
                           'export/note.opus': JPEG + b'E', 'export/report.pdf': JPEG + b'F'})

        self.assertEqual(found, [JPEG + b'C', JPEG + b'D', JPEG + b'E', None])

    def test_a_mark_inside_an_android_file_name_is_kept_for_the_lookup(self):
        chat = '1/2/20, 10:00 - Person: \u200ephoto\u200e 1.jpg (file attached)\n'.encode()
        found = self._run({'export/WhatsApp Chat with Person.txt': chat,
                           'export/photo\u200e 1.jpg': JPEG + b'I', 'export/photo 1.jpg': JPEG + b'J'})

        self.assertEqual(found, [JPEG + b'I'])

    def test_a_chat_that_marks_only_contact_cards_still_links_its_photos(self):
        chat = ('1/2/20, 10:00 - Person: \u200eCarla.vcf (archivo adjunto)\n'
                '1/2/20, 10:01 - Person: photo.jpg (archivo adjunto)\n'
                '1/2/20, 10:02 - Person: report.pdf (sin enviar)\n').encode()
        found = self._run({'export/WhatsApp Chat with Person.txt': chat,
                           'export/Carla.vcf': b'BEGIN:VCARD\r\nEND:VCARD\r\n',
                           'export/photo.jpg': JPEG + b'K', 'export/report.pdf': JPEG + b'L'})

        self.assertEqual(found, [b'BEGIN:VCARD\r\nEND:VCARD\r\n', JPEG + b'K', None])

    def test_an_export_that_does_not_mark_attachments_links_unmarked_lines(self):
        chat = '1/2/20, 10:00 - Person: photo.jpg (archivo adjunto)\n'.encode()
        found = self._run({'export/WhatsApp Chat with Person.txt': chat, 'export/photo.jpg': JPEG + b'G'})

        self.assertEqual(found, [JPEG + b'G'])

if __name__ == '__main__':
    unittest.main()
