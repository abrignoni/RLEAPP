__artifacts_v2__ = {
    "whatsappExportedchats": {
        "name": "Whatsapp Exported Chat",
        "description": "Messages from a WhatsApp exported chat text file (_chat.txt), with "
                       "continuation lines kept in the preceding message and attached media "
                       "where the named file is in the same folder as the _chat.txt.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2022-03-12",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "Bracketed numeric date/time prefixes identify message starts. Timestamp is kept as "
                 "printed text; its date order and time zone are not established. Count is the "
                 "starting line number. Text before the first recognised message is retained "
                 "with a blank timestamp and username. Brackets inside message text are kept. "
                 "Media is the file named by the first <attached: name> tag on a message's first "
                 "line, taken only from the folder of that _chat.txt. A tag on a continuation "
                 "line, a second tag, or a name holding a path separator gets no media.",
        "paths": ('*/*_chat.txt',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    }
}

import os
import posixpath
import re

from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc


def _glob_escape(text):
    return ''.join(f'[{char}]' if char in '[]*?' else char for char in text)


def _source_path(seeker, path):
    info = seeker.file_infos.get(str(path))
    source = getattr(info, 'source_path', None)
    return source.replace('\\', '/').lstrip('/') if isinstance(source, str) else None


def _attachment(context, chat_file, name):
    """Media for the file name attached in chat_file, from that chat's own folder only.

    The paths pattern finds only the _chat.txt, so the named file is staged here with a
    search for that one path in the evidence.
    """
    if '/' in name or '\\' in name:
        logfunc(f'Attached file "{name}" holds a path separator; no media taken')
        return ''
    seeker = context.get_seeker()
    chat_source = _source_path(seeker, chat_file) if seeker else None
    if chat_source is None:
        return ''
    folder = posixpath.dirname(chat_source)
    wanted = posixpath.join(folder, name) if folder else name
    for hit in seeker.search('*/' + _glob_escape(wanted)):
        if _source_path(seeker, hit) == wanted:
            return check_in_media(str(hit), name) or ''
    logfunc(f'Attached file "{name}" is not in the folder of its _chat.txt')
    return ''


@artifact_processor
def whatsappExportedchats(context):
    data_list = []
    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('_chat.txt') or os.path.basename(file_found).startswith('.'):
            continue
        source_path = file_found
        pending = None
        with open(file_found, encoding='utf-8', errors='backslashreplace') as f:
            for count, line in enumerate(f, start=1):
                line = line.replace(chr(0x200e), '').rstrip('\r\n')
                match = re.match(
                    r'^\[(\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4},?\s+'
                    r'\d{1,2}:\d{2}(?::\d{2})?[^\]]*)\]\s?(.*)$', line)
                if match:
                    if pending is not None:
                        data_list.append(tuple(pending))
                    fecha, message = match.groups()
                    name, separator, mensaje = message.partition(': ')
                    if not separator:
                        name, mensaje = '', message
                    thumb = ''
                    attached = re.search(r'<attached: ([^>]+)>', mensaje)
                    if attached:
                        attach = attached.group(1)
                        thumb = _attachment(context, file_found, attach)
                    pending = [fecha, count, name, mensaje, thumb]
                elif pending is not None:
                    pending[3] += '\n' + line
                elif line:
                    pending = ['', count, '', line, '']
        if pending is not None:
            data_list.append(tuple(pending))

    data_headers = ('Timestamp', 'Count', 'Username', 'Message', ('Media', 'media'))
    return data_headers, data_list, context.get_relative_path(source_path)
