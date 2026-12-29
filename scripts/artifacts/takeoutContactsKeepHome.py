__artifacts_v2__ = {
    "googleTakeoutContacts": {
        "name": "Google Contacts",
        "description": "Contact cards in the Contacts folder of a Google Takeout: name, phone numbers, email "
                       "addresses and the group they are in.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per contact card in the Contacts folder. The export repeats a contact in the file "
                 "of every group it is in. Cards with the same values in the reported columns are one row, "
                 "and Groups names the files that hold them. The type or label of a number or address is in "
                 "parentheses. The general types pref, voice and internet are left out. Name is empty for a "
                 "card that holds only an email address. Other Fields holds any other field of the card, such "
                 "as a birthday or web address. Nickname, Organization, Addresses, Note and Other Fields were "
                 "empty in the exports checked. Categories, photos and a revision time (REV) are not "
                 "reported. The cards in the exports checked have no times. Export Folder is the folder that "
                 "holds the Contacts folder, and usually holds one value when the input has one export.",
        "paths": ('*/Contacts/*/*.vcf',),
        "output_types": ['html', 'tsv', 'lava'],
        "multiline_columns": ["Phone Numbers", "Email Addresses", "Addresses", "Other Fields"],
        "artifact_icon": "address-book",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 6 rows",
            "mus2019_takeout": "Google Takeout | 2 rows",
            "mvs2020_takeout": "Google Takeout | 3 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 3 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 1 row",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleKeepNotes": {
        "name": "Google Keep",
        "description": "Notes in the Keep folder of a Google Takeout: title, text, when they were created and "
                       "edited, and their state.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per note file (.json) in the Keep folder. Times are stored as Unix microseconds. A "
                 "list note shows each item with [x] when it is checked; list notes were not available to "
                 "test. Labels, colors, sharing and attachments are not reported. Two versions of the notes "
                 "are in the export, and the .html one is not read. One export had one note.",
        "paths": ('*/Keep/*.json',),
        "output_types": "standard",
        "multiline_columns": ["Text"],
        "artifact_icon": "note",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 0 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 1 row",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleHomePlaces": {
        "name": "Google Home - Homes",
        "description": "Homes in the Google Home data of a Google Takeout: name, address, coordinates, time "
                       "zone, owners, rooms and devices.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per home in HomeApp.json. Created is stored as Unix seconds. Address, Latitude, "
                 "Longitude and Time Zone are what is stored for the home, not a position read from a device. "
                 "Owners lists the account addresses that own the home. Rooms and Devices names each room and "
                 "its devices, and is empty when the home has none. Devices are also in Google Home - "
                 "Devices. Device states and settings, the time an owner was added, and home nicknames are "
                 "not reported. Two exports had one home each.",
        "paths": ('*/Home App/HomeApp.json',),
        "output_types": "standard",
        "multiline_columns": ["Rooms and Devices"],
        "artifact_icon": "home",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 1 row",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 1 row",
            "mvs2025_takeout_20241129": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 0 rows",
            "mvs2026_takeout_personal": "Google Takeout | 0 rows",
            "mvs2026_takeout_work": "Google Takeout | 0 rows",
        },
    },
    "googleHomeDevices": {
        "name": "Google Home - Devices",
        "description": "Devices in the Google Home data of a Google Takeout: when each was added, by which account, its "
                       "model, room and home.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per device in HomeApp.json. Added is the create_time of the device, stored as Unix "
                 "seconds. Added By is its creator_emails field. Type is shown as stored. Device states, "
                 "settings and traits are not reported. One export had one device.",
        "paths": ('*/Home App/HomeApp.json',),
        "output_types": "standard",
        "artifact_icon": "device-speaker",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 1 row",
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
from datetime import datetime, timedelta, timezone

from scripts.artifacts.applePrivacyExport import _card_record, _components
from scripts.ilapfuncs import artifact_processor, logfunc

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_CONTACT_FIELDS = ('Name', 'NICKNAME', 'Phone Numbers', 'Email Addresses', 'Organization', 'Addresses', 'NOTE',
                   'CATEGORIES')


def _json(context, file_found, label):
    """The content of a JSON file, or None, named in the log, when it cannot be read."""
    try:
        with open(file_found, encoding='utf-8') as source:
            return json.load(source)
    except (OSError, ValueError) as error:
        logfunc(f'{label}: {context.get_relative_path(file_found)} not read: {type(error).__name__}')
        return None


def _seconds(value):
    """The time in a {'seconds': n} value."""
    seconds = (value or {}).get('seconds')
    return _EPOCH + timedelta(seconds=int(seconds)) if seconds else ''


@artifact_processor
def googleTakeoutContacts(context):
    cards = {}
    sources = []
    for file_found in sorted(str(path) for path in context.get_files_found()):
        name = os.path.basename(file_found)
        if name.startswith('.'):
            continue
        sources.append(file_found)
        export = os.path.dirname(os.path.dirname(os.path.dirname(context.get_relative_path(file_found))))
        with open(file_found, encoding='utf-8', errors='backslashreplace') as source:
            for _, properties in _components(source.read(), {'VCARD'}):
                card = _card_record(properties)
                # A contact is repeated in the file of every group it is in.
                key = (card.get('Name', ''), card.get('NICKNAME', ''), card.get('Phone Numbers', ''),
                       card.get('Email Addresses', ''), card.get('Organization', ''), card.get('Addresses', ''),
                       card.get('NOTE', ''), '\n'.join(f'{field}: {value}' for field, value in card.items()
                                                        if field not in _CONTACT_FIELDS))
                cards.setdefault((export, key), {})[os.path.splitext(name)[0]] = None
    data_list = [(*key, ', '.join(groups), export) for (export, key), groups in cards.items()]

    data_headers = ('Name', 'Nickname', 'Phone Numbers', 'Email Addresses', 'Organization', 'Addresses', 'Note', 'Other Fields',
                    'Groups', 'Export Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleKeepNotes(context):
    data_list = []
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        note = None if os.path.basename(file_found).startswith('.') else _json(context, file_found, 'Google Keep')
        if not isinstance(note, dict) or 'createdTimestampUsec' not in note:
            continue
        sources.append(file_found)
        text = note.get('textContent') or '\n'.join(
            f"[{'x' if item.get('isChecked') else ' '}] {item.get('text', '')}" for item in note.get('listContent', []))
        data_list.append((
            *(_EPOCH + timedelta(microseconds=int(note[name])) if note.get(name) else ''
              for name in ('createdTimestampUsec', 'userEditedTimestampUsec')),
            note.get('title', ''), text, *(str(note.get(name, '')) for name in ('isTrashed', 'isArchived', 'isPinned'))))

    data_headers = (('Created', 'datetime'), ('Edited', 'datetime'), 'Title', 'Text', 'Trashed', 'Archived', 'Pinned')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleHomePlaces(context):
    data_list = []
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        content = _json(context, file_found, 'Google Home')
        if not isinstance(content, dict):
            continue
        sources.append(file_found)
        for entry in content.get('Home App Data') or []:
            for home in entry.get('full_structures', []):
                structure = home.get('structure', {})
                place = structure.get('physical_location', {})
                point = place.get('geo_coordinate', {})
                rooms = []
                for room in home.get('rooms_and_devices', []):
                    devices = [' '.join(filter(None, (device.get('agent_device_names', {}).get('name'),
                                                      device.get('device_info', {}).get('model'))))
                               for device in room.get('devices', [])]
                    rooms.append(f"{room.get('room', {}).get('name', '')}: {', '.join(devices)}".strip(': '))
                data_list.append((
                    _seconds(structure.get('create_time')), structure.get('name', ''), place.get('description', ''),
                    point.get('lat_degrees', ''), point.get('lng_degrees', ''), str(place.get('time_zone', '')),
                    ', '.join(home.get('owner_emails', [])), '\n'.join(rooms)))

    data_headers = (('Created', 'datetime'), 'Home', 'Address', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
                    'Time Zone', 'Owners', 'Rooms and Devices')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def googleHomeDevices(context):
    data_list = []
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        content = _json(context, file_found, 'Google Home')
        if not isinstance(content, dict):
            continue
        sources.append(file_found)
        for entry in content.get('Home App Data') or []:
            for home in entry.get('full_structures', []):
                for room in home.get('rooms_and_devices', []):
                    for device in room.get('devices', []):
                        data_list.append((
                            _seconds(device.get('create_time')), device.get('agent_device_names', {}).get('name', ''),
                            device.get('device_info', {}).get('model', ''), str(device.get('type', '')),
                            room.get('room', {}).get('name', ''), home.get('structure', {}).get('name', ''),
                            ', '.join(device.get('creator_emails', []))))

    data_headers = (('Added', 'datetime'), 'Device', 'Model', 'Type', 'Room', 'Home', 'Added By')
    return data_headers, data_list, '\n'.join(sources)
