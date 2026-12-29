"""Google Account and Android device pages of a Google Takeout."""
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import takeoutGoogleAccount as module


def table(*rows):
    """A table whose first row is its headers."""
    def line(cells, tag):
        return '<tr>' + ''.join(f'<{tag}>{cell}</{tag}>' for cell in cells) + '</tr>'
    return '<table>' + line(rows[0], 'th') + ''.join(line(row, 'td') for row in rows[1:]) + '</table>'


def run(function, pages):
    """Rows of an artifact, as dicts, over {file name: text}, and what it logged."""
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, text in pages.items():
            path = Path(folder) / name
            path.write_text(text, encoding='utf-8')
            paths.append(str(path))
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, _ = function.__wrapped__(SimpleNamespace(get_files_found=lambda: paths))
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows], [call.args[0] for call in log.call_args_list]


SUBSCRIBER = ('<div class="section"><ul><li>Google Account ID: 1</li><li>e-Mail: &lt;a@example.com&gt;</li></ul></div>'
              '<div class="section"><b>ACCOUNT RECOVERY</b><ul><li>Recovery SMS: x</li></ul></div>')


class AccountTests(unittest.TestCase):
    def test_ip_activity_in_both_layouts(self):
        old = table(('Timestamp', 'IP Address', 'Activity Type', 'Raw User Agents'),
                    ('2001-02-03 04:05:06 UTC', '192.0.2.1', 'Login', 'Agent'))
        new = SUBSCRIBER + table(('Timestamp', 'IP Address', 'Activity Type', 'Interactive', 'Geo', 'Raw User Agents'),
                                 ('2001-02-03 04:05:06 Z', '192.0.2.2', 'Logout', 'true', 'US,VA,Town', ''))
        rows, _ = run(module.takeoutAccountIpActivity, {'b.c.SubscriberInfo.html': old, 'a.SubscriberInfo.html': new})
        when = datetime(2001, 2, 3, 4, 5, 6, tzinfo=timezone.utc)
        self.assertEqual([(row['Timestamp'], row['IP Address'], row['Geo'], row['User Agent'], row['Account'])
                          for row in rows],
                         [(when, '192.0.2.1', '', 'Agent', 'b.c'),
                          (when, '192.0.2.2', 'US,VA,Town', '', 'a@example.com')])

    def test_subscriber_details(self):
        rows, _ = run(module.takeoutAccountSubscriber, {'a.SubscriberInfo.html': SUBSCRIBER})
        self.assertEqual([tuple(row.values())[1:] for row in rows],
                         [('', 'Google Account ID', '1'), ('', 'e-Mail', '<a@example.com>'),
                          ('ACCOUNT RECOVERY', 'Recovery SMS', 'x')])

    def test_change_history(self):
        page = table(('Timestamp', 'IP Address', 'Change Type', 'Old Value', 'New Value'),
                     ('2001-02-03 04:05:06 Z', '', 'SERVICE_ADDED', '', 'Gmail'))
        rows, _ = run(module.takeoutAccountChanges, {'a.ChangeHistory.html': page})
        self.assertEqual((rows[0]['Change Type'], rows[0]['New Value'], rows[0]['Account']),
                         ('SERVICE_ADDED', 'Gmail', 'a'))


class DeviceTests(unittest.TestCase):
    PAGE = ('<style>a {x: 1}</style><h3>Device Attributes</h3>Android ID: 9<br>IMEI(s): 1<br>Model: Phone<br>'
            'Manufacturer: Maker<br>Device Type: Phone<br>Registration Time: Feb 3, 2001, 4:05:06\u202fPM UTC<br>'
            + table(('Feature', 'Version'), ('Model: wrong', ''))
            + table(('SIM Operator (MCC+MNC)', 'Carrier Name', 'Roaming State'), ('001001', 'Test', ''))
            + table(('Connection Time', 'Build Fingerprint', 'Google Play Services Version'),
                    ('Feb 4, 2001, 12:05:06 AM UTC', 'build', '5'))
            + table(('Connection Time', 'HTTP Response Code'), ('Feb 5, 2001, 12:05:06 AM UTC', '500'))
            + table(('Event Time', 'Identifier', 'Message'), ('Feb 6, 2001, 12:05:06 AM UTC', '1', 'x')))

    def test_device_and_empty_page(self):
        rows, log = run(module.takeoutAndroidDevices, {'Device-9.html': self.PAGE, 'Device-8.html': ''})
        self.assertEqual(len(rows), 1)
        self.assertEqual([rows[0][name] for name in ('Registration Time', 'Model', 'Device Type', 'IMEI',
                                                     'Android ID', 'SIM Subscriptions')],
                         [datetime(2001, 2, 3, 16, 5, 6, tzinfo=timezone.utc), 'Phone', 'Phone', '1', '9',
                          'SIM Operator (MCC+MNC): 001001, Carrier Name: Test'])
        self.assertEqual(log, ['Google Android Devices: 1 pages are empty files: Device-8.html'])

    def test_connections(self):
        rows, log = run(module.takeoutAndroidDeviceConnections, {'Device-9.html': self.PAGE})
        self.assertEqual([tuple(row.values()) for row in rows],
                         [(datetime(2001, 2, 4, 0, 5, 6, tzinfo=timezone.utc), 'Maker Phone', '9', 'build', '5')])
        self.assertEqual(log, ['Google Android Device Connections: 1 failed connections are not reported',
                               'Google Android Device Connections: 1 audit log rows are not reported'])


if __name__ == '__main__':
    unittest.main()
