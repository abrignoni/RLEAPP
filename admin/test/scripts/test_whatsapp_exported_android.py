"""WhatsApp exported chats: the Android layout, and picking chat files by their first line.

All input here is made up.
"""
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts.artifacts.whatsappExportedchats import whatsappExportedchats  # pylint: disable=wrong-import-position

NB = '\u202f'
LRM = '\u200e'


class Context:
    def __init__(self, paths):
        self.paths = [str(path) for path in paths]

    def get_files_found(self):
        return self.paths

    @staticmethod
    def get_seeker():
        return None

    @staticmethod
    def get_relative_path(path):
        return str(pathlib.Path(path).relative_to(pathlib.Path(path).parents[1]))


class TestAndroidExportedChats(unittest.TestCase):
    def parse(self, files, unreadable=()):
        with tempfile.TemporaryDirectory() as directory:
            paths = [pathlib.Path(directory) / 'export' / name for name in unreadable]
            for name, text in files.items():
                path = pathlib.Path(directory) / 'export' / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
                paths.append(path)
            return whatsappExportedchats.__wrapped__(Context(paths))[1]

    def test_24_hour_lines_split_into_sender_and_text(self):
        rows = self.parse({'WhatsApp Chat with Trip Group.txt':
                           '3/10/2026, 09:15 - Ana: Hello\n'
                           'second line\n'
                           '3/10/2026, 09:16 - Ben: Hi: there\n'})
        self.assertEqual([row[:4] for row in rows],
                         [('3/10/2026, 09:15', 1, 'Ana', 'Hello\nsecond line'),
                          ('3/10/2026, 09:16', 3, 'Ben', 'Hi: there')])
        self.assertEqual({row[5:] for row in rows}, {('export', 'WhatsApp Chat with Trip Group.txt')})

    def test_12_hour_times_keep_their_printed_am_pm(self):
        rows = self.parse({'chat.txt': f'10/3/26, 1:02{NB}PM - Ana: One\n'
                                       f'10/3/26, 9:05{NB}a.{NB}m. - Ben: Two\n'})
        self.assertEqual([row[0] for row in rows], [f'10/3/26, 1:02{NB}PM', f'10/3/26, 9:05{NB}a.{NB}m.'])
        self.assertEqual([row[2] for row in rows], ['Ana', 'Ben'])

    def test_a_line_marked_as_having_no_sender_keeps_its_colon_in_the_text(self):
        rows = self.parse({'chat.txt': f'3/10/2026, 09:15 - {LRM}Ana created group "Trip: 2026"\n'
                                       '3/10/2026, 09:16 - Ana: Welcome\n'})
        self.assertEqual([row[2:4] for row in rows],
                         [('', 'Ana created group "Trip: 2026"'), ('Ana', 'Welcome')])

    def test_a_text_file_that_is_not_a_chat_is_not_read(self):
        rows = self.parse({'readme.txt': 'Notes about the case\n3/10/2026, 09:15 - Ana: quoted\n',
                           'app.txt': '2020-01-02 10:00:01 - INFO started\n',
                           'log.txt': '[2020-01-02 10:00:01] ERROR: failed\n',
                           'service.txt': '2026-11-03, 09:05:00 INFO - service started\n',
                           'error.txt': '[2026-11-03, 09:05:00 INFO] ERROR: failed\n',
                           'chat.txt': '3/10/2026, 09:15 - Ana: Hello\n'},
                          unreadable=('gone.txt',))
        self.assertEqual([row[6] for row in rows], ['chat.txt'])

    def test_a_date_without_a_comma_is_read_only_in_a_file_named_like_an_export(self):
        text = '28/03/2018 13:27 - Ana: One\n28/03/2018 13:28 - Ben: Two\n'
        rows = self.parse({'Conversa do WhatsApp com Ana.txt': text, 'service.txt': text})
        self.assertEqual([(row[0], *row[2:4], row[6]) for row in rows],
                         [('28/03/2018 13:27', 'Ana', 'One', 'Conversa do WhatsApp com Ana.txt'),
                          ('28/03/2018 13:28', 'Ben', 'Two', 'Conversa do WhatsApp com Ana.txt')])

    def test_an_android_chat_whose_name_ends_in_chat_txt_is_read_in_the_android_layout(self):
        rows = self.parse({'WhatsApp Chat with Team_chat.txt': '3/10/2026, 09:15 - Ana: One\n'
                                                               '3/10/2026, 09:16 - Ben: Two\n'})
        self.assertEqual([row[2:4] for row in rows], [('Ana', 'One'), ('Ben', 'Two')])

    def test_a_renamed_ios_chat_txt_is_still_read_in_the_ios_layout(self):
        rows = self.parse({'Team_chat.txt': '[10/03/26 12:00:00] Ana: Hello\n'})
        self.assertEqual([row[:4] for row in rows], [('10/03/26 12:00:00', 1, 'Ana', 'Hello')])

    def test_a_file_named_chat_txt_is_read_in_the_ios_layout(self):
        rows = self.parse({'_chat.txt': '3/10/2026, 09:15 - note\n[10/03/26, 12:00:00] Ana: Hello\n'})
        self.assertEqual([row[2:4] for row in rows],
                         [('', '3/10/2026, 09:15 - note'), ('Ana', 'Hello')])

    def test_two_chats_in_one_folder_are_told_apart_by_file_name(self):
        rows = self.parse({'WhatsApp Chat with Ana.txt': '3/10/2026, 09:15 - Ana: One\n',
                           'WhatsApp Chat with Ben.txt': '3/10/2026, 09:15 - Ben: Two\n'})
        self.assertEqual(sorted((row[6], row[3]) for row in rows),
                         [('WhatsApp Chat with Ana.txt', 'One'), ('WhatsApp Chat with Ben.txt', 'Two')])

    def test_a_bracketed_file_not_named_chat_is_read_in_the_ios_layout(self):
        rows = self.parse({'export.txt': '[10/03/26, 12:00:00] Ana: Hello\n'})
        self.assertEqual([row[:4] for row in rows], [('10/03/26, 12:00:00', 1, 'Ana', 'Hello')])


if __name__ == '__main__':
    unittest.main()
