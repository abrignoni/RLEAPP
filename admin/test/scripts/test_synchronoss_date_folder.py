"""The MMS date folder is read below the mms folder, never from folders above it.

A folder named "in" or "out" above the return (an examiner's case or output folder)
used to be taken for the direction folder, so every file got the wrong date and a
message whose name repeats across days was reported not linked. Paths are made up.
"""
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts.synchronoss import (  # pylint: disable=wrong-import-position
    _date_from_media_path, _index_mms_media)

TAIL = 'L/messages/attachments/mms/{}/{}/image000000.jpg'


class DateFolderTests(unittest.TestCase):

    def test_the_date_is_read_below_the_mms_folder(self):
        for above in ('/case', '/cases/in', '/work/out/run', 'C:\\out\\in'):
            for direction in ('in', 'out'):
                with self.subTest(above=above, direction=direction):
                    path = f'{above}/' + TAIL.format(direction, '2025-12-01')
                    self.assertEqual(_date_from_media_path(path), '2025-12-01')

    def test_windows_long_path_and_backslashes(self):
        path = '\\\\?\\C:\\out\\L\\messages\\attachments\\mms\\in\\2025-12-01\\0'
        self.assertEqual(_date_from_media_path(path), '2025-12-01')

    def test_a_path_without_a_date_folder_has_no_date(self):
        for path in ('/case/in/x/file.jpg', '/case/mms/in/file.jpg', 'file.jpg'):
            with self.subTest(path=path):
                self.assertEqual(_date_from_media_path(path), '')

    def test_repeated_names_index_by_their_own_date_under_an_in_folder(self):
        paths = ['/cases/in/' + TAIL.format('in', day) for day in ('2025-12-01', '2025-12-02')]
        _, date_media = _index_mms_media(paths)
        self.assertEqual(sorted(date_media), ['2025-12-01', '2025-12-02'])
        self.assertEqual(date_media['2025-12-01']['image000000.jpg'], paths[0])


if __name__ == '__main__':
    unittest.main()
