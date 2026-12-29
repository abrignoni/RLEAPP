__artifacts_v2__ = {
    "takeoutAccountIpActivity": {
        "name": "Google Account - IP Activity",
        "description": "Rows of the IP Activity table on the Google Account subscriber page: time, IP address, "
                       "activity type, service, location as Google states it, and user agent.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per row of the IP Activity table. Times are stored in UTC. Values are shown as "
                 "Google states them. Geo is the place text on the page. The page does not say how it was "
                 "determined. Interactive, Initiating Service, Geo and Challenges are columns of the newer "
                 "page only and are empty for the older one (seen in the 2021 and 2022 exports). User Agent "
                 "can be empty on every row. The table may not hold every login: on 3 pages the Last Logins "
                 "field of Subscriber Details has a time that is not in it. An IP address does not show who "
                 "used the account. Account is the e-Mail field of the page, or the account part of the file "
                 "name when the page has none. It holds one value for each page. The page is in Google "
                 "Takeouts, and the paths also match the Google Account folder of a law enforcement return, "
                 "which was not available to test.",
        "paths": ('*/Google Account/*.SubscriberInfo.html',),
        "output_types": "standard",
        "artifact_icon": "world",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 358 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 18 rows",
            "mvs2022_takeout": "Google Takeout | 20 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 24 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 41 rows",
            "mvs2026_takeout_personal": "Google Takeout | 36 rows",
            "mvs2026_takeout_work": "Google Takeout | 6 rows",
        },
    },
    "takeoutAccountChanges": {
        "name": "Google Account - Change History",
        "description": "Rows of the Google Account change history page: time, IP address, type of change, and old and "
                       "new value.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per row of the change history table. Times are stored in UTC and values are shown "
                 "as stored. IP Address was empty on 36 of the 37 rows checked. Account is the e-Mail field "
                 "of the page, or the account part of the file name when the page has none. It holds one "
                 "value for each page. The page is in Google Takeouts, and the paths also match the Google "
                 "Account folder of a law enforcement return, which was not available to test.",
        "paths": ('*/Google Account/*.ChangeHistory.html',),
        "output_types": "standard",
        "artifact_icon": "history",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 0 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 0 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 8 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 10 rows",
            "mvs2026_takeout_personal": "Google Takeout | 10 rows",
            "mvs2026_takeout_work": "Google Takeout | 9 rows",
        },
    },
    "takeoutAccountSubscriber": {
        "name": "Google Account - Subscriber Details",
        "description": "Fields of the Google Account subscriber page, such as account ID, name, email addresses, "
                       "creation time, terms of service IP address and recovery contacts.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per field of the page. Section is the heading inside the block that holds the "
                 "field. It is empty for the first block, which is under the page heading GOOGLE SUBSCRIBER "
                 "INFORMATION. Values are shown as stored; times in them end in Z or UTC. Text outside the "
                 "lists of the page, such as the device information line, is not read. The IP Activity table "
                 "is in Google Account - IP Activity. Account is the e-Mail field of the page, or the account "
                 "part of the file name when the page has none. It holds one value for each page. The page is "
                 "in Google Takeouts, and the paths also match the Google Account folder of a law enforcement "
                 "return, which was not available to test.",
        "paths": ('*/Google Account/*.SubscriberInfo.html',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 8 rows",
            "mus2019_takeout": "Google Takeout | 0 rows",
            "mvs2020_takeout": "Google Takeout | 0 rows",
            "mvs2021_takeout": "Google Takeout | 8 rows",
            "mvs2022_takeout": "Google Takeout | 8 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 21 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 21 rows",
            "mvs2026_takeout_personal": "Google Takeout | 27 rows",
            "mvs2026_takeout_work": "Google Takeout | 27 rows",
        },
    },
    "takeoutAndroidDevices": {
        "name": "Google Android Devices",
        "description": "One row per device page of the Android Device Configuration Service: registration and "
                       "connection times, last IP address, IMEI, serial number, model, time zone and SIM details.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per device page. Times are stored in UTC. They belong to the device, not to the "
                 "account: they can be earlier than the creation of the account, and the same device can be "
                 "in the exports of two accounts. The first value under each name on the page is used. Device "
                 "Type is the Device Sub-type of the page, or its Device Type when the page has no sub-type. "
                 "Serial Number is shown as stored, with a name and a colon before the serial. Last SIM "
                 "Operator equalled the current SIM operator on all 49 pages checked, so only the last one is "
                 "shown. ESN and MAC address were empty on all of them and are not shown. IMEI, MEID, "
                 "Friendly Name, SIM Subscriptions and the operators can be empty. The pages of the four "
                 "exports from 2024 and later have no last connection IP address line, so that column is "
                 "empty for them. Pages that are empty files give no row; the log names them. On the 49 pages "
                 "with content the number in the file name is the Android ID, so the name of an empty page "
                 "may still identify a device. Other fields of the page are not reported. They include the "
                 "carrier ID, eUICC state, firmware versions, OS build time, software features, and hardware, "
                 "screen and graphics details. The page does not show who used the device. The page is in "
                 "Google Takeouts, and the paths also match the same folder of a law enforcement return, "
                 "which was not available to test.",
        "paths": ('*/Android Device Configuration Service/Device-*.html',),
        "output_types": "standard",
        "multiline_columns": ["SIM Subscriptions"],
        "artifact_icon": "device-mobile",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 37 rows",
            "mus2019_takeout": "Google Takeout | 1 row",
            "mvs2020_takeout": "Google Takeout | 1 row",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 1 row",
            "mvs2025_takeout_20241129": "Google Takeout | 3 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 3 rows",
            "mvs2026_takeout_personal": "Google Takeout | 2 rows",
            "mvs2026_takeout_work": "Google Takeout | 1 row",
        },
    },
    "takeoutAndroidDeviceConnections": {
        "name": "Google Android Device Connections",
        "description": "Recent successful configuration connections listed on each device page of the Android "
                       "Device Configuration Service, with time and software build.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-29",
        "requirements": "beautifulsoup4",
        "category": "Google",
        "notes": "One row per row of the table of recent successful configuration connections on a device "
                 "page. Times are stored in UTC and belong to the device, not to the account. The page calls "
                 "the list recent. It does not say how far back the list goes or whether it is complete. A "
                 "gap does not show that the device was off. Device is the manufacturer and model on the "
                 "page. Build Fingerprint and Google Play Services Version are often empty. Product, brand, "
                 "and radio and bootloader firmware versions are not reported. Android ID matches the row to "
                 "Google Android Devices. The table of failed connections was empty on all 49 pages checked "
                 "and the Audit Log table on the 47 that have one. The log counts their rows if there are "
                 "any. The page is in Google Takeouts, and the paths also match the same folder of a law "
                 "enforcement return, which was not available to test.",
        "paths": ('*/Android Device Configuration Service/Device-*.html',),
        "output_types": "standard",
        "artifact_icon": "plug-connected",
        "sample_data": {
            "thisisdfir_takeout": "Google Takeout | 465 rows",
            "mus2019_takeout": "Google Takeout | 56 rows",
            "mvs2020_takeout": "Google Takeout | 56 rows",
            "mvs2021_takeout": "Google Takeout | 0 rows",
            "mvs2022_takeout": "Google Takeout | 40 rows",
            "mvs2025_takeout_20241129": "Google Takeout | 18 rows",
            "mvs2025_takeout_20241214": "Google Takeout | 96 rows",
            "mvs2026_takeout_personal": "Google Takeout | 48 rows",
            "mvs2026_takeout_work": "Google Takeout | 23 rows",
        },
    }
}

import os
import re
from collections import Counter
from datetime import datetime, timezone

import bs4

from scripts.ilapfuncs import artifact_processor, logfunc


def _utc(text):
    """The time of a stored UTC value, or the text itself when it has another form."""
    plain = re.sub(r'[\u00a0\u202f]', ' ', text)
    for form in ('%Y-%m-%d %H:%M:%S Z', '%Y-%m-%d %H:%M:%S UTC', '%b %d, %Y, %I:%M:%S %p UTC'):
        try:
            return datetime.strptime(plain, form).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return text


def _pages(context, label):
    """(path, page) for every page that holds something; empty files are counted in the log."""
    empty = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found).startswith('.'):
            continue
        with open(file_found, encoding='utf-8', errors='backslashreplace') as page:
            text = page.read()
        if text.strip():
            yield file_found, bs4.BeautifulSoup(text, 'html.parser')
        else:
            empty.append(os.path.basename(file_found))
    if empty:
        logfunc(f'{label}: {len(empty)} pages are empty files: {", ".join(sorted(empty))}')


def _tables(page, first_header):
    """Rows, as dicts by header, of the tables whose first header is the one given."""
    for table in page.find_all('table'):
        rows = table.find_all('tr')
        headers = [cell.get_text().strip() for cell in rows[0].find_all('th')] if rows else []
        if headers[:1] == [first_header]:
            for row in rows[1:]:
                yield dict(zip(headers, (cell.get_text().strip() for cell in row.find_all('td'))))


def _account(page, file_found):
    """The email address on an account page, or the account part of its file name."""
    for item in page.find_all('li'):
        name, _, value = item.get_text().partition(':')
        if name.strip() == 'e-Mail' and value.strip():
            return value.strip().strip('<>')
    return os.path.basename(file_found).rsplit('.', 2)[0]


@artifact_processor
def takeoutAccountIpActivity(context):
    data_list = []
    sources = []
    for file_found, page in _pages(context, 'Google Account - IP Activity'):
        sources.append(file_found)
        account = _account(page, file_found)
        for row in _tables(page, 'Timestamp'):
            data_list.append((
                _utc(row.get('Timestamp', '')), row.get('IP Address', ''), row.get('Activity Type', ''),
                row.get('Interactive', ''), row.get('Initiating Service', ''), row.get('Geo', ''),
                row.get('Raw User Agents', ''), row.get('Challenges (timestamp, outcome, dusi)', ''), account))

    data_headers = (('Timestamp', 'datetime'), 'IP Address', 'Activity Type', 'Interactive', 'Initiating Service',
                    'Geo', 'User Agent', 'Challenges', 'Account')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def takeoutAccountChanges(context):
    data_list = []
    sources = []
    for file_found, page in _pages(context, 'Google Account - Change History'):
        sources.append(file_found)
        account = _account(page, file_found)
        for row in _tables(page, 'Timestamp'):
            data_list.append((
                _utc(row.get('Timestamp', '')), row.get('IP Address', ''), row.get('Change Type', ''),
                row.get('Old Value', ''), row.get('New Value', ''), account))

    data_headers = (('Timestamp', 'datetime'), 'IP Address', 'Change Type', 'Old Value', 'New Value', 'Account')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def takeoutAccountSubscriber(context):
    data_list = []
    sources = []
    for file_found, page in _pages(context, 'Google Account - Subscriber Details'):
        sources.append(file_found)
        account = _account(page, file_found)
        for item in page.find_all('li'):
            name, _, value = item.get_text().partition(':')
            heading = item.find_parent('div')
            heading = heading.find('b') if heading else None
            data_list.append((account, heading.get_text().strip() if heading else '', name.strip(), value.strip()))

    data_headers = ('Account', 'Section', 'Field', 'Value')
    return data_headers, data_list, '\n'.join(sources)


def _fields(page):
    """The 'Name: value' lines of a device page that are outside its tables, first one of each name."""
    fields = {}
    for text in page.find_all(string=True):
        if type(text) is bs4.NavigableString and not text.find_parent(['table', 'style', 'h3', 'h4']):  # pylint: disable=unidiomatic-typecheck
            name, colon, value = text.strip().partition(':')
            if colon:
                fields.setdefault(name.strip(), value.strip())
    return fields


@artifact_processor
def takeoutAndroidDevices(context):
    data_list = []
    sources = []
    for file_found, page in _pages(context, 'Google Android Devices'):
        sources.append(file_found)
        fields = _fields(page)
        sims = [', '.join(f'{name}: {value}' for name, value in row.items() if value)
                for row in _tables(page, 'SIM Operator (MCC+MNC)')]
        kind = fields.get('Device Sub-type') or fields.get('Device Type', '')
        data_list.append((
            *(_utc(fields.get(name, '')) for name in ('Registration Time', 'First Data Connection Time',
                                                      'Time of Last Data Connection')),
            *(fields.get(name, '') for name in (
                'IP address from Last Data Connection', 'Reason for Last Data Connection', 'Data Network Type',
                'Manufacturer', 'Model')), kind,
            *(fields.get(name, '') for name in (
                'Friendly Name', 'Serial Number(s)', 'IMEI(s)', 'MEID(s)', 'Android ID', 'Locale', 'Timezone',
                'Secure Screenlock Available')),
            '\n'.join(sims),
            *(fields.get(name, '') for name in (
                'Last SIM Operator(MCC+MNC)', 'Last Cell Operator(MCC+MNC)', 'OS Build Fingerprint',
                'Security Patch Level'))))

    data_headers = (('Registration Time', 'datetime'), ('First Data Connection', 'datetime'),
                    ('Last Data Connection', 'datetime'), 'Last Connection IP Address', 'Last Connection Reason',
                    'Network Type', 'Manufacturer', 'Model', 'Device Type', 'Friendly Name', 'Serial Number', 'IMEI',
                    'MEID', 'Android ID', 'Locale', 'Time Zone', 'Secure Screen Lock Available', 'SIM Subscriptions',
                    'Last SIM Operator (MCC+MNC)', 'Last Cell Operator (MCC+MNC)', 'Build Fingerprint',
                    'Security Patch')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def takeoutAndroidDeviceConnections(context):
    data_list = []
    sources = []
    unread = Counter()
    for file_found, page in _pages(context, 'Google Android Device Connections'):
        sources.append(file_found)
        fields = _fields(page)
        device = ' '.join(filter(None, (fields.get('Manufacturer'), fields.get('Model'))))
        for row in _tables(page, 'Connection Time'):
            if 'HTTP Response Code' in row:
                unread['failed connections'] += 1
                continue
            data_list.append((
                _utc(row['Connection Time']), device, fields.get('Android ID', ''), row.get('Build Fingerprint', ''),
                row.get('Google Play Services Version', '')))
        unread['audit log rows'] += sum(1 for _ in _tables(page, 'Event Time'))
    for kind, count in unread.items():
        if count:
            logfunc(f'Google Android Device Connections: {count} {kind} are not reported')

    data_headers = (('Connection Time', 'datetime'), 'Device', 'Android ID', 'Build Fingerprint',
                    'Google Play Services Version')
    return data_headers, data_list, '\n'.join(sources)
