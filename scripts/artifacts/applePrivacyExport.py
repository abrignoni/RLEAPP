"""Account and device records from an Apple Data and Privacy export (privacy.apple.com).

The export comes as zips named for an app or service, and a service can be split into
numbered parts. The artifacts accept the zips as downloaded, or the folders they unpack to. A file
that is present in both forms is read once.

Field meanings come from Apple's File Guides (https://privacy.apple.com/file-guides):
Apple Account Sign-In Information (September 2026), Apple Account Device Information
(November 2026), Passkeys Information (September 2023), Apps Using Sign In With Apple
(October 2024), Devices (September 2025) and Activation Lock (September 2025).
"""

__artifacts_v2__ = {
    "applePrivacySignIns": {
        "name": "Apple Privacy Export - Account Sign-Ins",
        "description": "Sign-in records for an Apple Account, with the Apple app or service, IP address and device identifier, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the account sign-in CSV, either inside the Apple Account and device information zip as downloaded or unpacked. Logged In Date is read as UTC; the file marks it with a Z. Apple's guide says the file includes sign-in dates for the last 18 months. Do not read that as a limit on the dates in the file. Device Identifier is blank on rows where the file has no value. Signon Status is reported as stored: Apple's guide says the field records whether the sign-in succeeded but does not list its values, so 0 is not established here as success or failure. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/Apple*Sign[-Oo]*Information*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "log-in",
    },
    "applePrivacyAccountDevices": {
        "name": "Apple Privacy Export - Account Devices",
        "description": "Devices listed for an Apple Account, with identifiers and the last connection to Apple's authentication servers, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the account device CSV, either inside the Apple Account and device information zip as downloaded or unpacked. Apple's guide describes these as devices that are, or recently have been, used with the account. Device Added Date is when the device was added to the account and authenticated, and the last heartbeat is the most recent connection to Apple's authentication servers. The file states no time zone; the times are read as UTC, which Apple's support page (https://support.apple.com/en-us/102208) gives as the time standard of the export. Apple's guide says IMEI, MEID, ICCID and phone number are obfuscated; they are reported as stored. N/A is the file's own text. A time the file gives as N/A is shown blank. Other Fields lists every remaining column that has a value, including model name and phone number, leaving out blank, N/A, NA and 0. The file does not name the account it belongs to, so process one account's export at a time.",
        "paths": (
            '*/Apple ID Device Information*.csv',
            '*/Apple Account Device Information*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "smartphone",
    },
    "applePrivacyFindMyDevices": {
        "name": "Apple Privacy Export - Find My Devices",
        "description": "Find My device records for an Apple Account, with identifiers, registration times and status, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Find My Usage Data/Devices.csv, either inside an Other Data zip as downloaded or unpacked. The file holds several tables. File Section is the title of the table each row came from, as stored. Apple's guide says that for Me device registration the file lists devices that were only registered within Find My Friends. The same device can be in both tables, with its UDID written in a different case and with or without dashes. Deleted devices are in a separate artifact. Location Cache Update is when the cache was updated with a location for the device; it is not a location, and the guide says the Location column itself is encrypted. Other Fields lists every remaining column that has a value, which is where lost mode, wipe, passcode, repair and paired accessory details appear when they hold a value. It leaves out blank, N/A, NA, 0, false and []. A field missing there held one of those values or is not in the file. A time the file gives as 0 is shown blank. The two Apple Push Notification Token columns are not reported, except in a row shown whole because it does not line up with its headings. The Apple Account Email Address column can be blank; when it has a value it is in Other Fields. Process one account's export at a time.",
        "paths": (
            '*/Find My Usage Data/Devices*.csv',
            '*/Other [Dd]ata*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "map-pin",
    },
    "applePrivacyFindMyDeleted": {
        "name": "Apple Privacy Export - Find My Deleted Devices",
        "description": "Devices deleted from an Apple Account, with the deletion time and reason Find My was disabled, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads the Deleted Devices Information table of Find My Usage Data/Devices.csv, either inside an Other Data zip as downloaded or unpacked. Apple's guide describes the table as devices deleted from the account. Find My Disable Reason is Apple's text as stored; the guide does not list its values. A time the file gives as 0, N/A or blank is shown blank. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it. Apple Push Notification Token is not reported.",
        "paths": (
            '*/Find My Usage Data/Devices*.csv',
            '*/Other [Dd]ata*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "trash-2",
    },
    "applePrivacyActivationLock": {
        "name": "Apple Privacy Export - Activation Lock",
        "description": "Activation Lock status, times and device identifiers for an Apple Account's devices, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Find My Usage Data/Activation Lock.csv, either inside an Other Data zip as downloaded or unpacked. Apple's guide lists two tables, one for Macs and one for iPhone, iPad, Watch, iPod and Vision Pro. The second is read from the field names in the guide and has not been run on a real file. Its Last Modified Timestamp, which the guide defines as when the record was last modified, goes in Lock Updated, and its Product Type in Device Type. The guide lists no Device UDID or lock created time for it, so those are blank. Its IMEI, MEID, MDM lock and unbrick fields go in Other Fields. File Section names the table each row came from. Other Fields also carries the chip identifiers, and a lost mode message when one is set. It leaves out blank, N/A, NA and 0.",
        "paths": (
            '*/Find My Usage Data/Activation Lock*.csv',
            '*/Other [Dd]ata*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "lock",
    },
    "applePrivacyPasskeys": {
        "name": "Apple Privacy Export - Passkeys",
        "description": "Passkey records for an Apple Account, with the domain and the device each was added from, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Passkeys Information.csv, either inside the Apple Account and device information zip as downloaded or unpacked. Apple's guide describes the file as passkey information and the trusted device that initiated the registration. Device columns describe the device the passkey was added from, not the device it was last used on. The file states no time zone; the times are read as UTC, which Apple's support page (https://support.apple.com/en-us/102208) gives as the time standard of the export. The same page says Apple masks certain information, including device identifiers. They are reported as stored, masked or not. The Public Key column is not reported. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/Passkeys Information*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "key",
    },
    "applePrivacySignInWithApple": {
        "name": "Apple Privacy Export - Sign in with Apple",
        "description": "Third-party applications enabled for Sign in with Apple on an Apple Account, from an Apple Data and Privacy export.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Reads Apps Using Sign In with Apple.csv, either inside the Apple Account and device information zip as downloaded or unpacked. Consented Date is when the authorization was given. Per Apple's guide, Shared Email is a unique, random address created and shared when Hide My Email was chosen, or the address shared when Share My Email was chosen. Forwarded Email is the address that mail is forwarded to. The guide describes User ID as an opaque user ID shared with the service provider. The file states no time zone; the times are read as UTC, which Apple's support page (https://support.apple.com/en-us/102208) gives as the time standard of the export. The same page says Apple masks certain information, including email addresses. They are reported as stored. An Other Fields column is added only when the file has a value in a column this artifact does not name, a time it could not read, or a row that does not line up with its headings. Blank, N/A, NA and 0 are left out of it.",
        "paths": (
            '*/Apps Using Sign In with Apple*.csv',
            '*/Apple*[Dd]evice [Ii]nformation*.zip',
        ),
        "output_types": "standard",
        "artifact_icon": "user-check",
    },
}

import csv
import hashlib
import io
import os
import re
import zipfile
import zlib
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

_READ_ERRORS = (OSError, zipfile.BadZipFile, zlib.error, RuntimeError, NotImplementedError,
                EOFError, ValueError)

_SIGN_INS = re.compile(r'(^|/)Apple [^/]*Sign-?(On|In) Information[^/]*\.csv$', re.I)
_ACCOUNT_DEVICES = re.compile(r'(^|/)Apple (ID|Account) Device Information[^/]*\.csv$', re.I)
_PASSKEYS = re.compile(r'(^|/)Passkeys Information[^/]*\.csv$', re.I)
_SIGN_IN_WITH_APPLE = re.compile(r'(^|/)Apps Using Sign In with Apple[^/]*\.csv$', re.I)
_FIND_MY_DEVICES = re.compile(r'(^|/)Find My Usage Data/Devices[^/]*\.csv$', re.I)
_ACTIVATION_LOCK = re.compile(r'(^|/)Find My Usage Data/Activation Lock[^/]*\.csv$', re.I)

_DELETED_SECTION = 'Deleted Devices Information'
_MISALIGNED = 'Row that does not match the column headings'

# "Sun Dec 06 19:20:30 GMT 2026". Month names are mapped here because strptime's %b
# follows the examiner's locale.
_JAVA_DATE = re.compile(r'^[A-Za-z]{3} ([A-Za-z]{3}) (\d{1,2}) (\d{2}):(\d{2}):(\d{2}) (GMT|UTC) (\d{4})$')
_MONTHS = {name: number for number, name in enumerate(
    ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'), 1)}
_ISO_DATE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6})\d*)?Z?$')

_NO_VALUE = {'', 'n/a', 'na', '0'}
_NO_SETTING = _NO_VALUE | {'false', '[]'}


def _to_utc(value):
    """Return an aware UTC datetime, '' when the export holds no time, or None when unread."""
    text = value.strip()
    if text.lower() in _NO_VALUE:
        return ''
    try:
        match = _ISO_DATE.match(text)
        if match:
            fraction = (match.group(7) or '0').ljust(6, '0')
            return datetime(*(int(part) for part in match.groups()[:6]), int(fraction),
                            tzinfo=timezone.utc)
        match = _JAVA_DATE.match(text)
        if match and match.group(1) in _MONTHS:
            month, day, hour, minute, second, _, year = match.groups()
            return datetime(int(year), _MONTHS[month], int(day), int(hour), int(minute),
                            int(second), tzinfo=timezone.utc)
    except ValueError:
        pass
    return None


def _export_files(files_found, wanted):
    """Yield (path, text) for each wanted CSV, loose or inside a service zip, once per content."""
    seen = set()
    for path in files_found:
        path = str(path)
        if os.path.isdir(path):
            continue
        contents = []
        try:
            if path.lower().endswith('.zip'):
                with zipfile.ZipFile(path) as archive:
                    for member in archive.infolist():
                        if member.is_dir() or not wanted.search(member.filename):
                            continue
                        try:
                            contents.append((member.filename, archive.read(member)))
                        except _READ_ERRORS as ex:
                            logfunc(f'Could not read {os.path.basename(member.filename)} in '
                                    f'{os.path.basename(path)}: {type(ex).__name__}')
            elif wanted.search(path.replace('\\', '/')):
                with open(path, 'rb') as handle:
                    contents.append((path, handle.read()))
        except _READ_ERRORS as ex:
            logfunc(f'Could not read {os.path.basename(path)}: {type(ex).__name__}')
            continue
        for name, data in contents:
            digest = hashlib.sha256(data).digest()
            if digest in seen:
                logfunc(f'{os.path.basename(name)} was already read from another copy; skipped')
                continue
            seen.add(digest)
            try:
                text = data.decode('utf-8-sig')
            except UnicodeDecodeError:
                logfunc(f'{os.path.basename(name)} is not valid UTF-8; unreadable characters '
                        'are replaced')
                text = data.decode('utf-8-sig', 'replace')
            yield path, text


def _tables(text):
    """Yield (section title, records, misaligned row count) for each table of an export CSV.

    A file holds either one table, or several, each under a line holding only its title. A title
    opens the file or follows a blank line, and has the headings on the next line. Any other row
    with more or fewer values than its table has headings is kept whole, under one name.
    """
    rows = list(csv.reader(io.StringIO(text, newline='')))
    title, header, records, misaligned = '', None, [], 0
    for position, row in enumerate(rows):
        if not any(cell.strip() for cell in row):
            continue
        after_blank = position == 0 or not any(cell.strip() for cell in rows[position - 1])
        following = rows[position + 1] if position + 1 < len(rows) else []
        if len(row) == 1 and after_blank and len(following) > 1:
            if header is not None:
                yield title, records, misaligned
            title, header, records, misaligned = row[0].strip(), None, [], 0
        elif header is None:
            header = [cell.strip() for cell in row]
        elif len(row) != len(header):
            misaligned += 1
            records.append({_MISALIGNED: ' | '.join(cell.strip() for cell in row)})
        else:
            records.append(dict(zip(header, (cell.strip() for cell in row))))
    if header is not None:
        yield title, records, misaligned


def _records(files_found, wanted, sources):
    """Yield (section title, record), noting in sources every file that gave a record."""
    for path, text in _export_files(files_found, wanted):
        for title, records, misaligned in _tables(text):
            if misaligned:
                logfunc(f'{os.path.basename(path)}: {misaligned} row(s) of {title or "the table"} '
                        'do not match its heading line and are shown whole in Other Fields')
            for record in records:
                if path not in sources:
                    sources.append(path)
                yield title, record


def _build(records, columns, dropped=(), nothing=frozenset(_NO_VALUE)):
    """Lay records out under columns of (heading, source names, is time).

    Source names of None stand for the section title. Whatever the columns do not show goes in
    Other Fields, which is added when it has content.
    """
    rows = []
    for title, record in records:
        used, row, other = set(dropped), [], []
        for _, names, is_time in columns:
            if names is None:
                row.append(title)
                continue
            name = next((candidate for candidate in names if candidate in record), None)
            value = record.get(name, '')
            used.add(name)
            if is_time:
                moment = _to_utc(value)
                if moment is None:
                    other.append(f'{name}: {value}')
                    moment = ''
                value = moment
            row.append(value)
        other.extend(f'{name}: {value}' for name, value in record.items()
                     if name not in used and value.lower() not in nothing)
        rows.append((row, '\n'.join(other)))
    headers = [(heading, 'datetime') if is_time else heading for heading, _, is_time in columns]
    if any(other for _, other in rows):
        headers.append('Other Fields')
        return tuple(headers), [(*row, other) for row, other in rows]
    return tuple(headers), [tuple(row) for row, _ in rows]


@artifact_processor
def applePrivacySignIns(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _SIGN_INS, sources), (
        ('Logged In Date', ('Logged In Date',), True),
        ('Application', ('Application',), False),
        ('IP Address', ('IP Address',), False),
        ('Device Identifier', ('Device Identifier',), False),
        ('Signon Status (as stored)', ('Signon Status',), False),
        ('StoreFront Name', ('StoreFront Name',), False),
        ('Apple Account Number', ('Apple Account Number',), False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyAccountDevices(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _ACCOUNT_DEVICES, sources), (
        ('Device Added Date', ('Device Added Date',), True),
        ('Last Heartbeat', ('Device Last Heartbeat Timestamp',), True),
        ('Last Heartbeat IP', ('Device Last Heartbeat IP',), False),
        ('Device Name', ('Device Name',), False),
        ('Serial Number', ('Device Serial Number',), False),
        ('IMEI', ('Device IMEI',), False),
        ('MEID', ('Device MEID',), False),
        ('ICCID', ('Device ICCID',), False),
        ('OS Version', ('Device OS Version',), False),
        ('Device Time Zone', ('Device Time Zone',), False),
        ('Locale Language', ('Device Locale Language',), False),
        ('Stolen Device Protection', ('Stolen Device Protection',), False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyFindMyDevices(context):
    sources = []
    records = (item for item in _records(context.get_files_found(), _FIND_MY_DEVICES, sources)
               if item[0] != _DELETED_SECTION)
    headers, data_list = _build(records, (
        ('Last Change', ('Last Change Timestamp',), True),
        ('First Registered', ('First Register Timestamp',), True),
        ('Find My Enabled Time', ('Find My iPhone Enabled Timestamp',), True),
        ('Location Cache Update', ('Location Cache Update Timestamp',), True),
        ('Device Name', ('Device Name',), False),
        ('Device Class', ('Device Class',), False),
        ('Device Model', ('Device Model',), False),
        ('Serial Number', ('Device Serial Number',), False),
        ('UDID', ('UDID',), False),
        ('Product Version', ('Product Version',), False),
        ('OS Build', ('Device OS Build Version',), False),
        ('Device Status', ('Device Status',), False),
        ('Device Time Zone', ('Device Timezone',), False),
        ('Is Find My Enabled', ('Is Find My iPhone Enabled',), False),
        ('Location Services Enabled', ('Location Services Enabled',), False),
        ('File Section', None, False),
    ), dropped=('Apple Push Notification Token', 'Apple Push Notification Token Friends'),
        nothing=_NO_SETTING)
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyFindMyDeleted(context):
    sources = []
    records = (item for item in _records(context.get_files_found(), _FIND_MY_DEVICES, sources)
               if item[0] == _DELETED_SECTION)
    headers, data_list = _build(records, (
        ('Deleted', ('Delete Timestamp',), True),
        ('Find My Registered', ('Find My iPhone Registration Timestamp',), True),
        ('Find My Enabled Time', ('Find My iPhone Enabled Timestamp',), True),
        ('Device Name', ('Device Name',), False),
        ('Product Type', ('Product Type',), False),
        ('Product Version', ('Product Version',), False),
        ('UDID', ('UDID',), False),
        ('Passcode Set', ('Passcode Set',), False),
        ('Find My Disable Reason', ('Find My iPhone Disable Reason',), False),
    ), dropped=('Apple Push Notification Token',))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyActivationLock(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _ACTIVATION_LOCK, sources), (
        ('Lock Updated', ('Activation Lock Updated Timestamp', 'Last Modified Timestamp'), True),
        ('Lock Created', ('Activation Lock Created Timestamp',), True),
        ('Lock Status', ('Device Activation Lock Status',), False),
        ('Device Type', ('Device Type', 'Product Type'), False),
        ('Serial Number', ('Device Serial Number',), False),
        ('UDID', ('Device UDID',), False),
        ('Apple Account Email (masked)', ('Masked Apple Account Email Address',), False),
        ('Apple Account Number', ('Apple Account Number',), False),
        ('File Section', None, False),
    ))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacyPasskeys(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _PASSKEYS, sources), (
        ('Created Date', ('Created Date',), True),
        ('Last Used Date', ('Last Used Date',), True),
        ('Domain', ('Domain',), False),
        ('Device Name', ('Device Name',), False),
        ('Hardware Model', ('Hardware Model',), False),
        ('Device Serial Number', ('Device Serial Number',), False),
        ('Device UDID', ('Device UDID',), False),
        ('Device IP Address', ('Device IP Address',), False),
        ('Credential ID', ('Credential ID',), False),
        ('Key ID', ('Key ID',), False),
    ), dropped=('Public Key',))
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def applePrivacySignInWithApple(context):
    sources = []
    headers, data_list = _build(_records(context.get_files_found(), _SIGN_IN_WITH_APPLE, sources), (
        ('Consented Date', ('Consented Date',), True),
        ('Application', ('Application',), False),
        ('Developer', ('Developer',), False),
        ('User ID', ('User ID',), False),
        ('Shared Email', ('Shared Email',), False),
        ('Forwarded Email', ('Forwarded Email',), False),
        ('Shared Info', ('Shared Info',), False),
        ('Consented Device', ('Consented Device',), False),
        ('Consented OS Version', ('Consented OS Version',), False),
        ('Sharing Indicator', ('Sharing Indicator',), False),
    ))
    return headers, data_list, '\n'.join(sources)
