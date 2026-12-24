__artifacts_v2__ = {
    "whatsappExportedchats": {
        "name": "Whatsapp Exported Chat",
        "description": "Messages from a WhatsApp exported chat text file, in the iOS or the Android "
                       "layout, with continuation lines kept in the preceding message and attached "
                       "media when a file of the name it gives is found.",
        "author": "@AlexisBrignoni, Codex, @Maxitelmo, Claude",
        "creation_date": "2022-03-12",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "A file named _chat.txt is read in the iOS layout, '[date, time] Name: text'. Any other "
                 ".txt file is read as a chat when its first non-empty line starts with a numeric date "
                 "followed by a comma and a time, with at most an AM/PM mark after it, either in "
                 "brackets (the iOS layout) or followed by ' - ' (the Android layout, 'date, time - "
                 "Name: text'); that comma was on the first line of every tested export. Any other file "
                 "whose name ends in _chat.txt and whose first line is not in the Android layout is read "
                 "in the iOS layout, as before. A text file that is not a chat but starts the same way "
                 "is read as one. A file named like a WhatsApp export that is not read, and a chat file "
                 "that cannot be read, are logged. The layout of the first line identifies message "
                 "starts in the rest of that file. Timestamp is kept as printed text; its date order and "
                 "time zone are not established. Count is the starting line number. Text before the "
                 "first recognised message is retained with a blank timestamp and username. Brackets "
                 "inside message text are kept. Username is the text before the first ': '. An Android "
                 "line whose text starts with U+200E has a blank Username: in tested exports that mark "
                 "started most lines without a sender and no line with one. An Android line without the "
                 "mark whose text holds ': ', such as a group name with a colon, is still split there. "
                 "Chat File is the name of the text file; in tested Android exports the default name "
                 "names the chat. Chat Folder is the path, in the input, of the folder that holds the "
                 "text file. Media is the file named on the message's first line: on iOS by '<attached: "
                 "NAME>' or by U+200E followed by '<word: NAME>', and on Android by a first line that is "
                 "wholly 'NAME.ext (words)'. When an Android file has such a line that starts with "
                 "U+200E, as attachment lines do in exports that mark them, only lines with the mark "
                 "name a file; in a file with no marked line, an unmarked line of that shape, typed text "
                 "included, names one too. It is the file of that name in that folder, or else the only "
                 "one below it. When the input holds one chat file, the only file of that name anywhere "
                 "in the input is used too, even outside the export. Media is blank when no file or "
                 "several files fit. Not seen in tested exports: iOS exports in English, WhatsApp "
                 "Business exports, and device languages other than English and Spanish.",
        "paths": ('*/*.*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    }
}

import os
import re

from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc
from scripts.return_media import ReturnMedia

LRM = '\u200e'
IOS_START = re.compile(r'^\[(\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4},?\s+'
                       r'\d{1,2}:\d{2}(?::\d{2})?[^\]]*)\]\s?(.*)$')
# After the time, an AM/PM mark such as '\u202fPM', '\u202fa.\u202fm.' or ' a.m.' can come.
AM_PM = r'(?:\s[^\W\d_]{1,2}(?:\.\s?[^\W\d_]{1,2})?\.?)?'
ANDROID_START = re.compile(r'^(\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4},?\s+'
                           r'\d{1,2}:\d{2}(?::\d{2})?' + AM_PM + r')\s-\s(.*)$')
# A comma follows the date on the first line of every tested export; log lines lack it.
FIRST_LINE = re.compile(r'^\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4},')
IOS_FIRST_LINE = re.compile(r'^\[\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4},\s+\d{1,2}:\d{2}(?::\d{2})?'
                            + AM_PM + r'\]')
IOS_TAG = re.compile(r'\u200e<[^<>:\d\s]+: ([^<>]+)>|<attached: ([^<>]+)>')
ANDROID_ATTACHED = re.compile(r'^(.+\.[^\W_]{1,8}) \([^\d()]+\)$')


def _layout(path):
    """Return 'ios' or 'android' for a chat text file, or None for any other text file."""
    name = os.path.basename(path)
    if name == '_chat.txt':
        return 'ios'
    line = ''
    try:
        with open(path, encoding='utf-8-sig', errors='backslashreplace') as f:
            for line in f:
                line = line.rstrip()
                if line.strip():
                    break
    except OSError as ex:
        logfunc(f'Could not read {name}: {ex.strerror}')
        return None
    # Each check sees the line as the parser for that layout will.
    ios_line = line.replace(LRM, '')
    if IOS_FIRST_LINE.match(ios_line):
        return 'ios'
    if FIRST_LINE.match(line) and ANDROID_START.match(line):
        return 'android'
    if name.endswith('_chat.txt'):
        return 'ios'
    if 'whatsapp' in name.lower():
        logfunc(f'{name} was not read as a chat: its first line is in neither known layout')
    return None


def _ios_message(raw):
    """Split an iOS line into (timestamp, username, message, attached name, marked), or None."""
    match = IOS_START.match(raw.replace(LRM, ''))
    if not match:
        return None
    fecha, message = match.groups()
    name, separator, mensaje = message.partition(': ')
    if not separator:
        name, mensaje = '', message
    # The tag is looked for in the message, after the sender, as the raw line holds it.
    start = raw.find(']') + 1
    if separator:
        start = raw.find(': ', start) + 2
    tag = IOS_TAG.search(raw, start)
    return fecha, name, mensaje, (tag.group(1) or tag.group(2)) if tag else '', True


def _android_message(raw):
    """Split an Android line into (timestamp, username, message, attached name, marked), or None.

    marked says whether the message starts with U+200E, as attachment lines do in exports that
    mark them.
    """
    match = ANDROID_START.match(raw)
    if not match:
        return None
    fecha, message = match.groups()
    name, separator, mensaje = message.partition(': ')
    if message.startswith(LRM) or not separator:
        name, mensaje = '', message
    marked = mensaje.startswith(LRM)
    # Only the leading mark is dropped from the name: an exported file name can hold one too.
    attached = ANDROID_ATTACHED.match(mensaje[1:] if marked else mensaje)
    return fecha, name, mensaje.replace(LRM, ''), attached.group(1) if attached else '', marked


@artifact_processor
def whatsappExportedchats(context):
    data_list = []
    sources = []
    for found in map(str, context.get_files_found()):
        if found.lower().endswith('.txt') and not os.path.basename(found).startswith('.'):
            layout = _layout(found)
            if layout:
                sources.append((found, layout))
    media = ReturnMedia(context, [found for found, _ in sources])
    for file_found, layout in sources:
        relative = str(context.get_relative_path(file_found))
        chat_folder, chat_file = os.path.split(relative)
        split = _ios_message if layout == 'ios' else _android_message
        try:
            with open(file_found, encoding='utf-8-sig', errors='backslashreplace') as f:
                lines = [raw.rstrip('\r\n') for raw in f]
        except OSError as ex:
            logfunc(f'Could not read {chat_file}: {ex.strerror}')
            continue
        parsed = [split(raw) for raw in lines]
        # A file that marks attachment lines (they have a sender) makes unmarked ones text.
        needs_mark = any(parts and parts[1] and parts[3] and parts[4] for parts in parsed)
        pending = None
        for count, (raw, parts) in enumerate(zip(lines, parsed), start=1):
            if parts:
                if pending is not None:
                    data_list.append(tuple(pending))
                fecha, name, mensaje, attach, marked = parts
                thumb = ''
                if attach and (marked or not needs_mark):
                    media_path = media.find(attach, file_found)
                    thumb = check_in_media(media_path, attach) if media_path else ''
                pending = [fecha, count, name, mensaje, thumb, chat_folder, chat_file]
                continue
            line = raw.replace(LRM, '')
            if pending is not None:
                pending[3] += '\n' + line
            elif line:
                pending = ['', count, '', line, '', chat_folder, chat_file]
        if pending is not None:
            data_list.append(tuple(pending))

    data_headers = ('Timestamp', 'Count', 'Username', 'Message', ('Media', 'media'), 'Chat Folder',
                    'Chat File')
    return data_headers, data_list, '\n'.join(found for found, _ in sources)
