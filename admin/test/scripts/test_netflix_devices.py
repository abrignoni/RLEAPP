"""Netflix - Devices reads only a Devices.csv with an Esn column. Constructed values only.

Its path pattern, **/Devices.csv, also matches Google Play Store's Devices.csv in a
Google return, whose header is Device Name,Manufacturer. That file belongs to
googlePlaystoredevices and must not show up as Netflix rows.
"""
from pathlib import Path
import tempfile
import unittest

from scripts.artifacts import netflixArchive as netflix


class Context:
    def __init__(self, root, paths):
        self.root, self.paths = Path(root), paths

    def get_files_found(self):
        return [str(p) for p in self.paths]

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)) if path else ''


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    return path


class TestNetflixDevices(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.play = write(self.root / 'return' / 'SyntheticGooglePlayStore.Devices_001' /
                          'Google Play Store' / 'Devices.csv',
                          'Device Name,Manufacturer\nFictional tablet,Example Manufacturer\n')
        self.netflix = write(self.root / 'netflix' / 'DEVICES' / 'Devices.csv',
                             '﻿Profile Name,Esn,Device Type\n'
                             'Example profile,EXAMPLE-ESN-0001,Example device\n')

    def run_devices(self, paths):
        return netflix.netflixDevices.__wrapped__(Context(self.root, paths))

    def test_google_play_devices_csv_is_not_read(self):
        headers, rows, source = self.run_devices([self.play])
        self.assertEqual((headers, rows, source), ((), [], ''))

    def test_netflix_devices_csv_is_read(self):
        headers, rows, source = self.run_devices([self.play, self.netflix])
        self.assertEqual(headers[1:], ('Esn', 'Device Type'))
        self.assertEqual(rows, [('Example profile', 'EXAMPLE-ESN-0001', 'Example device')])
        self.assertEqual(source, str(Path('netflix', 'DEVICES', 'Devices.csv')))

    def test_esn_header_case_is_ignored(self):
        lower = write(self.root / 'lower' / 'Devices.csv', 'profile name,esn\nExample profile,X\n')
        _, rows, _ = self.run_devices([lower])
        self.assertEqual(rows, [('Example profile', 'X')])


if __name__ == '__main__':
    unittest.main()
