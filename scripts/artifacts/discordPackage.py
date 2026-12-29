__artifacts_v2__ = {
    "discordPackageMessages": {
        "name": "Discord Data Package - Messages",
        "description": "Messages in a data package downloaded from a Discord account: time, text, attachments and "
                       "channel.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Discord",
        "notes": "Read from the package a user downloads from Discord. Its layout differs from the legal "
                 "return read by the other Discord artifacts. One package from January 2024 was available to "
                 "test. One row per row of messages.csv. Times are stored in UTC. The file has no sender "
                 "field. All 14 messages in the package checked have the same ID as a send_message event of "
                 "the account owner. Messages of other people were not seen in it. Attachments holds links; "
                 "the files are not in the package. Channel is the name in messages/index.json and Recipient "
                 "IDs come from channel.json. Channel, Channel ID and Recipient IDs hold one value when there "
                 "is one channel. Account and Account ID hold one value for each package.",
        "paths": ('*/messages/c*/messages.csv', '*/messages/c*/channel.json', '*/messages/index.json',
                  '*/account/user.json'),
        "output_types": "standard",
        "multiline_columns": ["Attachments"],
        "artifact_icon": "message-circle",
        "sample_data": {
            "mvs2024_discord": "Discord data package | 14 rows",
        },
    },
    "discordPackageEvents": {
        "name": "Discord Data Package - Activity Events",
        "description": "Events in the activity logs of a Discord data package: time, event, IP address, city, internet "
                       "provider, operating system and client.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Discord",
        "notes": "Read from the package a user downloads from Discord. Its layout differs from the legal "
                 "return read by the other Discord artifacts. One package from January 2024 was available to "
                 "test. One row per event of the files in the activity folder. Times are stored in UTC. "
                 "Discord writes many events to several logs, each time with its own event ID. Entries of "
                 "different logs that are equal in every column shown are one row, and Logs names the logs. "
                 "Equal entries of one log stay separate rows. In the package checked 859 entries gave 597 "
                 "rows. When one log has fewer fields than another, one event can still give two rows. Event "
                 "is Discord's own name for the event and its meaning is not established here. Some events, "
                 "such as emails sent by Discord, are not actions of the user. Details holds selected fields, "
                 "such as action, email address, phone number, old and new names, device model, mobile "
                 "carrier and user agent, when the event has them. Many other fields are not reported. City, "
                 "Region, Country, Time Zone and Internet Provider are what Discord recorded with the event. "
                 "How Discord derived them is not established, so they should not be read as device "
                 "positions. An IP address does not show who used the account. Account ID holds one value for "
                 "each package.",
        "paths": ('*/activity/*/events-*.json',),
        "output_types": "standard",
        "multiline_columns": ["Details"],
        "artifact_icon": "activity",
        "sample_data": {
            "mvs2024_discord": "Discord data package | 597 rows",
        },
    },
    "discordPackageSessions": {
        "name": "Discord Data Package - Sessions",
        "description": "Login sessions listed in the account file of a Discord data package: created, last used and "
                       "expiry time, IP address, operating system and platform.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Discord",
        "notes": "Read from the package a user downloads from Discord. Its layout differs from the legal "
                 "return read by the other Discord artifacts. One package from January 2024 was available to "
                 "test. One row per session in the user_sessions list of account/user.json. Times are stored "
                 "in UTC. Last Used is Discord's approx_last_used_time field. MFA and Soft Deleted are shown "
                 "as stored and what they mean is not established here. Account and Account ID hold one value "
                 "for each package.",
        "paths": ('*/account/user.json',),
        "output_types": "standard",
        "artifact_icon": "login",
        "sample_data": {
            "mvs2024_discord": "Discord data package | 2 rows",
        },
    },
    "discordPackageRelationships": {
        "name": "Discord Data Package - Relationships",
        "description": "Other users listed under relationships in the account file of a Discord data package.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Discord",
        "notes": "Read from the package a user downloads from Discord. Its layout differs from the legal "
                 "return read by the other Discord artifacts. One package from January 2024 was available to "
                 "test. One row per entry of the relationships list in account/user.json. Times are stored in "
                 "UTC. Type is a number whose meaning is not established here, so a row does not show that "
                 "the user is a friend. Nickname is empty when none is stored. Account and Account ID hold "
                 "one value for each package.",
        "paths": ('*/account/user.json',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "mvs2024_discord": "Discord data package | 1 row",
        },
    },
    "discordPackageAccount": {
        "name": "Discord Data Package - Account",
        "description": "Account fields in the account file of a Discord data package, such as user ID, username, email "
                       "address, phone and IP address.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "none",
        "category": "Discord",
        "notes": "Read from the package a user downloads from Discord. Its layout differs from the legal "
                 "return read by the other Discord artifacts. One package from January 2024 was available to "
                 "test. One row per field of account/user.json that holds a single value. Fields with no "
                 "value, and the lists and settings, are not shown. The IP address is the one stored in the "
                 "file; the file does not say when it was used. Account and Account ID hold one value for "
                 "each package. Package Folder is the folder that holds the package, and is empty on every "
                 "row when the package is the whole input. The avatar image, the servers folder and the "
                 "activities folders of the package are not read.",
        "paths": ('*/account/user.json',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "mvs2024_discord": "Discord data package | 11 rows",
        },
    }
}

import csv
import json
import os
from collections import Counter
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

_DETAILS = ('action', 'type', 'step', 'from_step', 'to_step', 'settings_type', 'screen_name', 'url', 'email_type', 'email',
            'phone_number', 'old_email', 'new_email', 'old_username', 'new_username', 'old_display_name',
            'new_display_name', 'device_manufacturer', 'device_model', 'mobile_network_type', 'carrier_name',
            'browser_user_agent')


def _utc(text):
    """The UTC time of an ISO 8601 value with an offset, or the text itself."""
    text = str(text or '').strip('"')
    try:
        when = datetime.fromisoformat(text.replace('Z', '+00:00'))
    except ValueError:
        return text
    return when.astimezone(timezone.utc) if when.tzinfo else text


def _json(context, file_found):
    """The content of a JSON file, or None, named in the log, when it cannot be read."""
    try:
        with open(file_found, encoding='utf-8') as source:
            return json.load(source)
    except (OSError, ValueError) as error:
        logfunc(f'Discord Data Package: {context.get_relative_path(file_found)} not read: {type(error).__name__}')
        return None


def _accounts(context):
    """(path, content) of the account files that are Discord's."""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) == 'user.json':
            user = _json(context, file_found)
            if isinstance(user, dict) and 'id' in user and 'username' in user:
                yield file_found, user


def _package(file_found, levels):
    """The folder of the package a file belongs to."""
    for _ in range(levels):
        file_found = os.path.dirname(file_found)
    return file_found


@artifact_processor
def discordPackageMessages(context):
    data_list = []
    sources = []
    owners = {_package(path, 2): user for path, user in _accounts(context)}
    files = {str(path) for path in context.get_files_found()}
    names = {}
    for file_found in sorted(files):
        if os.path.basename(file_found) != 'messages.csv':
            continue
        sources.append(file_found)
        folder = os.path.dirname(file_found)
        package = _package(file_found, 3)
        details = os.path.join(folder, 'channel.json')
        channel = (_json(context, details) if details in files else None) or {}
        if package not in names:
            index = os.path.join(package, 'messages', 'index.json')
            names[package] = (_json(context, index) if index in files else None) or {}
        channel_id = str(channel.get('id') or os.path.basename(folder)[1:])
        owner = owners.get(package, {})
        with open(file_found, encoding='utf-8', errors='backslashreplace', newline='') as source:
            for row in csv.DictReader(source):
                data_list.append((
                    _utc(row.get('Timestamp')), row.get('Contents', ''), '\n'.join((row.get('Attachments') or '').split()),
                    names[package].get(channel_id) or '', channel_id, ', '.join(map(str, channel.get('recipients', []))),
                    row.get('ID', ''), owner.get('username', ''), str(owner.get('id', ''))))

    data_headers = (('Timestamp', 'datetime'), 'Message', 'Attachments', 'Channel', 'Channel ID', 'Recipient IDs',
                    'Message ID', 'Account', 'Account ID')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def discordPackageEvents(context):
    events = {}
    seen = Counter()
    sources = []
    unread = 0
    fields = ('ip', 'city', 'region_code', 'country_code', 'isp', 'time_zone', 'os', 'os_version', 'browser', 'device')
    for file_found in context.get_files_found():
        file_found = str(file_found)
        sources.append(file_found)
        folder = os.path.dirname(file_found)
        log = os.path.basename(folder)
        package = _package(file_found, 3)
        with open(file_found, encoding='utf-8', errors='backslashreplace') as source:
            for line in source:
                if not line.strip():
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    unread += 1
                    continue
                key = (_utc(event.get('timestamp')), event.get('event_type', ''),
                       *(str(event.get(field) or '') for field in fields),
                       '\n'.join(f'{field}: {event[field]}' for field in _DETAILS
                                 if event.get(field) not in (None, '', 'null')),
                       str(event.get('channel') or event.get('channel_id') or ''), str(event.get('message_id') or ''),
                       str(event.get('user_id') or ''))
                # Discord writes one event to several logs. Equal entries of one log stay apart, in any of
                # its files.
                seen[folder, key] += 1
                events.setdefault((package, key, seen[folder, key]), {})[log] = None
    if unread:
        logfunc(f'Discord Data Package - Activity Events: {unread} lines not read')
    data_list = [(*key[:-1], ', '.join(logs), key[-1]) for (_, key, _), logs in events.items()]

    data_headers = (('Timestamp', 'datetime'), 'Event', 'IP Address', 'City', 'Region', 'Country', 'Internet Provider',
                    'Time Zone', 'Operating System', 'OS Version', 'Client', 'Device', 'Details', 'Channel ID',
                    'Message ID', 'Logs', 'Account ID')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def discordPackageSessions(context):
    data_list = []
    sources = []
    for file_found, user in _accounts(context):
        sources.append(file_found)
        for session in user.get('user_sessions') or []:
            data = session.get('user_data') or {}
            client = data.get('client_info') or {}
            data_list.append((
                _utc(data.get('creation_time')), _utc(data.get('approx_last_used_time')),
                _utc(data.get('expiration_time')), client.get('ip', ''), client.get('os', ''),
                client.get('platform', ''), str(data.get('is_mfa', '')), str(session.get('is_soft_deleted', '')),
                user['username'], str(user['id'])))

    data_headers = (('Created', 'datetime'), ('Last Used (approximate)', 'datetime'), ('Expires', 'datetime'),
                    'IP Address', 'Operating System', 'Platform', 'MFA', 'Soft Deleted', 'Account', 'Account ID')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def discordPackageRelationships(context):
    data_list = []
    sources = []
    for file_found, user in _accounts(context):
        sources.append(file_found)
        for relation in user.get('relationships') or []:
            other = relation.get('user') or {}
            data_list.append((
                _utc(relation.get('since')), other.get('username', ''), other.get('global_name') or '',
                relation.get('nickname') or '', str(relation.get('id', '')), relation.get('type', ''),
                user['username'], str(user['id'])))

    data_headers = (('Since', 'datetime'), 'Username', 'Display Name', 'Nickname', 'User ID', 'Type (as stored)',
                    'Account', 'Account ID')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def discordPackageAccount(context):
    data_list = []
    sources = []
    for file_found, user in _accounts(context):
        sources.append(file_found)
        for field, value in user.items():
            if value not in (None, '') and not isinstance(value, (list, dict)):
                data_list.append((user['username'], str(user['id']), field, str(value),
                                  os.path.dirname(os.path.dirname(context.get_relative_path(file_found)))))

    data_headers = ('Account', 'Account ID', 'Field', 'Value', 'Package Folder')
    return data_headers, data_list, '\n'.join(sources)
