"""Read every kind of preference a Takeout's OS Settings.json holds.

Chrome OS keeps true/false and number settings among the priority preferences, and the
gender and birth year reader used to stop at the first one. All values here are made up.
"""
import json
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import chrome, chromeOSSettings  # pylint: disable=wrong-import-position

TERMINAL = {
    '/hterm/profile-ids': ['default'],
    '/nassh/profile-ids': ['aa11', 'bb22'],
    '/nassh/profiles/aa11/description': 'first',
    '/nassh/profiles/aa11/hostname': 'host.example',
    '/nassh/profiles/aa11/username': 'user',
    '/nassh/profiles/aa11/port': None,
    '/nassh/profiles/aa11/terminalSSHDialogCommand': 'user@host.example',
    '/nassh/profiles/bb22/hostname': '192.0.2.7',
    '/nassh/profiles/bb22/port': 2222,
    '/nassh/welcome/show-count': 3,
}


def entry(name, value):
    """One preference as the file stores it, its value as JSON text."""
    return {'preference': {'name': name, 'value': json.dumps(value)}}


class ChromeOSPreferences(unittest.TestCase):
    """The four artifacts over one file."""

    def run_on(self, artifact, document):
        """(headers, rows) of an artifact over a file holding the document."""
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'OS Settings.json'
            path.write_text(json.dumps(document), encoding='utf-8')
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda value: value)
            headers, rows, _ = artifact.__wrapped__(context)
        return headers, rows

    def setUp(self):
        self.document = {
            'OS Preference': [entry('made.up.flag', True),
                              entry('crostini.terminal_settings', TERMINAL)],
            'OS Priority Preference': [entry('made.up.tap', True), entry('made.up.speed', 3),
                                       entry('made.up.person', {'gender': 1, 'birth_year': 1900})],
        }

    def test_every_preference_is_listed_as_stored(self):
        _, rows = self.run_on(chromeOSSettings.chromeOSPreferences, self.document)
        self.assertEqual(rows, [
            ('made.up.flag', 'true', 'OS Preference', ''),
            ('crostini.terminal_settings', json.dumps(TERMINAL), 'OS Preference', ''),
            ('made.up.tap', 'true', 'OS Priority Preference', ''),
            ('made.up.speed', '3', 'OS Priority Preference', ''),
            ('made.up.person', '{"gender": 1, "birth_year": 1900}', 'OS Priority Preference', '')])

    def test_saved_ssh_connections(self):
        headers, rows = self.run_on(chromeOSSettings.chromeOSTerminalConnections, self.document)
        shown = [{header: value for header, value in zip(headers, row) if value != ''} for row in rows]
        self.assertEqual(shown, [
            {'Description': 'first', 'Command Box Text': 'user@host.example', 'Username': 'user',
             'Hostname': 'host.example', 'Connection ID': 'aa11'},
            {'Hostname': '192.0.2.7', 'Port': 2222, 'Connection ID': 'bb22'}])

    def test_a_setting_that_is_not_an_object_does_not_stop_the_reader(self):
        for artifact in (chromeOSSettings.chromeOSSettings, chrome.chrome_os_settings):
            with self.subTest(artifact=artifact.__name__):
                _, rows = self.run_on(artifact, self.document)
                self.assertEqual(rows, [('made.up.person', 1, 1900)])

    def test_each_row_names_the_takeout_it_is_from(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            paths = [root / name / 'Takeout' / 'Chrome' / 'OS Settings.json' for name in ('one', 'two')]
            for path in paths:
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps(self.document), encoding='utf-8')
            context = SimpleNamespace(
                get_files_found=lambda: [str(path) for path in paths],
                get_relative_path=lambda value: str(pathlib.Path(value).relative_to(root)))
            for artifact, each in ((chromeOSSettings.chromeOSPreferences, 5),
                                   (chromeOSSettings.chromeOSTerminalConnections, 2)):
                with self.subTest(artifact=artifact.__name__):
                    headers, rows, _ = artifact.__wrapped__(context)
                    self.assertEqual(headers[-1], 'Takeout Folder')
                    self.assertEqual([row[-1] for row in rows],
                                     ['one/Takeout'] * each + ['two/Takeout'] * each)

    def test_a_file_without_either_list(self):
        for artifact in (chromeOSSettings.chromeOSSettings, chromeOSSettings.chromeOSPreferences,
                         chromeOSSettings.chromeOSTerminalConnections, chrome.chrome_os_settings):
            with self.subTest(artifact=artifact.__name__):
                self.assertEqual(self.run_on(artifact, {'Arc Package': []})[1], [])


if __name__ == '__main__':
    unittest.main()
