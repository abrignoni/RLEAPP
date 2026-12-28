"""Read the message CSV files of a Discord law enforcement return.

The three message folders (dms, servers, unknown) are read the same way. The attachments
folder sits beside messages.
"""
import csv
import json
import posixpath
from datetime import datetime, timezone
from urllib.parse import urlsplit

from scripts.ilapfuncs import check_in_media, convert_unix_ts_to_utc, logfunc
from scripts.return_media import ReturnMedia

COLUMNS = ('Channel ID', 'ID', 'Author ID', 'Timestamp', 'Username', 'Contents', 'Attachments')


def _timestamp(value):
    value = value.strip()
    if value.isdigit():
        return convert_unix_ts_to_utc(int(value))
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    except ValueError:
        return value


def _return_folder(path, levels_up):
    """The folder levels_up above a file, or the one above that when it is named content."""
    folder = path.replace('\\', '/')
    for _ in range(levels_up):
        folder = posixpath.dirname(folder)
    if posixpath.basename(folder) == 'content':
        return posixpath.dirname(folder), levels_up + 1
    return folder, levels_up


def _account_ids(context, files):
    """The account ID in each return's user_metadata/user.json, by return folder."""
    accounts = {}
    for path in files:
        if not path.replace('\\', '/').endswith('/user_metadata/user.json'):
            continue
        try:
            with open(path, encoding='utf-8-sig') as f:
                account = json.load(f)
        except (OSError, ValueError) as ex:
            logfunc(f'Could not read {context.get_relative_path(path)}: {ex.__class__.__name__}')
            continue
        if isinstance(account, dict) and account.get('id'):
            accounts[_return_folder(context.get_relative_path(path), 2)[0]] = str(account['id'])
    return accounts


class _Attachments:
    """Finds an attachment by the ID in its address.

    The ID is looked for in the first and the third part of the file name, split at
    underscores: ID_name, or channel_message_ID_name.
    """

    def __init__(self, context, csv_files):
        self.media = ReturnMedia(context, csv_files)
        self.names = {}
        for name in self.media.by_name:
            parts = name.split('_')
            for part in {parts[0], *parts[2:3]}:
                self.names.setdefault(part.split('.')[0], []).append(name)

    def references(self, field, csv_file, levels_up):
        """The media references for the Attachments value of one row."""
        refs = []
        for address in field.split('\n'):
            address = address.strip()
            if not address:
                continue
            parts = urlsplit(address).path.split('/')
            attachment_id = parts[-2] if len(parts) > 1 else parts[0]
            for name in self.names.get(attachment_id, ()):
                found = self.media.find(name, csv_file, levels_up)
                ref = check_in_media(found, name) if found else None
                if ref:
                    refs.append(ref)
                    break
        return refs


def _positions(header, fallback):
    """Where each of COLUMNS is, from the header row, or from fallback when a name is missing."""
    names = [name.strip().lower() for name in header]
    if all(column.lower() in names for column in COLUMNS):
        return [names.index(column.lower()) for column in COLUMNS]
    return [fallback.index(column) for column in COLUMNS]


def read_messages(context, fallback=COLUMNS):
    """Return the message rows of every CSV file found, and the files they came from.

    fallback is the column order used for a file whose header row lacks one of COLUMNS.
    """
    files = [str(path) for path in context.get_files_found()
             if not posixpath.basename(str(path).replace('\\', '/')).startswith('._')]
    csv_files = [path for path in files if path.endswith('.csv')
                 and '/messages/' in path.replace('\\', '/')]
    accounts = _account_ids(context, files)
    attachments = _Attachments(context, csv_files)
    rows = []
    for csv_file in csv_files:
        folder, levels_up = _return_folder(context.get_relative_path(csv_file), 3)
        account_id = accounts.get(folder, '')
        with open(csv_file, encoding='utf-8-sig', errors='backslashreplace', newline='') as f:
            reader = csv.reader(f)
            positions = _positions(next(reader, []), fallback)
            short = 0
            for item in reader:
                if len(item) <= max(positions):
                    short += bool(item)
                    continue
                channel_id, message_id, author_id, timestamp, username, contents, field = (
                    item[position] for position in positions)
                direction = ''
                if account_id and author_id:
                    direction = 'Sent' if author_id.strip() == account_id else 'Received'
                rows.append((_timestamp(timestamp), username, channel_id, contents,
                             attachments.references(field, csv_file, levels_up - 1), field,
                             direction, account_id, message_id, author_id))
        if short:
            logfunc(f'{context.get_relative_path(csv_file)}: {short} rows with too few columns skipped')
    return rows, csv_files
