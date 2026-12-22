"""Twitter return time columns: typed headers, UTC values, stored text and per-record resets.

Constructed values only."""
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.artifacts import twitterReturnsTip as twitter


def signed(body):
    return ('-----BEGIN PGP SIGNED MESSAGE-----\nHash: SHA512\n\n' + body +
            '\n-----BEGIN PGP SIGNATURE-----\nCONSTRUCTED ONLY\n-----END PGP SIGNATURE-----\n')


class Context:
    def __init__(self, root, paths):
        self.root, self.paths = Path(root), paths

    def get_files_found(self):
        return [str(p) for p in self.paths]

    @staticmethod
    def get_seeker():
        return None

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)) if path else ''


UTC_0304 = datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc)


def run(func, name, body):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        path = root / name
        path.write_text(signed(body), encoding='utf-8')
        with patch.object(twitter, 'check_in_media', return_value=''):
            return func.__wrapped__(Context(root, [path]))


class TestTwitterAccountTimes(unittest.TestCase):
    def account(self, created):
        body = ('[\n  {\n    "account" : {\n      "createdVia" : "web",\n'
                '      "accountId" : "123456789",\n'
                f'      "createdAt" : "{created}"\n    }}\n  }}\n]')
        return run(twitter.twitterAccount, '123456789-account.txt', body)

    def test_offset_value_is_typed_utc_beside_stored_text(self):
        headers, rows, _ = self.account('2020-01-02T05:04:05.000+02:00')
        self.assertEqual(headers[0], ('Created At', 'datetime'))
        self.assertEqual(headers[1], 'Created At (as stored)')
        self.assertEqual(rows[0][0], UTC_0304)
        self.assertEqual(rows[0][1], '2020-01-02T05:04:05.000+02:00')

    def test_zone_less_value_leaves_the_time_blank(self):
        _, rows, _ = self.account('2020-01-02T03:04:05.000')
        self.assertIsNone(rows[0][0])
        self.assertEqual(rows[0][1], '2020-01-02T03:04:05.000')


class TestTwitterTimesDoNotCarryOver(unittest.TestCase):
    def test_suspension(self):
        body = ('[\n  {\n    "timeStamp" : "2020-01-02T03:04:05.000Z",\n    "action" : "suspend"\n  },\n'
                '  {\n    "action" : "unsuspend"\n  }\n]')
        headers, rows, _ = run(twitter.twitterAccountSuspension, '1-account-suspension.txt', body)
        self.assertEqual(headers[0], ('Timestamp', 'datetime'))
        self.assertEqual(rows, [(UTC_0304, '2020-01-02T03:04:05.000Z', 'suspend'),
                                (None, '', 'unsuspend')])

    def test_device_token(self):
        body = ('[\n  {\n    "token" : "a",\n    "lastSeenAt" : "2020-01-02T03:04:05.000Z",\n'
                '    "createdAt" : "2020-01-02T03:04:05.000Z"\n  },\n'
                '  {\n    "token" : "b",\n    "createdAt" : "2020-01-02T03:04:05.000Z"\n  }\n]')
        headers, rows, _ = run(twitter.twitterDeviceToken, '1-device-token.txt', body)
        self.assertEqual(headers[2], ('Last Seen At', 'datetime'))
        self.assertEqual(rows[0][2:4], (UTC_0304, '2020-01-02T03:04:05.000Z'))
        self.assertEqual(rows[1][2:4], (None, ''))

    def test_ip_audit(self):
        body = ('[\n  {\n    "accountId" : "1",\n    "createdAt" : "2020-01-02T03:04:05.000Z",\n'
                '    "loginIp" : "192.0.2.1"\n  },\n  {\n    "loginIp" : "192.0.2.2"\n  }\n]')
        headers, rows, _ = run(twitter.twitterIpAudit, '1-ip-audit.txt', body)
        self.assertEqual(headers[0], ('Created At', 'datetime'))
        self.assertEqual(rows[0][:3], (UTC_0304, '2020-01-02T03:04:05.000Z', '192.0.2.1'))
        self.assertEqual(rows[1][:3], (None, '', '192.0.2.2'))

    def test_tweet(self):
        body = ('**** id: 1\n  "created_at" : "Thu Jan 02 03:04:05 +0000 2020",\n'
                '  "full_text" : "first",\n'
                '**** id: 2\n  "full_text" : "second",\n')
        headers, rows, _ = run(twitter.twitterTweet, '1-tweet.txt', body)
        self.assertEqual(headers[0], ('Timestamp', 'datetime'))
        self.assertEqual([(r[0], r[1], r[2]) for r in rows],
                         [(UTC_0304, 'Thu Jan 02 03:04:05 +0000 2020', 'first'), (None, '', 'second')])


if __name__ == '__main__':
    unittest.main()
