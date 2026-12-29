"""Entries of the My Activity and YouTube history pages of a Google Takeout."""
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import takeoutMyActivity as module

CELL = '<div class="content-cell mdl-cell">'


def outer(title, body, captions='<b>Products:</b><br>&emsp;Search<br>', middle=''):
    """One entry laid out as the pages lay it out."""
    return (f'<div class="outer-cell"><div class="header-cell"><p>{title}<br></p></div>{CELL}{body}</div>'
            f'{CELL}{middle}</div>{CELL}{captions}</div></div>')


def run(function, files):
    """Rows of an artifact over {path: text}, and what it logged."""
    with tempfile.TemporaryDirectory() as folder:
        for name, text in files.items():
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
        found = [str(path) for path in sorted(Path(folder).rglob('*')) if path.is_file()]
        context = SimpleNamespace(get_files_found=lambda: found,
                                  get_relative_path=lambda path: str(Path(path).relative_to(folder)))
        with mock.patch.object(module, 'check_in_media', side_effect=lambda path, name: Path(path).name), \
                mock.patch.object(module, 'logfunc') as log:
            headers, rows, _ = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows], [call.args[0] for call in log.call_args_list]


class TimeTests(unittest.TestCase):
    def utc(self, text):
        """The UTC time read from a time line."""
        return module._to_utc(module._TIME.fullmatch(text))  # pylint: disable=protected-access

    def test_a_zone_name_is_a_fixed_offset_in_summer_and_winter(self):
        self.assertEqual(self.utc('Jan 2, 2001, 12:03:04 AM EST'), datetime(2001, 1, 2, 5, 3, 4, tzinfo=timezone.utc))
        self.assertEqual(self.utc('Jul 2, 2001, 12:03:04 PM EST'), datetime(2001, 7, 2, 17, 3, 4, tzinfo=timezone.utc))
        self.assertEqual(self.utc('Jan 2, 2001, 1:03:04 PM EDT'), datetime(2001, 1, 2, 17, 3, 4, tzinfo=timezone.utc))

    def test_other_forms(self):
        self.assertEqual(self.utc('2 Sept 2001, 13:03:04 GMT+5:30'),
                         datetime(2001, 9, 2, 7, 33, 4, tzinfo=timezone.utc))
        self.assertEqual(self.utc('2 Sep 2001, 13:03:04 GMT-3'), datetime(2001, 9, 2, 16, 3, 4, tzinfo=timezone.utc))
        self.assertIsNone(self.utc('2 Sep 2001, 13:03:04 IST'))
        self.assertIsNone(self.utc('Feb 30, 2001, 1:03:04 PM EST'))


class PageTests(unittest.TestCase):
    def test_my_activity_entry(self):
        captions = ('<b>Products:</b><br>&emsp;Search<br><b>Locations:</b><br>&emsp;At '
                    '<a href="https://www.google.com/maps/@?api=1&amp;map_action=map&amp;center=1.5,-2.5&amp;zoom=11">this general '
                    'area</a> - From your device<br><b>Details:</b><br>&emsp;From IP 192.0.2.1<br>'
                    '<b>Why is this here?</b><br>&emsp;x')
        page = outer('Search', 'Searched for\u00a0<a href="https://example.com/q">cats</a><br>'
                     'Jan 2, 2001, 1:03:04\u202fPM EST<br>', captions,
                     '<audio controls><source src="a.mp3" type="audio/mpeg"></audio><br>Audio file: a.mp3')
        rows, log = run(module.takeoutMyActivityEntries, {
            'Takeout/My Activity/Search/MyActivity.html': page, 'Takeout/My Activity/Search/a.mp3': 'x',
            'Takeout/My Activity/Assistant/a.mp3': 'x'})
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['Timestamp'], datetime(2001, 1, 2, 18, 3, 4, tzinfo=timezone.utc))
        self.assertEqual([row[name] for name in ('Service', 'Activity', 'Link', 'Further Text', 'Details', 'Latitude',
                                                 'Longitude', 'Media', 'Export Folder')],
                         ['Search', 'Searched for cats', 'https://example.com/q', '', 'From IP 192.0.2.1', 1.5, -2.5,
                          ['a.mp3'], 'Takeout'])
        self.assertIn('this general area', row['Location'])
        self.assertEqual(log, ['My Activity Entries: 1 files beside the pages are not named by any entry'])

    def test_reply_after_the_time_and_a_time_not_read(self):
        page = (outer('Gemini Apps', 'Prompted hello<br>Jan 2, 2001, 1:03:04 PM EST<p>See <a href="https://example.com/">this</a></p>'
                      '<img src="b.png"><img src="https://example.com/c.png"><br>')
                + outer('Gemini Apps', 'Prompted again<br>hier um 13:03<br>'))
        rows, log = run(module.takeoutMyActivityEntries, {
            'T/My Activity/Gemini Apps/MyActivity.html': page, 'T/My Activity/Gemini Apps/b.png': 'x'})
        self.assertEqual([(row['Media Name'], row['Media']) for row in rows], [('b.png', ['b.png']), ('', '')])
        self.assertEqual([(row['Activity'], row['Further Text'], bool(row['Timestamp'])) for row in rows],
                         [('Prompted hello', 'See this <https://example.com/>', True), ('Prompted again', 'hier um 13:03', False)])
        self.assertIn('2 entries, 0 not read, 1 with no time read', log[0])

    def test_youtube_channel(self):
        page = outer('YouTube', 'Watched\u00a0<a href="https://www.youtube.com/watch?v=x">Video</a><br>'
                     '<a href="https://www.youtube.com/channel/y">Maker</a><br>Jan 2, 2001, 1:03:04 PM EST<br>')
        rows, _ = run(module.takeoutYoutubeHistory,
                      {'Takeout/YouTube and YouTube Music/history/watch-history.html': page})
        self.assertEqual([rows[0][name] for name in ('History', 'Activity', 'Channel', 'Channel Link', 'Further Text',
                                                     'Export Folder')],
                         ['Watch history', 'Watched Video', 'Maker', 'https://www.youtube.com/channel/y', '',
                          'Takeout'])


if __name__ == '__main__':
    unittest.main()
