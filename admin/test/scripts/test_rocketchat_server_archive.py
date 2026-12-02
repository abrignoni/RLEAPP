"""The Rocket.Chat server archive reader (scripts/artifacts/rocketChatServerArchive.py).

The module reads mongodump archives with a BSON reader of its own. These tests build small
archives by hand, following common/archive/spec.md of mongodb/mongo-tools, and pin that the
reader takes plain and gzip files, reports a cut-off file as incomplete while keeping what it
read, catches a changed byte through the collection checksum, refuses a file that is not an
archive, and assembles GridFS files from their chunks in order.
"""
import gzip
import os
import pathlib
import struct
import sys
import tempfile
import unittest
from unittest import mock
from datetime import datetime, timezone

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import rocketChatServerArchive as rc  # pylint: disable=wrong-import-position


def _cstr(s):
    return s.encode() + b'\x00'


def _bson(doc):
    out = b''
    for key, value in doc.items():
        if value is None:
            out += b'\x0a' + _cstr(key)
        elif isinstance(value, bool):
            out += b'\x08' + _cstr(key) + (b'\x01' if value else b'\x00')
        elif isinstance(value, rc.BsonDate):
            out += b'\x09' + _cstr(key) + struct.pack('<q', int(value))
        elif isinstance(value, int):
            out += b'\x12' + _cstr(key) + struct.pack('<q', value)
        elif isinstance(value, str):
            raw = value.encode()
            out += b'\x02' + _cstr(key) + struct.pack('<i', len(raw) + 1) + raw + b'\x00'
        elif isinstance(value, bytes):
            out += b'\x05' + _cstr(key) + struct.pack('<i', len(value)) + b'\x00' + value
        elif isinstance(value, dict):
            out += b'\x03' + _cstr(key) + _bson(value)
        elif isinstance(value, list):
            out += b'\x04' + _cstr(key) + _bson({str(i): v for i, v in enumerate(value)})
        else:
            raise TypeError(type(value))
    return struct.pack('<i', len(out) + 5) + out + b'\x00'


TERM = b'\xff\xff\xff\xff'


def _archive(collections, cut_after_docs=None):
    """collections: {(db, coll): [doc, ...]}; returns the archive bytes."""
    out = struct.pack('<I', rc._MAGIC)  # pylint: disable=protected-access
    out += _bson({'concurrent_collections': 1, 'version': '0.1', 'server_version': '8.0.0',
                  'tool_version': '100.0.0'})
    for (db, coll) in collections:
        out += _bson({'db': db, 'collection': coll, 'metadata': '{}', 'size': 0, 'type': ''})
    out += TERM
    for (db, coll), docs in collections.items():
        encoded = [_bson(d) for d in docs]
        out += _bson({'db': db, 'collection': coll, 'EOF': False, 'CRC': 0})
        for i, e in enumerate(encoded):
            out += e
            if cut_after_docs is not None and i + 1 == cut_after_docs:
                return out
        out += TERM
        crc = 0
        for e in encoded:
            crc = rc._crc_update(crc, e)  # pylint: disable=protected-access
        signed = crc - (1 << 64) if crc >= 1 << 63 else crc
        out += _bson({'db': db, 'collection': coll, 'EOF': True, 'CRC': signed}) + TERM
    return out


MESSAGES = [
    {'_id': 'm1', 'rid': 'r1', 'msg': 'hello', 'ts': rc.BsonDate(1796153624640),
     'u': {'_id': 'u1', 'username': 'alice'}},
    {'_id': 'm2', 'rid': 'r1', 'msg': 'second', 'ts': rc.BsonDate(1796153626182),
     'u': {'_id': 'u2', 'username': 'bob'}},
]


class RocketChatArchiveReader(unittest.TestCase):

    def setUp(self):
        directory = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(directory.cleanup)
        self.tmp = directory.name

    def _write(self, name, data, compress=False):
        path = os.path.join(self.tmp, name)
        with (gzip.open(path, 'wb') if compress else open(path, 'wb')) as f:
            f.write(data)
        return path

    def test_crc_matches_the_crc64_ecma_check_value(self):
        # CRC-64/XZ (Go's hash/crc64 with the ECMA table) of "123456789" is 0x995DC9BBDF1939FA.
        self.assertEqual(rc._crc_update(0, b'123456789'), 0x995DC9BBDF1939FA)  # pylint: disable=protected-access

    def test_plain_and_gzip_read_the_same(self):
        data = _archive({('rocketchat', 'rocketchat_message'): MESSAGES})
        for compress in (False, True):
            arc = rc._Archive(self._write(f'a{compress}.archive', data, compress))  # pylint: disable=protected-access
            self.assertTrue(arc.ok, arc.error)
            self.assertEqual(arc.error, '')
            self.assertEqual(arc.gzip, compress)
            self.assertEqual(arc.header['server_version'], '8.0.0')
            ns = arc.namespaces[('rocketchat', 'rocketchat_message')]
            self.assertTrue(ns.complete)
            self.assertEqual(ns.docs, 2)
            self.assertEqual(ns.crc, ns.crc_expected)
            msgs = arc.get('rocketchat', 'rocketchat_message')
            self.assertEqual([m['msg'] for m in msgs], ['hello', 'second'])
            self.assertEqual(rc._dt(msgs[0]['ts']),  # pylint: disable=protected-access
                             datetime(2026, 12, 1, 19, 33, 44, 640000, tzinfo=timezone.utc))

    def test_a_changed_byte_fails_the_checksum(self):
        data = _archive({('rocketchat', 'rocketchat_message'): MESSAGES})
        tampered = data.replace(b'hello', b'jello')
        self.assertNotEqual(data, tampered)
        arc = rc._Archive(self._write('t.archive', tampered))  # pylint: disable=protected-access
        ns = arc.namespaces[('rocketchat', 'rocketchat_message')]
        self.assertTrue(ns.complete)
        self.assertNotEqual(ns.crc, ns.crc_expected)

    def test_a_cut_off_file_is_incomplete_and_keeps_what_was_read(self):
        data = _archive({('rocketchat', 'rocketchat_message'): MESSAGES}, cut_after_docs=1)
        arc = rc._Archive(self._write('cut.archive', data + b'\x40\x00'))  # pylint: disable=protected-access
        self.assertTrue(arc.ok)
        self.assertNotEqual(arc.error, '')
        ns = arc.namespaces[('rocketchat', 'rocketchat_message')]
        self.assertFalse(ns.complete)
        self.assertEqual([m['msg'] for m in arc.get('rocketchat', 'rocketchat_message')], ['hello'])

    def test_a_file_that_is_not_an_archive_is_refused(self):
        arc = rc._Archive(self._write('x.archive', b'SQLite format 3\x00' + b'\x00' * 64))  # pylint: disable=protected-access
        self.assertFalse(arc.ok)
        self.assertIn('not a mongodump archive', arc.error)

    def test_gridfs_chunks_assemble_in_order_and_a_short_file_is_refused(self):
        files = [{'_id': 'f1', 'length': 6}, {'_id': 'f2', 'length': 99}]
        chunks = [
            {'_id': 'c2', 'files_id': 'f1', 'n': 1, 'data': b'def'},
            {'_id': 'c1', 'files_id': 'f1', 'n': 0, 'data': b'abc'},
            {'_id': 'c3', 'files_id': 'f2', 'n': 0, 'data': b'short'},
        ]
        data = _archive({('rocketchat', 'rocketchat_uploads.files'): files,
                         ('rocketchat', 'rocketchat_uploads.chunks'): chunks})
        for compress in (False, True):
            arc = rc._Archive(self._write(f'g{compress}.archive', data, compress))  # pylint: disable=protected-access
            got = dict(arc.iter_media('rocketchat', ['f1', 'f2', 'f3']))
            self.assertEqual(got, {'f1': b'abcdef'})

    def test_chunks_without_a_files_record_are_not_reported(self):
        # A cut-off archive can hold a file's chunks but not its .files record (and length).
        chunks = [{'_id': 'c1', 'files_id': 'f1', 'n': 0, 'data': b'abc'}]
        data = _archive({('rocketchat', 'rocketchat_uploads.chunks'): chunks})
        arc = rc._Archive(self._write('nofiles.archive', data))  # pylint: disable=protected-access
        self.assertEqual(dict(arc.iter_media('rocketchat', ['f1'])), {})

    def test_an_element_that_does_not_advance_raises(self):
        # 11-byte document: string element, empty key, length -6, which would point back
        # at the same element forever.
        crafted = struct.pack('<i', 11) + b'\x02\x00' + struct.pack('<i', -6) + b'\x00'
        self.assertEqual(len(crafted), 11)
        with self.assertRaises(rc.BsonError):
            rc._decode_doc(crafted)  # pylint: disable=protected-access
        archive = struct.pack('<I', rc._MAGIC) + crafted  # pylint: disable=protected-access
        arc = rc._Archive(self._write('hang.archive', archive))  # pylint: disable=protected-access
        self.assertFalse(arc.ok)
        self.assertNotEqual(arc.error, '')

    def test_dates_before_1970_convert(self):
        self.assertEqual(rc._dt(rc.BsonDate(-1000)),  # pylint: disable=protected-access
                         datetime(1969, 12, 31, 23, 59, 59, tzinfo=timezone.utc))
        self.assertEqual(rc._dt(5), '')  # pylint: disable=protected-access

    def test_an_unknown_bson_type_raises(self):
        bad = struct.pack('<i', 8) + b'\x99a\x00' + b'\x00'
        with self.assertRaises(rc.BsonError):
            rc._decode_doc(bad)  # pylint: disable=protected-access


class _Context:
    def __init__(self, path):
        self.path = path

    def get_files_found(self):
        return [self.path]

    @staticmethod
    def get_relative_path(path):
        return os.path.basename(path)


D = rc.BsonDate
DB = 'rocketchat'
REPORT_DATA = {
    (DB, 'users'): [
        {'_id': 'u1', 'username': 'alice', 'e2e': {'public_key': 'pk', 'private_key': 'sk'}},
        {'_id': 'u2', 'username': 'bob'},
    ],
    (DB, 'rocketchat_room'): [
        {'_id': 'r1', 'name': 'ops', 't': 'p', 'encrypted': True},
        {'_id': 'r2', 'name': 'plain', 't': 'c'},
    ],
    (DB, 'rocketchat_subscription'): [
        {'_id': 's1', 'rid': 'r1', 'u': {'_id': 'u1', 'username': 'alice'}, 'E2EKey': 'k'},
        {'_id': 's2', 'rid': 'r1', 'u': {'_id': 'u2', 'username': 'bob'}, 'E2ESuggestedKey': 'k2'},
    ],
    (DB, 'rocketchat_message'): [
        {'_id': 'm1', 'rid': 'r2', 'msg': 'v2', 'ts': D(1000), 'editedAt': D(3000),
         'u': {'_id': 'u1', 'username': 'alice'}},
        {'_id': 'h1', 'rid': 'r2', 'msg': 'v1', 'ts': D(1000), 'editedAt': D(2000),
         '_hidden': True, 'parent': 'm1', 'u': {'_id': 'u1', 'username': 'alice'}},
        {'_id': 'm2', 'rid': 'r2', 'msg': 'gone', 'ts': D(4000), '_hidden': True,
         '_updatedAt': D(5000), 'u': {'_id': 'u1', 'username': 'alice'}},
        {'_id': 'm3', 'rid': 'r1', 'msg': '', 't': 'e2e', 'ts': D(6000),
         'content': {'algorithm': 'rc.v2.aes-sha2', 'ciphertext': 'xx'},
         'u': {'_id': 'u2', 'username': 'bob'}},
        {'_id': 'm4', 'rid': 'r1', 'msg': '', 'ts': D(7000), 'content': {'ciphertext': 'yy'},
         'u': {'_id': 'u2', 'username': 'bob'}},
        {'_id': 'm5', 'rid': 'r2', 'u': {'_id': 'u2', 'username': 'bob'}},
    ],
    (DB, 'rocketchat__trash'): [
        {'_id': 't1', 'rid': 'r2', 'msg': 'trashed', 'ts': D(8000), '_deletedAt': D(9000),
         '__collection__': 'message', 'u': {'_id': 'u2', 'username': 'bob'}},
    ],
    (DB, 'rocketchat_uploads'): [
        {'_id': 'f1', 'name': 'a.png', 'store': 'GridFS:Uploads', '_hidden': True, 'rid': 'r2'},
        {'_id': 'f2', 'name': 'b.png', 'store': 'FileSystem:Uploads', 'rid': 'r2'},
    ],
    (DB, 'rocketchat_sessions'): [
        {'_id': 'x1', 'userId': 'u1', 'type': 'session', 'loginAt': D(100), 'logoutAt': D(200),
         'logoutBy': 'u1', 'device': {'name': 'Chrome', 'version': '1', 'os': {'name': 'Mac OS'}}},
        {'_id': 'x2', 'userId': 'u2', 'type': 'user_daily'},
    ],
    (DB, 'rocketchat_server_events'): [
        {'_id': 'e3', 't': 'login', 'ts': D(3000), 'ip': None, 'u': {'_id': 'u1', 'username': 'alice'}},
        {'_id': 'e1', 't': 'settings.changed', 'ts': D(1000), 'ip': '0.0.0.0',
         'actor': {'type': 'system', 'reason': 'boot'},
         'data': [{'key': 'id', 'value': 'Some_Text'}, {'key': 'previous', 'value': ''},
                  {'key': 'current', 'value': 'abc*****'}]},
        {'_id': 'e2', 't': 'settings.changed', 'ts': D(2000), 'ip': '10.0.0.5',
         'actor': {'type': 'user', '_id': 'u2', 'username': 'bob', 'ip': '10.0.0.5', 'useragent': 'UA'},
         'data': [{'key': 'id', 'value': 'Flag'}, {'key': 'previous', 'value': False},
                  {'key': 'current', 'value': True}], 'u': {'_id': 'u2', 'username': 'bob'}},
        {'_id': 'e4', 't': 'failed-login-attempt', 'ts': D(4000), 'ip': '10.0.0.9',
         'u': {'username': 'nobody'}},
        {'_id': 'e5', 't': 'user.changed', 'ts': D(5000), 'ip': '0.0.0.0',
         'actor': {'type': 'app', '_id': 'app1'},
         'data': [{'key': 'user', 'value': {'_id': 'u1', 'username': 'alice'}},
                  {'key': 'operation', 'value': {'$set': {'name': 'A', 'at': D(0)}}}]},
    ],
}


class RocketChatReportRows(unittest.TestCase):
    """The artifact functions put each value under its header, including when fields are absent."""

    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        cls.addClassCleanup(directory.cleanup)
        cls.path = os.path.join(directory.name, 'server.archive')
        with open(cls.path, 'wb') as f:
            f.write(_archive(REPORT_DATA))

    def rows(self, name):
        headers, data, source = getattr(rc, name).__wrapped__(_Context(self.path))
        self.assertEqual(source, 'server.archive')
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in data:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in data]

    def test_messages_origin_times_and_encryption(self):
        rows = {r['Message ID']: r for r in self.rows('rocketChatServerMessages')}
        self.assertEqual(rows['m1']['Record Origin'], 'Live')
        self.assertEqual(rows['m1']['Version Of'], '')
        self.assertEqual(rows['h1']['Record Origin'], 'Earlier version (edit history)')
        self.assertEqual(rows['h1']['Version Of'], 'm1')
        self.assertEqual(rows['h1']['Message'], 'v1')
        self.assertEqual(rows['h1']['Edited'], rc._dt(D(2000)))  # pylint: disable=protected-access
        self.assertEqual(rows['m2']['Record Origin'], 'Deleted (hidden, history kept)')
        self.assertEqual(rows['m2']['Deleted'], rc._dt(D(5000)))  # pylint: disable=protected-access
        self.assertEqual(rows['m2']['Version Of'], '')
        self.assertEqual(rows['t1']['Record Origin'], 'Deleted (rocketchat__trash)')
        self.assertEqual(rows['t1']['Deleted'], rc._dt(D(9000)))  # pylint: disable=protected-access
        self.assertEqual(rows['m3']['Encryption'], 'rc.v2.aes-sha2')
        self.assertEqual(rows['m3']['Message'], '')
        self.assertEqual(rows['m4']['Encryption'], 'yes')
        self.assertEqual(rows['m1']['Encryption'], '')
        self.assertEqual(rows['m5']['Sent'], '')
        self.assertEqual(rows['m5']['Message'], '')
        self.assertEqual(rows['m3']['Room'], 'ops')
        self.assertEqual(rows['m3']['Conversation Key'], 'server.archive | r1')

    def test_rooms_memberships_users_encryption_state(self):
        rooms = {r['Room ID']: r for r in self.rows('rocketChatServerRooms')}
        self.assertEqual(rooms['r1']['Encrypted'], 'yes')
        self.assertEqual(rooms['r2']['Encrypted'], '')
        subs = {r['Subscription ID']: r for r in self.rows('rocketChatServerMemberships')}
        self.assertEqual(subs['s1']['Holds Room Key'], 'yes')
        self.assertEqual(subs['s2']['Holds Room Key'], '')
        users = {r['User ID']: r for r in self.rows('rocketChatServerUsers')}
        self.assertEqual(users['u1']['E2EE Keys'], 'yes')
        self.assertEqual(users['u2']['E2EE Keys'], '')
        self.assertNotIn('sk', [v for r in users.values() for v in r.values()])

    def test_uploads_hidden_and_other_store(self):
        ups = {r['File ID']: r for r in self.rows('rocketChatServerUploads')}
        self.assertEqual(ups['f1']['Record Origin'], 'Deleted (hidden, history kept)')
        self.assertEqual(ups['f2']['Record Origin'], 'Live')
        self.assertEqual(ups['f2']['Stored In'], 'FileSystem:Uploads')
        self.assertEqual(ups['f2']['Media'], '')

    def test_logins_logout_by_and_missing_fields(self):
        rows = {r['Type']: r for r in self.rows('rocketChatServerLogins')}
        self.assertEqual(rows['session']['User'], 'alice')
        self.assertEqual(rows['session']['Logout By'], 'alice')
        self.assertEqual(rows['session']['Logout'], rc._dt(D(200)))  # pylint: disable=protected-access
        self.assertEqual(rows['session']['Device'], 'Chrome 1 Mac OS')
        self.assertEqual(rows['user_daily']['User'], 'bob')
        self.assertEqual(rows['user_daily']['Logout By'], '')
        self.assertEqual(rows['user_daily']['Login'], '')


    def test_server_events_values_and_placeholders(self):
        rows = self.rows('rocketChatServerEvents')
        self.assertEqual([r['Event'] for r in rows], ['settings.changed', 'settings.changed', 'login',
                                                      'failed-login-attempt', 'user.changed'])
        system, user, login, failed, changed = rows
        self.assertEqual(system['Time'], rc._dt(D(1000)))  # pylint: disable=protected-access
        self.assertEqual(system['IP'], '')
        self.assertEqual(system['Actor Type'], 'system')
        self.assertEqual(system['Reason'], 'boot')
        self.assertEqual(system['Setting'], 'Some_Text')
        self.assertEqual(system['Previous Value'], '""')
        self.assertEqual(system['Current Value'], '"abc*****"')
        self.assertEqual(system['User'], '')
        self.assertEqual(user['User'], 'bob')
        self.assertEqual(user['User ID'], 'u2')
        self.assertEqual(user['IP'], '10.0.0.5')
        self.assertEqual(user['User Agent'], 'UA')
        self.assertEqual((user['Previous Value'], user['Current Value']), ('false', 'true'))
        self.assertEqual(login['IP'], '')
        self.assertEqual(login['User'], 'alice')
        self.assertEqual(login['Actor Type'], '')
        self.assertEqual((failed['User'], failed['User ID'], failed['IP']), ('nobody', '', '10.0.0.9'))
        self.assertEqual(changed['Actor Type'], 'app app1')
        self.assertEqual(changed['Setting'], '')
        self.assertEqual(changed['Details'],
                         'user: {"_id": "u1", "username": "alice"}\n'
                         'operation: {"$set": {"name": "A", "at": "1970-01-01 00:00:00+00:00"}}')


R4_DATA = {
    (DB, 'users'): [{'_id': 'u1', 'username': 'alice'}, {'_id': 'u2', 'username': 'bob'}],
    (DB, 'rocketchat_room'): [
        {'_id': 'r1', 'name': 'team-room', 't': 'p', 'teamId': 'T1', 'teamMain': True},
        {'_id': 'r2', 'name': 'side', 't': 'c', 'teamId': 'T1'},
    ],
    (DB, 'rocketchat_team'): [
        {'_id': 'T1', 'name': 'north', 'type': 1, 'roomId': 'r1', 'createdAt': D(10),
         'createdBy': {'_id': 'u1', 'username': 'alice'}},
    ],
    (DB, 'rocketchat_team_member'): [
        {'_id': 'tm1', 'teamId': 'T1', 'userId': 'u1', 'roles': ['owner'], 'createdAt': D(11),
         'createdBy': {'_id': 'u1', 'username': 'alice'}},
        {'_id': 'tm2', 'teamId': 'T1', 'userId': 'u2', 'createdAt': D(12),
         'createdBy': {'_id': 'u1', 'username': 'alice'}},
    ],
    (DB, 'rocketchat_moderation_reports'): [
        {'_id': 'mr1', 'ts': D(20), 'description': 'about a user',
         'reportedBy': {'_id': 'u1', 'username': 'alice'}, 'reportedUser': {'_id': 'u2', 'username': 'bob'}},
        {'_id': 'mr2', 'ts': D(21), 'description': 'about a message',
         'reportedBy': {'_id': 'u2', 'username': 'bob'},
         'message': {'_id': 'm9', 'rid': 'r2', 'msg': 'reported text', 'ts': D(19),
                     'u': {'_id': 'u1', 'username': 'alice'}}},
    ],
    (DB, 'rocketchat_export_operations'): [
        {'_id': 'e1', 'userId': 'u2', 'status': 'completed', 'fullExport': False, 'fileId': 'F1',
         'createdAt': D(30), '_updatedAt': D(31)},
        {'_id': 'e2', 'userId': 'u1', 'status': 'pending', 'fullExport': True, 'createdAt': D(32)},
    ],
    (DB, 'rocketchat_user_data_files'): [
        {'_id': 'F1', 'name': '2026-Bob%20B-F1.zip', 'size': 4, 'store': 'GridFS:UserDataFiles'},
    ],
    (DB, 'rocketchat_integrations'): [
        {'_id': 'I1', 'type': 'webhook-outgoing', 'name': 'out', 'enabled': True, 'event': 'sendMessage',
         'channel': ['#side'], 'username': 'alice', 'urls': ['http://x.invalid/h'], 'triggerWords': ['go'],
         'token': 'SECRET-TOKEN', '_createdAt': D(40), '_createdBy': {'_id': 'u1', 'username': 'alice'}},
        {'_id': 'I2', 'type': 'webhook-incoming', 'name': 'in', 'enabled': False, 'channel': ['#side'],
         'username': 'bob', 'token': 'SECRET-TOKEN2'},
    ],
    (DB, 'rocketchat_integration_history'): [
        {'_id': 'H1', 'integration': {'_id': 'I1'}, 'event': 'sendMessage', 'step': 'after-http-call',
         'url': 'http://x.invalid/h', 'triggerWord': 'go', '_createdAt': D(50), 'httpResult': 'null',
         'httpCallData': {'user_name': 'alice', 'channel_name': 'side', 'text': 'go now',
                          'message_id': 'm10', 'token': 'SECRET-TOKEN'},
         'httpError': {'message': 'refused'}},
    ],
    (DB, 'rocketchat_message'): [
        {'_id': 'm10', 'rid': 'r2', 'msg': 'via hook', 'ts': D(60), 'bot': {'i': 'I2'},
         'u': {'_id': 'u2', 'username': 'bob'}},
    ],
}


class RocketChatRound4Rows(unittest.TestCase):
    """Teams, reports, exports, integrations and the columns they add elsewhere."""

    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        cls.addClassCleanup(directory.cleanup)
        cls.path = os.path.join(directory.name, 'r4.archive')
        with open(cls.path, 'wb') as f:
            f.write(_archive(R4_DATA))

    def rows(self, name):
        headers, data, _ = getattr(rc, name).__wrapped__(_Context(self.path))
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in data:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in data]

    def test_teams_and_members(self):
        (team,) = self.rows('rocketChatServerTeams')
        self.assertEqual((team['Team'], team['Team Type'], team['Created By']), ('north', 'private (1)', 'alice'))
        self.assertEqual((team['Main Room'], team['Other Rooms']), ('team-room', 'side'))
        self.assertEqual((team['Members'], team['Member Count']), ('alice, bob', 2))
        members = {r['User']: r for r in self.rows('rocketChatServerTeamMembers')}
        self.assertEqual(members['alice']['Roles'], 'owner')
        self.assertEqual(members['bob']['Roles'], '')
        self.assertEqual(members['bob']['Added By'], 'alice')
        rooms = {r['Room ID']: r for r in self.rows('rocketChatServerRooms')}
        self.assertEqual((rooms['r1']['Team'], rooms['r1']['Team Main Room']), ('north', 'yes'))
        self.assertEqual((rooms['r2']['Team'], rooms['r2']['Team Main Room']), ('north', ''))

    def test_moderation_reports(self):
        reports = {r['Report ID']: r for r in self.rows('rocketChatServerModerationReports')}
        self.assertEqual((reports['mr1']['Report Type'], reports['mr1']['Reported User']), ('user', 'bob'))
        self.assertEqual(reports['mr1']['Reported Message'], '')
        self.assertEqual((reports['mr2']['Report Type'], reports['mr2']['Reported User']), ('message', 'alice'))
        self.assertEqual((reports['mr2']['Reported Message'], reports['mr2']['Room']), ('reported text', 'side'))

    def test_data_exports(self):
        exports = {r['Export ID']: r for r in self.rows('rocketChatServerDataExports')}
        self.assertEqual((exports['e1']['User'], exports['e1']['Status']), ('bob', 'completed'))
        self.assertEqual((exports['e1']['Full Export'], exports['e1']['File Name']), ('no', '2026-Bob B-F1.zip'))
        self.assertEqual(exports['e1']['Export File'], '')  # no chunks in this archive
        self.assertEqual((exports['e2']['Full Export'], exports['e2']['File Name']), ('yes', ''))

    def test_integrations_calls_and_messages(self):
        integ = {r['Integration ID']: r for r in self.rows('rocketChatServerIntegrations')}
        self.assertEqual((integ['I1']['URLs'], integ['I1']['Trigger Words']), ('http://x.invalid/h', 'go'))
        self.assertEqual((integ['I2']['Enabled'], integ['I2']['Posts As']), ('no', 'bob'))
        (call,) = self.rows('rocketChatServerIntegrationCalls')
        self.assertEqual((call['Integration'], call['Sent Text'], call['Sent User']), ('out', 'go now', 'alice'))
        self.assertEqual((call['Error'], call['Response']), ('refused', 'null'))
        for row in list(integ.values()) + [call]:
            self.assertFalse(any('SECRET' in str(v) for v in row.values()))
        (msg,) = self.rows('rocketChatServerMessages')
        self.assertEqual(msg['Via Integration'], 'in')


    def test_contact_photos_and_error_flag(self):
        data = dict(R4_DATA)
        data[(DB, 'rocketchat_avatars')] = [
            {'_id': 'A1', 'userId': 'u1', 'store': 'GridFS:Avatars', 'contactId': 'c9'}]
        data[(DB, 'rocketchat_integration_history')] = [
            {'_id': 'H2', 'integration': {'_id': 'I1'}, 'step': 'x', 'error': True}]
        path = os.path.join(os.path.dirname(self.path), 'r4b.archive')
        with open(path, 'wb') as f:
            f.write(_archive(data))
        ctx = _Context(path)
        headers, rows, _ = rc.rocketChatServerIntegrationCalls.__wrapped__(ctx)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(dict(zip(names, rows[0]))['Error'], 'yes (no error message stored)')
        def fake_refs(_arc, _db, names_, _bucket=None):
            return {fid: f'REF-{fid}' for fid in names_}
        with mock.patch.object(rc, '_media_refs', side_effect=fake_refs):
            headers, rows, _ = rc.rocketChatServerUsers.__wrapped__(ctx)
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            self.assertTrue(all(dict(zip(names, r))['Profile Picture'] == '' for r in rows))
            data[(DB, 'rocketchat_avatars')] = [{'_id': 'A1', 'userId': 'u1', 'store': 'GridFS:Avatars'}]
            with open(path, 'wb') as f:
                f.write(_archive(data))
            rc._CACHE.clear()  # pylint: disable=protected-access
            headers, rows, _ = rc.rocketChatServerUsers.__wrapped__(_Context(path))
            by_user = {dict(zip(names, r))['Username']: dict(zip(names, r)) for r in rows}
            self.assertEqual(by_user['alice']['Profile Picture'], 'REF-A1')


class RocketChatBucketsAndOrphans(unittest.TestCase):
    """Real bytes from all three GridFS buckets, and rows for files no record names."""

    DATA = {
        (DB, 'users'): [{'_id': 'u1', 'username': 'alice'}],
        (DB, 'rocketchat_uploads'): [{'_id': 'F', 'name': 'up.bin', 'store': 'GridFS:Uploads'}],
        (DB, 'rocketchat_uploads.files'): [{'_id': 'F', 'length': 3}],
        (DB, 'rocketchat_uploads.chunks'): [{'_id': 'c1', 'files_id': 'F', 'n': 0, 'data': b'UPL'}],
        (DB, 'rocketchat_avatars'): [
            {'_id': 'F', 'userId': 'u1', 'store': 'GridFS:Avatars'},
            {'_id': 'G', 'userId': 'gone', 'store': 'GridFS:Avatars'}],
        (DB, 'rocketchat_avatars.files'): [{'_id': 'F', 'length': 3}, {'_id': 'G', 'length': 3}],
        (DB, 'rocketchat_avatars.chunks'): [
            {'_id': 'c2', 'files_id': 'F', 'n': 0, 'data': b'AVA'},
            {'_id': 'c3', 'files_id': 'G', 'n': 0, 'data': b'GON'}],
        (DB, 'rocketchat_export_operations'): [
            {'_id': 'e1', 'userId': 'u1', 'status': 'completed', 'fileId': 'F'}],
        (DB, 'rocketchat_user_data_files'): [
            {'_id': 'F', 'name': 'a.zip', 'size': 3, 'store': 'GridFS:UserDataFiles'},
            {'_id': 'H', 'name': 'b.zip', 'size': 3, 'userId': 'u1', 'store': 'GridFS:UserDataFiles'}],
        (DB, 'rocketchat_userDataFiles.files'): [{'_id': 'F', 'length': 3}, {'_id': 'H', 'length': 3}],
        (DB, 'rocketchat_userDataFiles.chunks'): [
            {'_id': 'c4', 'files_id': 'F', 'n': 0, 'data': b'EXP'},
            {'_id': 'c5', 'files_id': 'H', 'n': 0, 'data': b'ORP'}],
    }

    def setUp(self):
        directory = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(directory.cleanup)
        self.dir = directory.name

    def test_same_file_id_reads_from_each_bucket(self):
        for compress in (False, True):
            path = os.path.join(self.dir, f'b{compress}.archive')
            with (gzip.open(path, 'wb') if compress else open(path, 'wb')) as f:
                f.write(_archive(self.DATA))
            arc = rc._Archive(path)  # pylint: disable=protected-access
            self.assertEqual(dict(arc.iter_media(DB, ['F'])), {'F': b'UPL'})
            self.assertEqual(dict(arc.iter_media(DB, ['F', 'G'], rc._AVATARS)),  # pylint: disable=protected-access
                             {'F': b'AVA', 'G': b'GON'})
            self.assertEqual(dict(arc.iter_media(DB, ['F', 'H'], rc._EXPORTS)),  # pylint: disable=protected-access
                             {'F': b'EXP', 'H': b'ORP'})

    def test_unmatched_files_get_their_own_rows(self):
        path = os.path.join(self.dir, 'o.archive')
        with open(path, 'wb') as f:
            f.write(_archive(self.DATA))
        seen = []

        def fake_check_in(_source, data, _name, **_kw):
            seen.append(data)
            return f'REF-{data.decode()}'
        with mock.patch.object(rc, 'check_in_embedded_media', side_effect=fake_check_in):
            headers, rows, _ = rc.rocketChatServerUsers.__wrapped__(_Context(path))
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            users = [dict(zip(names, r)) for r in rows]
            self.assertEqual([u['Profile Picture'] for u in users if u['Username'] == 'alice'], ['REF-AVA'])
            orphan = [u for u in users if u['Record Origin'] == 'File only (no matching record)']
            self.assertEqual([(u['User ID'], u['Profile Picture']) for u in orphan], [('gone', 'REF-GON')])
            headers, rows, _ = rc.rocketChatServerDataExports.__wrapped__(_Context(path))
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            exports = {r['File ID']: r for r in (dict(zip(names, x)) for x in rows)}
            self.assertEqual((exports['F']['Record Origin'], exports['F']['Export File']), ('Live', 'REF-EXP'))
            self.assertEqual((exports['H']['Record Origin'], exports['H']['Export File'], exports['H']['User']),
                             ('File only (no matching record)', 'REF-ORP', 'alice'))


if __name__ == '__main__':
    unittest.main()
