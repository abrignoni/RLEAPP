"""Google Photos, Voice, Hangouts, Contacts, Keep and Home files of a Google Takeout."""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import takeoutContactsKeepHome, takeoutGooglePhotos, takeoutVoiceHangouts

WHEN = datetime(2001, 2, 3, 4, 5, 6, tzinfo=timezone.utc)
SECONDS = 981173106


def run(module, function, files):
    """Rows of an artifact, as dicts, over {path: content}."""
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, content in files.items():
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content if isinstance(content, str) else json.dumps(content), encoding='utf-8')
            paths.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=lambda path: Path(path).relative_to(folder).as_posix())
        media = mock.patch.object(module, 'check_in_media', create=True, side_effect=lambda path, name: Path(path).name)
        with media, mock.patch.object(module, 'logfunc'):
            headers, rows, _ = getattr(module, function).__wrapped__(context)
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows]


class PhotosTests(unittest.TestCase):
    def test_location_folder_and_media(self):
        item = {'title': 'a.jpg', 'photoTakenTime': {'timestamp': str(SECONDS)},
                'geoData': {'latitude': 1.5, 'longitude': -2.5, 'altitude': 3.0},
                'googlePhotosOrigin': {'mobileUpload': {'deviceFolder': {'localFolderName': 'App'}, 'deviceType': 'X'}}}
        folder = 'Takeout/Google Photos/Trip/'
        rows = run(takeoutGooglePhotos, 'takeoutGooglePhotos', {
            f'{folder}a.jpg.json': item, f'{folder}a.jpg': 'x', f'{folder}metadata.json': {'title': 'Trip'},
            f'{folder}long.jpg.json': dict(item, title='longer.jpg', geoData={'latitude': 0.0, 'longitude': 0.0}),
            f'{folder}long.jpg': 'x'})
        self.assertEqual([(row['Timestamp'], row['Media'], row['Latitude'], row['Longitude'], row['Device Folder'],
                           row['Folder']) for row in rows],
                         [(WHEN, 'a.jpg', 1.5, -2.5, 'App', 'Trip'), (WHEN, 'long.jpg', '', '', 'App', 'Trip')])


    def test_each_item_gets_its_own_file(self):
        def item(title):
            return {'title': title, 'photoTakenTime': {'timestamp': str(SECONDS)}}
        folder = 'Takeout/Google Photos/Trip/'
        long = 'x' * 60 + '.jpg'
        rows = run(takeoutGooglePhotos, 'takeoutGooglePhotos', {
            f'{folder}a.jpg.json': item('a.jpg'), f'{folder}a.jpg(1).json': item('a.jpg'),
            f'{folder}a.jpg(2).json': item('a.jpg'), f'{folder}{long[:46]}.json': item(long), f'{folder}{long[:46]}(1).json': item(long),
            f'{folder}b.json': item('b'),
            **{f'{folder}{name}': 'x' for name in ('a.jpg', 'a(1).jpg', 'a-edited.jpg', long[:47] + '.jpg',
                                                      long[:47] + '(1).jpg', 'b.jpg')}})
        self.assertEqual([(row['Title'], row['Media'], bool(row['Timestamp'])) for row in rows], [
            ('a.jpg', 'a(1).jpg', True), ('a.jpg', '', True), ('a.jpg', 'a.jpg', True), ('b', 'b.jpg', True),
            (long, long[:47] + '(1).jpg', True), (long, long[:47] + '.jpg', True), ('a-edited.jpg', 'a-edited.jpg', False)])


class VoiceHangoutsTests(unittest.TestCase):
    TIME = '<abbr class="{}" title="2001-02-02T23:05:06.000-05:00">x</abbr>'
    PARTY = '<a class="tel" href="tel:+15550100"><span class="fn">Friend</span></a>'

    def test_voicemail(self):
        page = ('<div class="haudio"><div class="contributor vcard">' + self.PARTY + '</div>' + self.TIME.format('published')
                + '<span class="full-text">Hello</span><abbr class="duration">(00:00:09)</abbr><div class="tags">Labels: '
                '<a rel="tag">Voicemail</a></div><div class="deletedStatusContainer">User Deleted: False</div></div>')
        name = 'Takeout/Voice/Calls/Friend - Voicemail - 1'
        rows = run(takeoutVoiceHangouts, 'googleVoiceCalls', {f'{name}.html': page, f'{name}.mp3': 'x'})
        self.assertEqual([tuple(row.values()) for row in rows],
                         [(WHEN, 'Voicemail', 'Friend', '+15550100', '00:00:09', 'Hello', f'{Path(name).name}.mp3', 'False')])

    def test_text_message(self):
        page = ('<div class="hChatLog"><div class="message">' + self.TIME.format('dt') + '<cite class="sender">' + self.PARTY
                + '</cite><q>Hi<br>you</q><div><img src="Friend - Text - 1-1"></div></div></div>')
        name = 'Takeout/Voice/Calls/Friend - Text - 1'
        rows = run(takeoutVoiceHangouts, 'googleVoiceMessages', {f'{name}.html': page, f'{name}-1.jpg': 'x'})
        self.assertEqual([tuple(row.values()) for row in rows],
                         [(WHEN, 'Friend', 'Friend', 'Hi\nyou', ['Friend - Text - 1-1.jpg'], '+15550100', 'Takeout Friend +15550100')])

    def test_conversations_with_one_name(self):
        def page(name, number):
            return ('<div class="hChatLog"><div class="message">' + self.TIME.format('dt') + '<cite class="sender"><a class="tel" '
                    f'href="tel:{number}"><span class="fn">{name}</span></a></cite><q>x</q></div></div>')
        rows = run(takeoutVoiceHangouts, 'googleVoiceMessages', {
            'one/Voice/Calls/A - Text - 1.html': page('A', '+1'), 'one/Voice/Calls/A - Text - 2.html': page('Me', '+9'),
            'two/Voice/Calls/A - Text - 1.html': page('A', '+1'), 'two/Voice/Calls/A - Text - 2.html': page('A', '+2'),
            'two/Voice/Calls/A - Text - 3.html': page('Me', '+9')})
        self.assertEqual([row['Conversation Key'] for row in rows], ['one A +1', 'one A +1', 'two A +1', 'two A +2', 'two A A - Text - 3'])

    def test_voice_numbers(self):
        card = 'BEGIN:VCARD\nFN:\nitem1.TEL:+15550100\nitem1.X-ABLabel:Google Voice\nTEL;TYPE=CELL:+15550101\nEND:VCARD\n'
        rows = run(takeoutVoiceHangouts, 'googleVoiceNumbers', {'Takeout/Voice/Phones.vcf': card})
        self.assertEqual([tuple(row.values()) for row in rows], [('+15550100', 'Google Voice'), ('+15550101', 'CELL')])

    def test_hangouts(self):
        def event(sender):
            return {'timestamp': str(SECONDS * 10**6), 'sender_id': {'gaia_id': sender}, 'chat_message': {
                'message_content': {'segment': [{'type': 'TEXT', 'text': 'a'}, {'type': 'LINE_BREAK'}, {
                    'type': 'LINK', 'text': 'b', 'link_data': {'link_target': 'https://example.com/'}}],
                    'attachment': [{'embed_item': {'dynamite_message_metadata': {'upload_metadata': {
                        'content_name': 'a.jpg', 'content_type': 'image/jpeg'}}}}]}}}
        details = {'id': {'id': 'c'}, 'type': 'GROUP',
                   'self_conversation_state': {'self_read_state': {'participant_id': {'gaia_id': '1'}}},
                   'participant_data': [{'id': {'gaia_id': '1'}, 'fallback_name': 'Me'},
                                        {'id': {'gaia_id': '2'}, 'fallback_name': 'You'}]}
        rows = run(takeoutVoiceHangouts, 'googleHangouts', {'Takeout/Hangouts/Hangouts.json': {'conversations': [
            {'conversation': {'conversation': details}, 'events': [event('1'), event('2'), {'event_type': 'ADD_USER'}]}]}})
        self.assertEqual([row['Attachments'] for row in rows], ['a.jpg image/jpeg'] * 2)
        self.assertEqual([tuple(row.values())[:6] for row in rows],
                         [(WHEN, 'Sent', 'Me', 'Me, You', 'a\nb', 'https://example.com/'),
                          (WHEN, 'Received', 'You', 'Me, You', 'a\nb', 'https://example.com/')])


class PersonalTests(unittest.TestCase):
    def test_a_contact_in_two_groups_is_one_row(self):
        card = 'BEGIN:VCARD\r\nVERSION:3.0\r\nFN:A B\r\nTEL;TYPE=CELL:1\r\nitem1.EMAIL:a@example.com\r\nBDAY:2001-02-03\r\nEND:VCARD\r\n'
        rows = run(takeoutContactsKeepHome, 'googleTakeoutContacts', {
            'Takeout/Contacts/All Contacts/All Contacts.vcf': card, 'Takeout/Contacts/My Contacts/My Contacts.vcf': card})
        self.assertEqual([(row['Name'], row['Phone Numbers'], row['Email Addresses'], row['Other Fields'],
                           row['Groups'], row['Export Folder']) for row in rows],
                         [('A B', '1 (CELL)', 'a@example.com', 'BDAY: 2001-02-03', 'All Contacts, My Contacts', 'Takeout')])

    def test_keep(self):
        note = {'createdTimestampUsec': SECONDS * 10**6, 'title': 'T', 'isTrashed': False,
                'listContent': [{'text': 'a', 'isChecked': True}, {'text': 'b', 'isChecked': False}]}
        rows = run(takeoutContactsKeepHome, 'googleKeepNotes', {'Takeout/Keep/a.json': note, 'Takeout/Keep/Labels.json': {}})
        self.assertEqual([tuple(row.values()) for row in rows], [(WHEN, '', 'T', '[x] a\n[ ] b', 'False', '', '')])

    def test_home(self):
        home = {'owner_emails': ['a@example.com'], 'structure': {
            'name': 'Home', 'create_time': {'seconds': SECONDS},
            'physical_location': {'description': 'Street', 'geo_coordinate': {'lat_degrees': 1.5, 'lng_degrees': -2.5}}},
                'rooms_and_devices': [{'room': {'name': 'Den'}, 'devices': [
                    {'agent_device_names': {'name': 'Speaker'}, 'device_info': {'model': 'M'}, 'type': 'T',
                     'create_time': {'seconds': SECONDS}, 'creator_emails': ['b@example.com']}]}]}
        rows = run(takeoutContactsKeepHome, 'googleHomePlaces', {
            'Takeout/Home App/HomeApp.json': {'Home App Data': [{'full_structures': [home]}]}, 'x/Home App/HomeApp.json': '['})
        self.assertEqual([tuple(row.values()) for row in rows],
                         [(WHEN, 'Home', 'Street', 1.5, -2.5, '', 'a@example.com', 'Den: Speaker M')])
        rows = run(takeoutContactsKeepHome, 'googleHomeDevices', {
            'Takeout/Home App/HomeApp.json': {'Home App Data': [{'full_structures': [home]}]}})
        self.assertEqual([tuple(row.values()) for row in rows],
                         [(WHEN, 'Speaker', 'M', 'T', 'Den', 'Home', 'b@example.com')])


if __name__ == '__main__':
    unittest.main()
