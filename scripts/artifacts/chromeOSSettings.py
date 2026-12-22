__artifacts_v2__ = {
    "chromeArcPackages": {
        "name": "Chrome ARC Packages",
        "description": "Parses ARC (Android) package backup info from Google Takeout OS Settings.json",
        "author": "@upintheairsheep & @KevinPagano3",
        "creation_date": "2023-08-18",
        "last_update_date": "2026-06-27",
        "requirements": "none",
        "category": "Google",
        "notes": "",
        "paths": ('*/Chrome/OS Settings.json'),
        "output_types": "standard",
        "artifact_icon": "package",
    },
    "chromeOSSettings": {
        "name": "Chrome OS Settings",
        "description": "Parses the gender value and birth year stored in each OS Priority Preference entry from "
                       "Google Takeout OS Settings.json",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2023-08-18",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Google",
        "notes": "A priority preference whose value is not a JSON object, a true/false or number setting for example, has neither field and is left out here; Chrome OS Preferences lists every preference. Gender Value (as stored) returns the decoded preference JSON's gender value without enum interpretation. Missing gender and explicit null both return None and are not distinguished. User Birth Year retains the decoded birth_year value, with an empty-string default only when the key is absent; no event timestamp is inferred. Files named OS Settings.json are read in supplied order, preserving preference order and repeated inputs. The report-level source names the last eligible file, including one that produces no rows; it does not associate individual rows with a file. Original artifact contributions: @upintheairsheep & @KevinPagano3.",
        "paths": ('*/Chrome/OS Settings.json'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
    },
    "chromeOSPreferences": {
        "name": "Chrome OS Preferences",
        "description": "Preferences in the OS Preference and OS Priority Preference lists of "
                       "Google Takeout OS Settings.json, with their values.",
        "author": "@upintheairsheep, @AlexisBrignoni, Claude",
        "creation_date": "2026-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Google",
        "notes": "Shows which Chrome OS settings the account's Takeout holds and what each was set to. "
                 "Takeout Folder is the folder that holds the Chrome folder of the file a row is from. "
                 "Value is the preference's value as the file gives it. In the example every value is "
                 "JSON text. No time for a preference is in the example, and none is read. What each preference controls is not explained here. "
                 "Checked against the example in RLEAPP issue 179 and made-up data only: "
                 "no Takeout with this file was available.",
        "paths": ('*/Chrome/OS Settings.json',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
    },
    "chromeOSTerminalConnections": {
        "name": "Chrome OS Terminal SSH Connections",
        "description": "SSH connections saved in the Chrome OS Terminal app, from the "
                       "crostini.terminal_settings preference in Google Takeout OS Settings.json.",
        "author": "@upintheairsheep, @AlexisBrignoni, Claude",
        "creation_date": "2026-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Google",
        "notes": "One row per /nassh/profiles/<id> group of keys. Takeout Folder is the "
                 "folder that holds the Chrome folder of the file a row is from. A row is a saved connection. It does "
                 "not show that the connection was ever opened, and no time for it is in the example or "
                 "read here. "
                 "Port is blank when none is stored, which the app treats as the default port; a "
                 "port typed with -p is in SSH Arguments. "
                 "Identity File is the name of a private key file, not the key. The field meanings "
                 "are from the app's source "
                 "(https://github.com/libapps/libapps-mirror/blob/6f8570117395c3f8d7ecf56913c68d6175581606/nassh/js/nassh_preference_manager.js#L99-L153); Command Box Text "
                 "is the text of the SSH dialog's command box when the connection was saved "
                 "(https://github.com/libapps/libapps-mirror/blob/6f8570117395c3f8d7ecf56913c68d6175581606/terminal/js/terminal_ssh_dialog.js#L499-L511). Other keys of the preference "
                 "are in its Value in Chrome OS Preferences. "
                 "Checked against the example in RLEAPP issue 179 and made-up data only: "
                 "no Takeout with this file was available.",
        "paths": ('*/Chrome/OS Settings.json',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "terminal-2",
    }
}

import json
import os

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc

PREFERENCE_LISTS = ('OS Preference', 'OS Priority Preference')
TERMINAL_PREFERENCE = 'crostini.terminal_settings'
SSH_PROFILE_PREFIX = '/nassh/profiles/'
SSH_FIELDS = ('description', 'terminalSSHDialogCommand', 'username', 'hostname', 'port', 'argstr',
              'nassh-options', 'identity', 'mount-path', 'terminal-profile')


def _settings_files(context):
    """The OS Settings.json files found, in the order given."""
    return [str(found) for found in context.get_files_found()
            if os.path.basename(str(found)) == 'OS Settings.json']


def _preferences(file_found):
    """(list name, preference name, value text) for each preference of one file."""
    with open(file_found, encoding='utf-8') as f:
        data = json.load(f)
    for list_name in PREFERENCE_LISTS:
        for entry in data.get(list_name) or []:
            preference = entry.get('preference') or {}
            yield list_name, preference.get('name', ''), preference.get('value', '')


def _takeout_folder(relative_path):
    """The folder that holds <folder>/Chrome/OS Settings.json, empty when nothing is above Chrome."""
    return relative_path.replace('\\', '/').rpartition('/Chrome/')[0]


def _json_object(text):
    """The JSON object a value's text holds, or None when it holds anything else."""
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


@artifact_processor
def chromeArcPackages(context):
    data_list = []
    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) != 'OS Settings.json':
            continue
        source_path = file_found
        with open(file_found, encoding='utf-8') as f:
            data = json.load(f)

        for package in data.get('Arc Package', []):
            last_backup = package.get('last_backup_time', '')
            last_backup = convert_unix_ts_to_utc(last_backup) if last_backup else ''
            data_list.append((last_backup, package.get('package_name', ''),
                              package.get('package_version', ''),
                              package.get('last_backup_android_id', '')))

    data_headers = (('Last Backed Up Timestamp', 'datetime'), 'Package Name',
                    'Package Version', 'Last Backup Android ID')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def chromeOSSettings(context):
    data_list = []
    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) != 'OS Settings.json':
            continue
        source_path = file_found
        with open(file_found, encoding='utf-8') as f:
            data = json.load(f)

        for pref in data.get('OS Priority Preference', []):
            pref_name = pref['preference']['name']
            preference_value = _json_object(pref['preference']['value'])
            if preference_value is None:
                continue
            gender = preference_value.get('gender')
            birth_year = preference_value.get('birth_year', '')
            data_list.append((pref_name, gender, birth_year))

    data_headers = ('Preference Name', 'Gender Value (as stored)', 'User Birth Year')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def chromeOSPreferences(context):
    """Every preference of both lists, its value as stored."""
    sources = _settings_files(context)
    data_list = [(name, value, list_name, _takeout_folder(context.get_relative_path(source)))
                 for source in sources
                 for list_name, name, value in _preferences(source)]
    data_headers = ('Preference Name', 'Value', 'Preference List', 'Takeout Folder')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def chromeOSTerminalConnections(context):
    """The SSH connections saved in the Terminal app, one row each."""
    data_list = []
    sources = _settings_files(context)
    for source in sources:
        for _, name, value in _preferences(source):
            settings = _json_object(value) if name == TERMINAL_PREFERENCE else None
            profiles = {}
            for key, stored in (settings or {}).items():
                if key.startswith(SSH_PROFILE_PREFIX):
                    profile_id, _, field = key[len(SSH_PROFILE_PREFIX):].partition('/')
                    profiles.setdefault(profile_id, {})[field] = stored
            for profile_id, fields in profiles.items():
                values = (fields.get(field) for field in SSH_FIELDS)
                data_list.append(tuple('' if v is None else v for v in values) + (
                    profile_id, _takeout_folder(context.get_relative_path(source))))
    data_headers = ('Description', 'Command Box Text', 'Username', 'Hostname', 'Port', 'SSH Arguments',
                    'Connection Options', 'Identity File', 'SFTP Mount Path', 'Terminal Profile',
                    'Connection ID', 'Takeout Folder')
    return data_headers, data_list, '\n'.join(sources)
