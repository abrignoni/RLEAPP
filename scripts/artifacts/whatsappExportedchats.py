__artifacts_v2__ = {
    "whatsappExportedchats": {
        "name": "Whatsapp Exported Chat",
        "description": "Messages from a WhatsApp exported chat text file (_chat.txt), with "
                       "continuation lines kept in the preceding message and attached media "
                       "where the file is in the export.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2022-03-12",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Meta (Facebook, Instagram, WhatsApp)",
        "notes": "Bracketed numeric date/time prefixes identify message starts. Timestamp is kept as "
                 "printed text; its date order and time zone are not established. Count is the "
                 "starting line number. Text before the first recognised message is retained "
                 "with a blank timestamp and username. Brackets inside message text are kept. "
                 "Chat Folder is the path, in the input, of the folder that holds the message's "
                 "_chat.txt. Media is the file named by the first attached tag on the message's "
                 "first line, in that folder, or else the only file of that name below it. When the input holds one _chat.txt, the only file of that "
                 "name anywhere in the matched files is used too. Media is blank when no file "
                 "or several files fit.",
        "paths": ('*/*.*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    }
}

import os
import re

from scripts.ilapfuncs import artifact_processor, check_in_media
from scripts.return_media import ReturnMedia


@artifact_processor
def whatsappExportedchats(context):
    data_list = []
    sources = [str(f) for f in context.get_files_found()
               if str(f).endswith('_chat.txt') and not os.path.basename(str(f)).startswith('.')]
    media = ReturnMedia(context, sources)
    for file_found in sources:
        chat_folder = os.path.dirname(str(context.get_relative_path(file_found)))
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
                        media_path = media.find(attach, file_found)
                        thumb = check_in_media(media_path, attach) if media_path else ''
                    pending = [fecha, count, name, mensaje, thumb, chat_folder]
                elif pending is not None:
                    pending[3] += '\n' + line
                elif line:
                    pending = ['', count, '', line, '', chat_folder]
        if pending is not None:
            data_list.append(tuple(pending))

    data_headers = ('Timestamp', 'Count', 'Username', 'Message', ('Media', 'media'), 'Chat Folder')
    return data_headers, data_list, '\n'.join(sources)
