"""Kik and Reddit returns that hold UTF-8 text, backslash escapes, or both. Every value is made up."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import kikReturns, reddit  # pylint: disable=wrong-import-position
from scripts.return_text import unescape  # pylint: disable=wrong-import-position


class Unescape(unittest.TestCase):
    """How the bytes are read."""

    def test_utf8_and_escapes_read_the_same_also_in_one_text(self):
        for data in ('é 🎧'.encode(), rb'\u00e9 \ud83c\udfa7', 'é \\ud83c\\udfa7'.encode(),
                     '\\xe9 🎧'.encode(), rb'\u00e9 \U0001f3a7'):
            self.assertEqual(unescape(data), 'é 🎧')

    def test_text_that_looks_garbled_is_kept(self):
        for byte_escapes in (False, True):
            self.assertEqual(unescape('Ã©'.encode(), byte_escapes), 'Ã©')
            self.assertEqual(unescape(rb'\u00c3\u00a9', byte_escapes), 'Ã©')
        self.assertEqual(unescape(rb'\xc3\xa9'), 'Ã©')

    def test_byte_escapes_are_utf8(self):
        self.assertEqual(unescape(rb'\xc3\xa9 \xf0\x9f\x8e\xa7 \xe9', True), 'é 🎧 é')

    def test_half_a_character_is_shown_as_an_escape(self):
        for data, shown in ((rb'cut \ud83c', r'cut \ud83c'), (rb'\udfa7\ud83c', r'\udfa7\ud83c')):
            self.assertEqual(unescape(data), shown)
            self.assertEqual(sqlite3.connect(':memory:').execute('SELECT ?', (unescape(data),)).fetchone(), (shown,))

    def test_bytes_that_are_not_utf8_are_latin1(self):
        self.assertEqual(unescape(b'caf\xe9 \xc3\xa9'), 'café é')

    def test_a_backslash_that_is_no_escape_is_kept(self):
        self.assertEqual(unescape(rb'C:\Users\x \u12 \q'), r'C:\Users\x \u12 \q')
        self.assertEqual(unescape(rb'\\u00e9 \"a\"'), r'\u00e9 "a"')

    def test_what_python_reads_is_read_the_same(self):
        data = rb'a\tb\\n\x41\101\'\"' + b'\\\nc\\u00e9\\n'
        self.assertEqual(unescape(data), data.decode('unicode_escape'))


class Returns(unittest.TestCase):
    """The artifacts that read these files."""

    def rows(self, artifact, name, data):
        """The rows of one file, without the wrapper that writes a report."""
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / name
            path.write_bytes(data)
            context = SimpleNamespace(get_files_found=lambda: [str(path)], get_relative_path=lambda _path: name)
            return artifact.__wrapped__(context)[1]

    def test_kik_bind(self):
        line = '1\tuser\t192.0.2.1\t1\t1700000000000\té {}\n'
        rows = self.rows(kikReturns.kikBind, 'bind.txt',
                         (line.format(r'\ud83c\udfa7') + line.format(r'\ud83c') + line.format('🎧')).encode())
        self.assertEqual([row[4] for row in rows], ['é 🎧', r'é \ud83c', 'é 🎧'])

    def test_kik_text_messages(self):
        rows = self.rows(kikReturns.kikTextMessageData, 'data-text.csv',
                         '1,b,c,"é, \\xc3\\xa9, Ã©",x,y,ip,1,z,1700000000000\n'.encode())
        self.assertEqual(rows[0][3], 'é, é, Ã©')

    def test_reddit_messages(self):
        head = 'message_id,created_at,updated_at,username,message,thread,subreddit,channel,type\n'
        rows = self.rows(reddit.redditChatHistory, 'chat_history.csv',
                         (head + 'a,1700000000,1700000000,me,"é \\ud83c, C:\\Users",t,s,c,d\n').encode())
        self.assertEqual((len(rows), rows[0][3]), (1, r'é \ud83c, C:\Users'))


if __name__ == '__main__':
    unittest.main()
