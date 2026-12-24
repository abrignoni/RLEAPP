__artifacts_v2__ = {
    "whatsappExportedchats": {
        "name": "Whatsapp Exported Chat",
        "description": "Messages from a WhatsApp exported chat text file, in the iOS or the "
                       "Android layout, with lines that do not start like a message kept in the "
                       "preceding message, and attached media when one file fits the name the "
                       "message gives.",
        "author": "@AlexisBrignoni, Codex, @Maxitelmo, Claude",
        "creation_date": "2022-03-12",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "A file named _chat.txt is read in the iOS layout, '[date, time] Name: text'. Any "
                 "other .txt file whose name does not start with a dot is read as a chat when its "
                 "first non-empty line starts with a numeric date, a comma and a time, either in "
                 "brackets (the iOS layout) or followed by ' - ' (the Android layout, 'date, time - "
                 "Name: text'). A short AM/PM mark can follow the time. A longer word there is "
                 "accepted only in a file already chosen as iOS. The comma is not needed in the "
                 "Android layout when the file name contains 'whatsapp'. Any other .txt file whose "
                 "name ends in _chat.txt is read in the iOS layout. A text file that is not a chat "
                 "but starts the same way is read as one. A .txt file with 'whatsapp' in its name "
                 "that is not read as a chat, and a chat file that cannot be read, are logged. The "
                 "layout chosen for a file is used for all its lines, and a line inside a message "
                 "that has the shape of a message start, such as pasted chat text, becomes its own "
                 "row. Timestamp is kept as printed text; its date order and time zone are not "
                 "established. Count is the starting line number. Text before the first recognised "
                 "message is retained with a blank timestamp and username. Brackets inside message "
                 "text are kept, and U+200E is removed from Message. Username is the text between "
                 "the message start and the first ': ', and is blank when there is no ': '. It is "
                 "also blank on an Android line with U+200E right after ' - '. Any other line is "
                 "split at the first ': ' even when it has no sender, so an event naming a group "
                 "with a colon puts part of the sentence in Username. On iOS a WhatsApp notice, such "
                 "as the encryption notice, can also have a name in Username. Chat File is the name "
                 "of the text file. Chat Folder is the path, in the input, of the folder that holds "
                 "it, and is blank when the file is at the top of the input. Media is the file named "
                 "on the message's first line. On iOS it is named by the first '<attached: NAME>', "
                 "typed text included, or by U+200E followed by '<word: NAME>', where word has no "
                 "space or digit. On Android it is named by text that is wholly 'NAME.ext (words)', "
                 "where words has no digit or parenthesis. When a message with a sender has such "
                 "text starting with U+200E, text without that mark names a file only when its words "
                 "are the same as on a marked one. Otherwise any text of that shape, typed text "
                 "included, names one. The file is the one of that name in the chat's folder, or "
                 "else the only one below it. When only one file is read as a chat, the only file of "
                 "that name among the matched files is used too, even outside the export. Media is "
                 "blank when no file or several files fit. The layouts were checked against private "
                 "exports: Android in Spanish and English, and iOS in Spanish. The Android layout "
                 "without the comma comes from a published parser and was not seen in an export. iOS "
                 "exports in English, WhatsApp Business exports and other device languages were not "
                 "among them, and the '<attached: NAME>' tag was not seen in them.",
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
# The comma after the date tells a chat from most log files.
FIRST_LINE = re.compile(r'^\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4},')
IOS_FIRST_LINE = re.compile(r'^\[\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4},\s+\d{1,2}:\d{2}(?::\d{2})?'
                            + AM_PM + r'\]')
IOS_TAG = re.compile(r'\u200e<[^<>:\d\s]+: ([^<>]+)>|<attached: ([^<>]+)>')
ANDROID_ATTACHED = re.compile(r'^(.+\.[^\W_]{1,8}) \(([^\d()]+)\)$')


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
    named = 'whatsapp' in name.lower()
    # A published parser also reads Android exports with no comma after the date. Without it the
    # file name has to say what the file is.
    if ANDROID_START.match(line) and (named or FIRST_LINE.match(line)):
        return 'android'
    if name.endswith('_chat.txt'):
        return 'ios'
    if named:
        logfunc(f'{name} was not read as a chat: its first line is in neither known layout')
    return None


def _ios_message(raw):
    """Split an iOS line into (timestamp, username, message, attached name, words, marked), or None."""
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
    return fecha, name, mensaje, (tag.group(1) or tag.group(2)) if tag else '', '', True


def _android_message(raw):
    """Split an Android line into (timestamp, username, message, attached name, words, marked), or None.

    words is the text in parentheses after the attached name, such as 'file attached'. marked says
    whether the message starts with U+200E, as some attachment lines do.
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
    attach, words = attached.groups() if attached else ('', '')
    return fecha, name, mensaje.replace(LRM, ''), attach, words, marked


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
        # The words of marked attachment lines (they have a sender) tell unmarked ones from typed text.
        marked_words = {parts[4] for parts in parsed if parts and parts[1] and parts[3] and parts[5]}
        pending = None
        for count, (raw, parts) in enumerate(zip(lines, parsed), start=1):
            if parts:
                if pending is not None:
                    data_list.append(tuple(pending))
                fecha, name, mensaje, attach, words, marked = parts
                thumb = ''
                if attach and (marked or not marked_words or words in marked_words):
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
