"""Chrome Takeout files under their older and newer names give the same rows."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import chrome, chromeAutofill, chromeHistory, chromeReadingList
from scripts.artifacts import chromeSearchEngines, chromeSyncSettings

# 2001-02-03 04:05:06 UTC, in microseconds since 1601-01-01.
WEBKIT = 12625646706000000
READING_LIST = '<DL><p><DT><A HREF="https://example.com/" ADD_DATE="981173106000000">Example</A></DL>'


def _text(value):
    """A value as text, times cut to whole seconds."""
    return str(value)[:19] if str(value).startswith('2001-') else str(value)


def run(function, name, content):
    """Rows and source path from one file named as given in a Chrome folder."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'Takeout' / 'Chrome' / name
        path.parent.mkdir(parents=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding='utf-8')
        context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda found: Path(found).name)
        _, rows, source = function.__wrapped__(context)
        return [tuple(_text(value) for value in row) for row in rows], Path(source).name


class ChromeTakeoutFileNameTests(unittest.TestCase):
    def test_history(self):
        site = {'time_usec': 981173106000000, 'title': 'Example', 'url': 'https://example.com/'}
        old = {'Browser History': [dict(site, page_transition='LINK')]}
        new = {'Browser History': [dict(site, page_transition_qualifier='CLIENT_REDIRECT')], 'Session': []}
        for function in (chromeHistory.chromeHistory, chrome.chrome_history):
            row = ('2001-02-03 04:05:06', 'Example')
            rows, source = run(function, 'BrowserHistory.json', old)
            self.assertEqual((rows[0][0], rows[0][1], rows[0][3], source),
                             (row[0], row[1], 'LINK', 'BrowserHistory.json'))
            rows, source = run(function, 'History.json', new)
            self.assertEqual((rows[0][0], rows[0][1], rows[0][3], source), (row[0], row[1], '', 'History.json'))

    def test_autofill(self):
        data = {'Autofill': [{'name': 'city', 'value': 'x', 'usage_timestamp': [WEBKIT]}]}
        for function in (chromeAutofill.chromeAutofill, chrome.chrome_autofill):
            for name in ('Autofill.json', 'Addresses and more.json'):
                self.assertEqual(run(function, name, data), ([('2001-02-03 04:05:06', 'city', 'x')], name))

    def test_search_engine_dates_count_from_1601(self):
        data = {'Search Engines': [{'date_created': WEBKIT, 'last_modified': 0, 'short_name': 'x'}]}
        for function in (chromeSearchEngines.chromeSearchEngines, chrome.chrome_search_engines):
            for name in ('SearchEngines.json', 'Settings.json'):
                rows, source = run(function, name, data)
                self.assertEqual((rows[0][:3], source), (('2001-02-03 04:05:06', '', 'x'), name))

    def test_reading_list(self):
        for function in (chromeReadingList.chromeReadingList, chrome.chrome_reading_list):
            for name in ('ReadingList.html', 'Reading List.html'):
                rows, source = run(function, name, READING_LIST)
                self.assertEqual((rows[0][:2], source), (('2001-02-03 04:05:06', 'Example'), name))

    def test_settings_leaves_search_engines_to_their_own_artifact(self):
        data = {'Search Engines': [{'short_name': 'x'}], 'Preferences': [{'name': 'a', 'value': '1'}],
                'Priority Preferences': [{'preference': {'name': 'b', 'value': '2'}}]}
        for name in ('SyncSettings.json', 'Settings.json'):
            rows, _ = run(chromeSyncSettings.chromeSyncSettings, name, data)
            self.assertEqual(rows, [('Preferences', 'a', '1', name), ('Priority Preferences', 'b', '2', name)])


if __name__ == '__main__':
    unittest.main()
