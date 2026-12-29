"""Values in Google Takeouts that used to stop an artifact, or gave a wrong date."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import chrome, google_tasks, semanticLocbymonth


def run(function, name, content):
    """Rows of an artifact over one file."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding='utf-8')
        context = SimpleNamespace(get_files_found=lambda: [str(path)], get_relative_path=lambda found: found)
        return function.__wrapped__(context)[1]


class TakeoutValuesTests(unittest.TestCase):
    def test_bookmark_times_in_seconds_milliseconds_and_microseconds(self):
        for stored in ('981173106', '981173106000', '981173106000000'):
            page = f'<DL><DT><H3 ADD_DATE="0" LAST_MODIFIED="{stored}">Bar</H3></DL>'
            self.assertEqual(run(chrome.chrome_bookmarks, 'Bookmarks.html', page),
                             [('', '2001-02-03 04:05:06', 'Bar', '', '')])

    def test_a_device_with_no_update_time(self):
        rows = run(chrome.chrome_device_info, 'Device Information.json', {'Device Info': [
            {'model': 'a'}, {'model': 'b', 'last_updated_timestamp': 981173106000}]})
        self.assertEqual([(row[0], row[2]) for row in rows], [('', 'a'), ('2001-02-03 04:05:06', 'b')])

    def test_a_segment_whose_start_has_no_coordinates(self):
        rows = run(semanticLocbymonth.semanticLocationsMonthActivity, '2001_FEBRUARY.json', {'timelineObjects': [
            {'activitySegment': {'startLocation': {}, 'endLocation': {'latitudeE7': 15000000, 'longitudeE7': 0}}}]})
        self.assertEqual(rows[0][3:7], ('', '', 1.5, 0.0))

    def test_task_lists_that_are_empty(self):
        self.assertEqual(run(google_tasks.google_tasks, 'Tasks.json', {}), [])
        rows = run(google_tasks.google_tasks, 'Tasks.json', {'items': [
            {'title': 'One', 'items': [{'id': '1', 'title': 'Task'}]}, {'title': 'Two'}]})
        self.assertEqual([(row[4], row[6], row[10]) for row in rows], [('One', 'Task', '1'), ('Two', '', '')])


if __name__ == '__main__':
    unittest.main()
