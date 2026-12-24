"""Omega Chat account: a place stored as text is looked up, one stored as a number is kept.

The arrays are written by hand to the layout in the flatted README (text is replaced by a
string holding its index, numbers stay in place). No real evidence bytes.
"""
import json
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
sys.path.insert(0, REPO_ROOT)

from scripts.context import Context  # noqa: E402  pylint: disable=wrong-import-position
from scripts.artifacts import omegaChat  # noqa: E402  pylint: disable=wrong-import-position


class OmegaChatAccountPlaceTest(unittest.TestCase):

    def _row(self, artifact=omegaChat.omegaChatAccount, **fields):
        texts = ['uid', 'Name', '2000-01-01', 'City', 'Region', 'Nation', 'F', '12.5', '-3.25']
        record = {'mbx_uid': '10', 'first_name': '11', 'birthday': '12', 'city': '13', 'region': '14',
                  'nation': '15', 'gender': '16', **fields}
        data = [None, None, ['9'], None, None, None, None, None, ['9'], record] + texts + ['26']
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'hicht.json')
            with open(path, 'w', encoding='utf-8') as handle:
                json.dump(data, handle)
            Context.set_files_found([path])
            headers, rows, _source = artifact.__wrapped__(Context)
        self.addCleanup(Context.clear)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return dict(zip(names, rows[0]))

    def _place(self, **fields):
        rows = [self._row(artifact, **fields) for artifact in (omegaChat.omegaChatAccount, omegaChat.omegaChatUsers)]
        places = [(row['Latitude'], row['Longitude'], row['Age']) for row in rows]
        self.assertEqual(places[0], places[1])
        return places[0]

    def test_text_is_looked_up(self):
        self.assertEqual(self._place(lat='17', lon='18', age='19'), ('12.5', '-3.25', '26'))

    def test_number_is_kept(self):
        self.assertEqual(self._place(lat=12.5, lon=-3, age=26), (12.5, -3, 26))

    def test_other_text_is_kept(self):
        self.assertEqual(self._place(lat='12.5', lon='-3', age='999'), ('12.5', '-3', '999'))

    def test_absent_is_unknown(self):
        self.assertEqual(self._place(), ('Unknown',) * 3)


if __name__ == '__main__':
    unittest.main()
