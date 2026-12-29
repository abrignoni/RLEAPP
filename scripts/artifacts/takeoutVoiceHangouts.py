__artifacts_v2__ = {
    "googleVoiceCalls": {
        "name": "Google Voice - Calls",
        "description": "Calls and voicemails in the Google Voice folder of a Google Takeout: time, type, "
                       "number, duration, transcript and recording.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per call or voicemail page of Voice/Calls. Times are stored with their offset from "
                 "UTC and are shown in UTC. Type is the list of labels on the page, such as Placed, Received, "
                 "Missed or Voicemail. Phone Number is the other party. Transcript is Google's automatic "
                 "transcript of a voicemail and can be wrong. Recording is the audio file with the same name "
                 "as the page. User Deleted is shown as stored and can hold one value on every row. One "
                 "export had this data.",
        "paths": ('*/Voice/Calls/*',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 18 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleVoiceMessages": {
        "name": "Google Voice - Messages",
        "description": "Text messages in the Google Voice folder of a Google Takeout: time, sender, number, "
                       "text and media.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per message of the text message pages of Voice/Calls. Times are stored with their "
                 "offset from UTC and are shown in UTC. Sender is the name on the page; Me is the owner of "
                 "the account. Conversation comes from the name of the page's file and Conversation Key adds "
                 "the export folder and the other party's number, so that two contacts with one name stay "
                 "apart. Both hold one value when there is one conversation. Media is the picture that the "
                 "message names. Other kinds of attachment are not read. Group conversations and other kinds "
                 "of page were not available to test. One export had this data.",
        "paths": ('*/Voice/Calls/*',),
        "output_types": "standard",
        "multiline_columns": ["Message"],
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Conversation",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender",
                "textColumn": "Message",
                "mediaColumn": "Media",
            }
        },
        "artifact_icon": "message",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 7 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleVoiceNumbers": {
        "name": "Google Voice - Phone Numbers",
        "description": "Phone numbers in the Phones.vcf file of the Google Voice folder of a Google Takeout.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per phone number in Phones.vcf. Label is the label or type of the number in the "
                 "file. The numbers belong to the Voice account; the file does not say which phone was used "
                 "for a call or message. One export had this data.",
        "paths": ('*/Voice/Phones.vcf',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "phone-check",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 2 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleHangouts": {
        "name": "Google Hangouts - Messages",
        "description": "Messages in the Hangouts file of a Google Takeout: time, direction, sender, "
                       "conversation, text and links.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per message of Hangouts.json. Times are stored as Unix microseconds. Direction "
                 "compares the sender with the participant whose own state the conversation holds, taken as "
                 "the owner of the export. Sender and Conversation use the names in the participant list, or "
                 "the conversation's own name. Attachments gives the file name and type, or the meeting "
                 "address, that an attachment describes. The pictures themselves are not in Hangouts.json. In "
                 "the export checked, 4 of 5 attachments described a picture and one held a meeting address. "
                 "Events that are not messages are counted in the run log. One export had this data.",
        "paths": ('*/Hangouts/Hangouts.json',),
        "output_types": "standard",
        "multiline_columns": ["Message", "Links", "Attachments"],
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "conversationLabelColumn": "Conversation",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
            }
        },
        "artifact_icon": "message-circle",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 28 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
}

import json
import os
import re
from datetime import datetime, timedelta, timezone

import bs4

from scripts.artifacts.applePrivacyExport import _card_record, _components
from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _json(context, file_found, label):
    """The content of a JSON file, or None, named in the log, when it cannot be read."""
    try:
        with open(file_found, encoding='utf-8') as source:
            return json.load(source)
    except (OSError, ValueError) as error:
        logfunc(f'{label}: {context.get_relative_path(file_found)} not read: {type(error).__name__}')
        return None


def _time(tag):
    """The UTC time in the title of a Voice time tag, which carries its offset."""
    text = tag.get('title', '') if tag else ''
    try:
        return datetime.fromisoformat(text).astimezone(timezone.utc)
    except ValueError:
        return text


def _text(tag):
    return ' '.join(tag.get_text().split()) if tag else ''


def _body(tag):
    """The text of a message, with its line breaks."""
    if not tag:
        return ''
    return ''.join('\n' if node.name == 'br' else str(node) for node in tag.descendants
                   if node.name == 'br' or isinstance(node, bs4.NavigableString)).strip()


def _number(tag):
    link = tag.select_one('a.tel') if tag else None
    return link.get('href', '')[len('tel:'):] if link else ''


def _voice_pages(context):
    """(path, page) for the pages of Voice/Calls."""
    for file_found in sorted(str(path) for path in context.get_files_found()):
        if file_found.endswith('.html') and not os.path.basename(file_found).startswith('.'):
            with open(file_found, encoding='utf-8', errors='backslashreplace') as page:
                yield file_found, bs4.BeautifulSoup(page.read(), 'html.parser')


def _beside(files, folder, name):
    """The staged file with this name, whatever its extension, that is not a page."""
    stem = os.path.join(folder, name)
    return next((path for path in sorted(files) if os.path.splitext(path)[0] == stem and not path.endswith('.html')),
                None) if name else None


@artifact_processor
def googleVoiceCalls(context):
    data_list = []
    sources = []
    files = {str(path) for path in context.get_files_found()}
    for file_found, page in _voice_pages(context):
        call = page.select_one('.haudio')
        if not call:
            continue
        sources.append(file_found)
        name = os.path.splitext(os.path.basename(file_found))[0]
        party = call.select_one('.contributor')
        recording = _beside(files, os.path.dirname(file_found), name)
        deleted = _text(call.select_one('.deletedStatusContainer'))
        data_list.append((
            _time(call.select_one('.published')), ', '.join(_text(tag) for tag in call.select('.tags a')),
            _text(party.select_one('.fn')) if party else '', _number(party), _text(call.select_one('.duration')).strip('()'),
            _text(call.select_one('.full-text')), check_in_media(recording, name) if recording else '',
            deleted.partition(':')[2].strip()))

    data_headers = (('Timestamp', 'datetime'), 'Type', 'Contact', ('Phone Number', 'phonenumber'), 'Duration',
                    'Transcript', ('Recording', 'media'), 'User Deleted')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleVoiceMessages(context):
    data_list = []
    sources = []
    files = {str(path) for path in context.get_files_found()}
    threads = []
    numbers = {}
    for file_found, page in _voice_pages(context):
        messages = page.select('.hChatLog .message')
        if not messages:
            continue
        sources.append(file_found)
        folder = os.path.dirname(file_found)
        name = os.path.splitext(os.path.basename(file_found))[0]
        title = re.split(r' - (?:Text|Group Conversation) - ', name)[0]
        other = tuple(sorted({_number(message) for message in messages
                              if _text(message.select_one('.sender .fn')) != 'Me'}))
        numbers.setdefault((folder, title), set()).add(other)
        rows = []
        for message in messages:
            sender = message.select_one('.sender')
            media = [_beside(files, folder, image.get('src', '')) for image in message.select('img')]
            rows.append((
                _time(message.select_one('.dt')), _text(sender.select_one('.fn')) if sender else '', title,
                _body(message.select_one('q')), [check_in_media(path, os.path.basename(path)) for path in media if path] or '',
                _number(message)))
        export = os.path.dirname(os.path.dirname(os.path.dirname(context.get_relative_path(file_found))))
        threads.append((folder, title, name, export, other, rows))
    for folder, title, name, export, other, rows in threads:
        # A page with only the owner's messages has no other number. It takes the one its name has on the
        # other pages, and stays on its own when there is none or more than one.
        known = numbers[folder, title] - {()}
        if not other:
            other = next(iter(known)) if len(known) == 1 else (name,)
        key = ' '.join(filter(None, (export, title, *other)))
        data_list.extend((*row, key) for row in rows)

    data_headers = (('Timestamp', 'datetime'), 'Sender', 'Conversation', 'Message', ('Media', 'media'),
                    ('Sender Number', 'phonenumber'), 'Conversation Key')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleVoiceNumbers(context):
    data_list = []
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        sources.append(file_found)
        with open(file_found, encoding='utf-8', errors='backslashreplace') as source:
            for _, properties in _components(source.read(), {'VCARD'}):
                for number in _card_record(properties).get('Phone Numbers', '').split('\n'):
                    match = re.fullmatch(r'(.*?)(?: \((.*)\))?', number)
                    if match[1]:
                        data_list.append((match[1], match[2] or ''))

    data_headers = (('Phone Number', 'phonenumber'), 'Label')
    return data_headers, data_list, '\n'.join(sources)


def _attachment(attachment):
    """The file name and type, or the meeting address, that a Hangouts attachment describes."""
    data = attachment.get('embed_item', {}).get('dynamite_message_metadata', {})
    upload = data.get('upload_metadata', {})
    parts = (upload.get('content_name'), upload.get('content_type'), data.get('video_call_metadata', {}).get('meeting_url'))
    return ' '.join(filter(None, parts)) or ', '.join(attachment.get('embed_item', {}).get('type', []))


@artifact_processor
def googleHangouts(context):
    data_list = []
    sources = []
    other = 0
    for file_found in context.get_files_found():
        file_found = str(file_found)
        content = _json(context, file_found, 'Google Hangouts')
        if not isinstance(content, dict):
            continue
        sources.append(file_found)
        for thread in content.get('conversations', []):
            details = thread.get('conversation', {}).get('conversation', {})
            owner = details.get('self_conversation_state', {}).get('self_read_state', {}).get('participant_id', {}).get('gaia_id')
            people = {person.get('id', {}).get('gaia_id'): person.get('fallback_name', '')
                      for person in details.get('participant_data', [])}
            name = details.get('name') or ', '.join(filter(None, people.values()))
            for event in thread.get('events', []):
                if 'chat_message' not in event:
                    other += 1
                    continue
                message = event['chat_message'].get('message_content', {})
                parts = message.get('segment', [])
                sender = event.get('sender_id', {}).get('gaia_id')
                data_list.append((
                    _EPOCH + timedelta(microseconds=int(event['timestamp'])),
                    ('Sent' if sender == owner else 'Received') if owner else '', people.get(sender) or sender, name,
                    ''.join('\n' if part.get('type') == 'LINE_BREAK' else part.get('text', '') for part in parts),
                    '\n'.join(dict.fromkeys(part['link_data'].get('link_target', '') for part in parts if part.get('link_data'))),
                    '\n'.join(map(_attachment, message.get('attachment', []))), details.get('type', ''), details.get('id', {}).get('id', '')))
    if other:
        logfunc(f'Google Hangouts: {other} events that are not messages are not reported')

    data_headers = (('Timestamp', 'datetime'), 'Direction', 'Sender', 'Conversation', 'Message', 'Links', 'Attachments',
                    'Conversation Type', 'Conversation ID')
    return data_headers, data_list, '\n'.join(sources)
