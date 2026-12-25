"""The text an artifact stores carries no markup of its own.

Each artifact here once built a cell with <br> or <table>, or escaped it, and the same value went
to LAVA and the TSV. Each is run through the wrapper on a file made for the test, and the value is
read back from the LAVA database, the TSV and the page.
"""
import base64
import csv
import html
import importlib
import json
import pathlib
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

import bencoding
from PIL import Image

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.ilapfuncs import OutputParameters  # pylint: disable=wrong-import-position

AMPERSAND = 'R&D <plans>'

REACTIONS = [{'reaction': 'A&B', 'actor': 'One <1>'}, {'reaction': 'C', 'actor': 'Two'}, {'reaction': 'D', 'actor': 'Three'}]


class PlainTextCellsTest(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.stored = []
        Context.clear()
        lavafuncs.initialize_lava(self.tmpdir, self.tmpdir, 'fs')
        self._saved_log_paths = {name: getattr(OutputParameters, name) for name in vars(OutputParameters)
                                 if name.startswith('screen_output_file_path')}
        self.output_params = OutputParameters(self.tmpdir)
        Context.set_output_params(self.output_params)
        patcher = mock.patch('scripts.ilapfuncs.logfunc')
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        for name, value in self._saved_log_paths.items():
            setattr(OutputParameters, name, value)
        lavafuncs.lava_db.close()
        lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        lavafuncs.lava_db_path = None
        Context.clear()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def source(self, relative):
        path = pathlib.Path(self.output_params.data_folder, relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def json_source(self, relative, value):
        path = self.source(relative)
        path.write_text(json.dumps(value), encoding='utf-8')
        return path

    def run_artifact(self, module_name, function_name, *paths, seeker=None):
        """The artifact's TSV rows, checked against LAVA, and its page."""
        module = importlib.import_module(f'scripts.artifacts.{module_name}')
        report_folder = pathlib.Path(self.output_params.output_folder_base, '_HTML', 'Probe Category')
        report_folder.mkdir(parents=True, exist_ok=True)
        seeker = seeker or types.SimpleNamespace(file_infos={}, directory=self.tmpdir)
        with mock.patch.object(module, 'logfunc', create=True):
            getattr(module, function_name)([str(path) for path in paths], str(report_folder), seeker, True)
        pages = list(pathlib.Path(self.tmpdir).rglob('*.temphtml'))
        exports = list(pathlib.Path(self.tmpdir).rglob('*.tsv'))
        self.assertEqual((len(pages), len(exports)), (1, 1))
        with open(exports[0], encoding='utf-8-sig', newline='') as handle:
            rows = list(csv.DictReader(handle, delimiter='\t'))
        lavafuncs.lava_db.commit()
        stored = lavafuncs.lava_db.execute(f'SELECT * FROM "{function_name.lower()}"').fetchall()
        self.assertEqual(len(stored), len(rows))
        self.stored = [[str(value) for value in tuple(row)] for row in stored]
        return rows, pages[0].read_text(encoding='utf-8')

    def assert_cell(self, rows, column, expected, page=None):
        """`expected` is in the TSV and in LAVA; the page shows it escaped, one line per <br>."""
        self.assertEqual(rows[0][column], expected)
        self.assertIn(expected, self.stored[0])
        if page is not None:
            self.assertIn(f"<td>{html.escape(expected).replace(chr(10), '<br>')}</td>", page)

    def torrent(self, info):
        path = self.source('Download/x.torrent')
        path.write_bytes(bencoding.bencode({b'info': {b'name': AMPERSAND.encode(), **info}}))
        return self.run_artifact('torrentData', 'torrentData', path)

    def test_torrent_files(self):
        rows, page = self.torrent({b'files': [{b'length': 10, b'path': [b'Docs', b'Sub', b'a & b.txt']},
                                              {b'length': 20, b'path': [b'c.txt']}]})
        self.assert_cell(rows, 'Path', 'Directory: Docs/Sub, File: a & b.txt, Length: 10\n'
                                       'Directory: , File: c.txt, Length: 20', page)

    def test_torrent_single_file(self):
        rows, page = self.torrent({b'length': 30})
        self.assert_cell(rows, 'Path', f'Directory: , File: {AMPERSAND}, Length: 30', page)

    def test_instagram_reactions(self):
        thread = {'participants': [{'name': 'One'}],
                  'messages': [{'sender_name': 'One', 'timestamp_ms': 1700000000000, 'content': 'x',
                                'reactions': REACTIONS}]}
        for folder, name in (('inbox', 'instagramMessages'), ('message_requests', 'instagramMessageReq')):
            with self.subTest(name):
                path = self.json_source(f'messages/{folder}/t/message_1.json', thread)
                rows, page = self.run_artifact(name, name, path)
                self.assert_cell(rows, 'Reactions', 'A&B - One <1>\nC - Two\nD - Three', page)
            self.tearDown()
            self.setUp()

    def test_facebook_requests_are_not_instagram(self):
        thread = {'participants': [{'name': 'One'}], 'messages': [
            {'sender_name': 'One', 'timestamp_ms': 1700000000000, 'content': 'x'}]}
        paths = [self.json_source(f'{root}/messages/message_requests/t/message_1.json', thread)
                 for root in ('fb/your_facebook_activity', 'ig')]
        rows, _ = self.run_artifact('instagramMessageReq', 'instagramMessageReq', *paths)
        self.assertEqual([row['Source File'].replace('\\', '/').split('/')[-5] for row in rows], ['ig'])

    def test_instagram_profile_changes(self):
        path = self.json_source('account_information/profile_changes.json', {'profile_profile_change': [
            {'title': 'Name', 'string_map_data': {'Changed': {'value': AMPERSAND, 'timestamp': 1700000000},
                                                  'New': {'value': None}}}]})
        rows, page = self.run_artifact('instagramProfchanges', 'instagramProfchanges', path)
        self.assert_cell(rows, 'Items', f'Changed - value - {AMPERSAND}\n'
                                        'Changed - timestamp - 2023-11-14 22:13:20+00:00\nNew - value - ', page)

    def test_facebook_reactions(self):
        path = self.json_source('your_facebook_activity/messages/inbox/t/message_1.json', {
            'participants': [{'name': 'One'}], 'title': 't',
            'messages': [{'sender_name': 'One', 'timestamp_ms': 1700000000000, 'content': 'x', 'reactions': REACTIONS}]})
        rows, page = self.run_artifact('facebookArchive', 'facebookArchiveMessages', path)
        self.assert_cell(rows, 'Reactions', 'One <1>: A&B\nTwo: C\nThree: D', page)

    def test_facebook_shared_link(self):
        path = self.json_source('your_facebook_activity/messages/message_requests/t/message_1.json', {
            'participants': [{'name': 'One'}], 'title': 't', 'messages': [
                {'sender_name': 'One', 'timestamp_ms': 1700000000000,
                 'share': {'link': 'https://example.com/?a=1&b=2', 'share_text': 'x'}},
                {'sender_name': 'One', 'timestamp_ms': 1700000001000, 'content': 'y'}]})
        rows, page = self.run_artifact('facebookArchive', 'facebookArchiveMessages', path)
        self.assert_cell(rows, 'Shared', 'link: https://example.com/?a=1&b=2\nshare_text: x', page)
        self.assertEqual(rows[1]['Shared'], '')

    def test_icloud_exif(self):
        exif = Image.Exif()
        exif[305], exif[271] = 'made up', AMPERSAND
        photo = self.source('r/cloudphotolibrary/a.HEIC')
        photo.write_bytes(b'not decoded')
        path = self.json_source('r/cloudphotolibrary/Metadata.txt', [
            {'fields': {'filenameEnc': base64.b64encode(b'a.HEIC').decode(), 'originalCreationDate': 1700000000000}}])
        with mock.patch('heicreader.raw_exif', return_value=exif.tobytes()):
            rows, page = self.run_artifact('icloudReturnsphotolibrary', 'icloudReturnsphotolibrary', path, photo)
        self.assert_cell(rows, 'Exif', f'Software: made up\nManufacturer: {AMPERSAND}', page)

    def test_kik_abuse_report(self):
        path = self.source('logs/x_abuse')
        path.write_text('-------Report by one at (2023-11-14 22:13:20 UTC)\nfirst & <1>\nsecond\n'
                        '-------Report by two at (2023-11-15 22:13:20 -0500)-------\n'
                        '-------Report by three at (2023-11-16 22:13:20)\nthird\n', encoding='utf-8')
        rows, page = self.run_artifact('kikReturns', 'kikAbuseReport', path)
        self.assert_cell(rows, 'Data', 'first & <1>\nsecond', page)
        self.assertEqual([row['Data'] for row in rows], ['first & <1>\nsecond', '', 'third'])
        self.assertEqual([(row['Report Time (as stored)'], row['Report From']) for row in rows], [
            ('(2023-11-14 22:13:20 UTC)', 'one'), ('(2023-11-15 22:13:20 -0500)-------', 'two'),
            ('(2023-11-16 22:13:20)', 'three')])
        self.assertEqual(rows[0]['Report Header (as stored)'], '-------Report by one at (2023-11-14 22:13:20 UTC)')

    def test_kik_picture_url(self):
        path = self.source('package/subscriber-data-x_1.pdf')
        path.write_bytes(b'')
        url = 'http://profilepics.kik.com/a?x=1&y=2.jpg'
        with mock.patch('scripts.artifacts.kik._get_pdf_text', return_value=f'{url}\n'):
            rows, page = self.run_artifact('kik', 'kik_subscriber_pics', path)
        self.assert_cell(rows, 'Profile Pic URL', url, page)

    def test_semantic_waypoints(self):
        path = self.json_source('Location History/Semantic Location History/2023/2023_MAY.json', {'timelineObjects': [
            {'activitySegment': {'startLocation': {'latitudeE7': 10000000, 'longitudeE7': 20000000},
                                 'endLocation': {'latitudeE7': 30000000, 'longitudeE7': 40000000},
                                 'waypointPath': {'waypoints': [{'latE7': 50000000, 'lngE7': 60000000}]}}}]})
        rows, page = self.run_artifact('semanticLocbymonth', 'semanticLocationsMonthActivity', path)
        self.assert_cell(rows, 'Waypoints', '1.0,2.0\n3.0,4.0\n5.0,6.0', page)

    def test_synchronoss_recipients(self):
        for name, direction in (('synchronoss_messages', 'in'), ('synchronoss_mms_received', 'in'),
                                ('synchronoss_mms_sent', 'out')):
            with self.subTest(name):
                path = self.source('messages/20231114.csv')
                path.write_text('Date,Type,Direction,Sender,Recipients,Body,Attachments,Message ID\n'
                                f'2023-11-14T22:13:20Z,mms,{direction},a,b & <1>;c,x,p.jpg,1\n', encoding='utf-8')
                rows, page = self.run_artifact('synchronoss', name, path)
                self.assert_cell(rows, 'Recipients', 'b & <1>\nc', page)
            self.tearDown()
            self.setUp()

    def test_discord_channels(self):
        path = self.json_source('servers/1.json', {'name': 's', 'channels': {'1': AMPERSAND, '2': 'general'}})
        rows, page = self.run_artifact('discordReturnsser', 'discordReturnsser', path)
        self.assert_cell(rows, 'Channels', f'1: {AMPERSAND}\n2: general', page)

    def test_google_chat_members(self):
        path = self.json_source('Google Chat/Groups/g/messages.json', {'messages': [
            {'created_date': 'Tuesday, 7 February 2021 at 17:13:43 UTC', 'text': 'x', 'creator': {'name': 'One'}}]})
        self.json_source('Google Chat/Groups/g/group_info.json', {'name': 'g', 'members': [
            {'name': 'One & <1>', 'email': 'a@example.com'}, {'name': 'Two', 'email': 'b@example.com'}]})
        rows, page = self.run_artifact('googleChat', 'googleChat', path)
        self.assert_cell(rows, 'Group Members', 'One & <1> - a@example.com\nTwo - b@example.com', page)


if __name__ == '__main__':
    unittest.main()
