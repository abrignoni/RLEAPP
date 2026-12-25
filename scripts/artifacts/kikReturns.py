def _meta(name, paths, icon, multiline_columns=None, notes="", updated="2026-12-24",
          output_types="standard"):
    meta = {"name": f"Kik - {name}",
            "description": f"{name} from a Kik law enforcement return.",
            "author": "@AlexisBrignoni", "creation_date": "2021-08-17",
            "last_update_date": updated, "requirements": "none",
            "category": "Kik", "notes": notes, "paths": paths,
            "output_types": output_types, "artifact_icon": icon}
    if multiline_columns:
        meta["multiline_columns"] = multiline_columns
    return meta


_ZONE_NOTE = ("A Timestamp stored as digits is read as Unix time. A date and time in ISO form is "
              "converted to UTC from the zone it gives, or read as UTC when it gives none. Any other form is kept as stored, as text. Columns are taken by their "
              "position in the line, and a line with too few of them is not reported or logged. No source "
              "for the UTC reading or for the layout is recorded here.")

_MEDIA_NOTES = ("Content is the file whose name, with or without its extension, is the "
                "Content ID, looked for under the folder that holds the logs folder. When the input holds "
                "one such log, and no file under that folder fits, the only file of that name "
                "anywhere in the matched files is used. Such a file is not shown to belong to the same "
                "return. Content is blank when no file or several files fit. " + _ZONE_NOTE)

__artifacts_v2__ = {
    "kikBind": _meta("Bind", ('*/logs/bind.txt',), "log-in", notes=_ZONE_NOTE),
    "kikChatPlatformSentReceived": _meta("Chat Platform Sent Received",
                                         ('*/logs/chat_platform_sent_received.txt',), "repeat",
                                         notes=_ZONE_NOTE),
    "kikChatPlatformSent": _meta("Chat Platform Sent", ('*/logs/chat_platform_sent.txt', '*/content/*'), "send",
                                 notes=_MEDIA_NOTES),
    "kikChatSentReceived": _meta("Chat Sent Received", ('*/logs/chat_sent_received.txt',),
                                 "message-square", notes=_ZONE_NOTE),
    "kikChatSent": _meta("Chat Sent", ('*/logs/chat_sent.txt',), "message-circle",
                          notes=_ZONE_NOTE),
    "kikAbuseReport": _meta("Abuse Report", ('*/logs/*abuse',), "alert-triangle",
                            multiline_columns=["Data"], output_types=['html', 'tsv', 'lava'],
                            notes="Report Header (as stored) is the whole header line. Report From is its third "
                                  "word. That it names the person who made the report is not "
                                  "established here. Report Time (as stored) is the text after the "
                                  "header's fourth word. What the time refers to and its zone, "
                                  "when none is given, are not established here, so it is not "
                                  "converted and not in the timeline. Data is the lines that "
                                  "follow the header. Lines before the first header are listed "
                                  "with no header."),
    "kikFriendAdded": _meta("Friend Added", ('*/logs/friend_added.txt',), "user-plus",
                             notes=_ZONE_NOTE),
    "kikGroupReceiveMsgPlatform": _meta("Group Receive Msg Platform",
                                        ('*/logs/group_receive_msg_platform.txt', '*/content/*'),
                                        "download", notes=_MEDIA_NOTES),
    "kikGroupReceiveMsg": _meta("Group Receive Msg", ('*/logs/group_receive_msg.txt',), "users",
                                notes=_ZONE_NOTE),
    "kikGroupSendMsgPlatform": _meta("Group Send Msg Platform",
                                     ('*/logs/group_send_msg_platform.txt', '*/content/*'),
                                     "upload", notes=_MEDIA_NOTES),
    "kikGroupSendMsg": _meta("Group Send Msg", ('*/logs/group_send_msg.txt',), "users",
                             notes=_ZONE_NOTE),
    "kikTextMessageData": _meta("Text Message Data",
                                ('*/content/text-msg-data/*data-text.csv',), "file-text",
                                notes=_ZONE_NOTE),
    "kikBinds": _meta("Binds", ('*/content/text-msg-data/*binds.csv',), "link",
                      notes=_ZONE_NOTE),
}

import csv
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, check_in_media
from scripts.return_media import ReturnMedia


def utf8_in_extended_ascii(input_string, *, raise_on_unexpected=False):
    """Returns a tuple of bool (whether mis-encoded utf-8 is present) and str (the converted)."""
    output = []
    is_in_multibyte = False
    multibytes_expected = 0
    multibyte_buffer = []
    mis_encoded_utf8_present = False

    def handle_bad_data(index, character):
        if not raise_on_unexpected:
            output.extend(multibyte_buffer)
            multibyte_buffer.clear()
            output.append(character)
            nonlocal is_in_multibyte
            is_in_multibyte = False
            nonlocal multibytes_expected
            multibytes_expected = 0
        else:
            raise ValueError(f"Expected multibyte continuation at index: {index}")

    for idx, char in enumerate(input_string):
        code_point = ord(char)
        if code_point <= 0x7f or code_point > 0xf4:
            if not is_in_multibyte:
                output.append(char)
            else:
                handle_bad_data(idx, char)
        else:
            if (code_point & 0xc0) == 0x80:
                if is_in_multibyte:
                    multibyte_buffer.append(char)
                else:
                    handle_bad_data(idx, char)
            else:
                if not is_in_multibyte:
                    while (code_point & 0x80) != 0:
                        multibytes_expected += 1
                        code_point <<= 1
                    multibyte_buffer.append(char)
                    is_in_multibyte = True
                else:
                    handle_bad_data(idx, char)

        if is_in_multibyte and len(multibyte_buffer) == multibytes_expected:
            utf_8_character = bytes(ord(x) for x in multibyte_buffer).decode("utf-8")
            output.append(utf_8_character)
            multibyte_buffer.clear()
            is_in_multibyte = False
            multibytes_expected = 0
            mis_encoded_utf8_present = True

    if multibyte_buffer:
        handle_bad_data(len(input_string), "")

    return mis_encoded_utf8_present, "".join(output)


def _utf8(value):
    return utf8_in_extended_ascii(value or '')[1]


def _ts(value):
    if value in (None, ''):
        return ''
    text = str(value).strip()
    if text.isdigit():
        return convert_unix_ts_to_utc(int(text))
    try:
        dt = datetime.fromisoformat(text.replace('Z', '+00:00'))
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    except ValueError:
        return value


def _sources(context, test):
    """The found files whose name passes test, hidden files left out."""
    return [str(f) for f in context.get_files_found()
            if not os.path.basename(str(f)).startswith('.') and test(os.path.basename(str(f)))]


def _tab(context, basename, headers, build_row, min_len, media_index=None):
    """Read a tab-separated log. With media_index, end each row with the file that column names."""
    data_list = []
    sources = _sources(context, lambda base: base.startswith(basename))
    media = ReturnMedia(context, sources) if media_index is not None else None
    for file_found in sources:
        with open(file_found, encoding='unicode_escape') as f:
            for item in csv.reader(f, delimiter='\t'):
                if len(item) < min_len:
                    continue
                row = build_row(item)
                if media:
                    name = item[media_index].strip()
                    found = media.find(name, file_found, levels_up=1, any_extension=True)
                    row += (check_in_media(found, name) if found else '',)
                data_list.append(row)
    return tuple(headers), data_list, '\n'.join(sources)


@artifact_processor
def kikBind(context):
    headers = (('Timestamp', 'datetime'), 'User', 'IP', 'Port', 'Info')
    return _tab(context, 'bind.txt', headers,
                lambda item: (_ts(item[4]), item[1], item[2], item[3], item[5]), 6)


@artifact_processor
def kikChatPlatformSentReceived(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Friend User', 'IP', 'APP', 'CID')
    return _tab(context, 'chat_platform_sent_received.txt', headers,
                lambda item: (_ts(item[3]), item[0], item[1], item[2], item[4], item[5]), 6)


@artifact_processor
def kikChatPlatformSent(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Other User', 'App', 'IP', 'Content ID',
               ('Content', 'media'))
    return _tab(context, 'chat_platform_sent.txt', headers,
                lambda item: (_ts(item[6]), item[1], item[2], item[3], item[5], item[4]), 7,
                media_index=4)


@artifact_processor
def kikChatSentReceived(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Other User', 'Info 1', 'Info 2')
    return _tab(context, 'chat_sent_received.txt', headers,
                lambda item: (_ts(item[5]), item[1], item[2], item[3], item[4]), 6)


@artifact_processor
def kikChatSent(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Other User', 'Info', 'IP')
    return _tab(context, 'chat_sent.txt', headers,
                lambda item: (_ts(item[5]), item[1], item[2], item[3], item[4]), 6)


@artifact_processor
def kikFriendAdded(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Other User')
    return _tab(context, 'friend_added.txt', headers,
                lambda item: (_ts(item[3]), item[1], item[2]), 4)


@artifact_processor
def kikGroupReceiveMsgPlatform(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Field', 'Other User', 'App', 'Info',
               'Content ID', ('Content', 'media'))
    return _tab(context, 'group_receive_msg_platform.txt', headers,
                lambda item: (_ts(item[7]), item[1], item[2], item[3], item[4], item[6], item[5]), 8,
                media_index=5)


@artifact_processor
def kikGroupReceiveMsg(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Value', 'Other User', 'Info 1', 'Info 2')
    return _tab(context, 'group_receive_msg.txt', headers,
                lambda item: (_ts(item[6]), item[1], item[2], item[3], item[4], item[5]), 7)


@artifact_processor
def kikGroupSendMsgPlatform(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Field', 'Other User', 'App', 'IP', 'Content ID',
               ('Content', 'media'))
    return _tab(context, 'group_send_msg_platform.txt', headers,
                lambda item: (_ts(item[7]), item[1], item[2], item[3], item[4], item[6], item[5]), 8,
                media_index=5)


@artifact_processor
def kikGroupSendMsg(context):
    headers = (('Timestamp', 'datetime'), 'User', 'Field 1', 'Other User', 'Field 2', 'IP')
    return _tab(context, 'group_send_msg.txt', headers,
                lambda item: (_ts(item[6]), item[1], item[2], item[3], item[4], item[5]), 7)


@artifact_processor
def kikAbuseReport(context):
    data_list = []
    sources = _sources(context, lambda base: base.endswith('abuse'))
    for file_found in sources:
        header = report_time = report_from = ''
        in_report = False
        lines = []
        with open(file_found, encoding='unicode_escape') as f:
            for line in f:
                if line.startswith('-------Report'):
                    if in_report or lines:
                        data_list.append((report_time, report_from, header, '\n'.join(lines)))
                        lines = []
                    in_report = True
                    parts = line.split(' ')
                    report_from = parts[2] if len(parts) > 2 else ''
                    header = line.strip()
                    report_time = ' '.join(parts[4:]).strip()
                else:
                    lines.append(line.removesuffix('\n'))
            if in_report or lines:
                data_list.append((report_time, report_from, header, '\n'.join(lines)))
    data_headers = ('Report Time (as stored)', 'Report From', 'Report Header (as stored)', 'Data')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def kikTextMessageData(context):
    data_list = []
    sources = _sources(context, lambda base: base.endswith('data-text.csv'))
    for file_found in sources:
        with open(file_found, encoding='unicode_escape') as f:
            for item in csv.reader(f, delimiter=','):
                if len(item) < 10:
                    continue
                data_list.append((_ts(item[9]), item[4], item[5], _utf8(item[3]), item[6], item[7],
                                  item[0]))
    data_headers = (('Timestamp', 'datetime'), 'Sender ID', 'Receiver ID', 'Message', 'IP', 'Port',
                    'Message ID')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def kikBinds(context):
    data_list = []
    sources = _sources(context, lambda base: base.endswith('binds.csv'))
    for file_found in sources:
        with open(file_found, encoding='unicode_escape') as f:
            for item in csv.reader(f, delimiter=','):
                if len(item) < 5:
                    continue
                data_list.append((_ts(item[3]), item[0], item[1], item[2], item[4]))
    data_headers = (('Timestamp', 'datetime'), 'Sender ID', 'IP', 'Port', 'Device')
    return data_headers, data_list, '\n'.join(sources)
