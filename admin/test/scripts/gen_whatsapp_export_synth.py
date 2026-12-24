"""
Generate synthetic WhatsApp chat exports for the whatsappExportedchats test case.

Every name, number, text and file here is made up. The layout of each export follows what was
observed on real exports: the line start, the clock, the invisible characters (U+200E, U+202F),
the line endings, the attachment and omitted-media strings, and the files beside the chat.

Covered, one folder per export:

  - android_es_24h_media: Android, Spanish, 24-hour clock, LF; a group with lines that have no
    sender (marked with U+200E), a multi-line message with an empty line, attachments of several
    kinds, one named but missing, a .txt attachment that is not a chat, an edited and two
    deleted messages, and an empty message
  - android_es_12h_media: Android, Spanish, 12-hour clock with U+202F, CRLF, attachment lines
    without the U+200E mark the other Android exports put before them
  - android_es_without_media: Android, Spanish, exported without media
  - ios_es_media: iOS, Spanish, _chat.txt with U+200E-prefixed '<adjunto: NAME>' tags, a
    document line, a missing file and an edited message
  - ios_es_without_media: iOS, Spanish, exported without media
  - android_en_media: Android, English (US), M/D/YY 12-hour clock, a file named twice and one
    missing
  - android_en_without_media: Android, English (US), exported without media
  - decoys: a log-shaped text file and a notes file, which must add nothing

Usage: python gen_whatsapp_export_synth.py <output zip>
"""
import os
import sys
import zipfile

NB = '\u202f'   # narrow no-break space, inside "a. m." and after "~" in group names
LRM = '\u200e'  # left-to-right mark
AM = f'{NB}a.{NB}m.'
PM = f'{NB}p.{NB}m.'
ENC_ES = ('Los mensajes y las llamadas están cifrados de extremo a extremo. Solo las personas en '
          'este chat pueden leerlos, escucharlos o compartirlos. Obtén más información.')

def fake_bytes(name):
    ext = os.path.splitext(name)[1].lower()
    head = {'.jpg': b'\xff\xd8\xff\xe0', '.opus': b'OggS', '.webp': b'RIFF\x00\x00\x00\x00WEBP',
            '.mp4': b'\x00\x00\x00\x18ftypmp42', '.pdf': b'%PDF-1.4\n', '.vcf': b'BEGIN:VCARD\r\n',
            '.txt': b''}.get(ext, b'')
    return head + b'synthetic ' + name.encode('utf-8')

CASES = {}

# Android, Spanish, 24 hour clock, with media. LF line endings.
CASES['android_es_24h_media'] = dict(
    txt='Chat de WhatsApp con Grupo Prueba.txt', eol='\n',
    lines=[
        f'03/11/2026, 09:05 - {ENC_ES}',
        f'03/11/2026, 09:05 - {LRM}Ana Prueba creó el grupo "Grupo Prueba".',
        f'03/11/2026, 09:06 - {LRM}Ana Prueba añadió a Beto Ejemplo.',
        '03/11/2026, 09:07 - Ana Prueba: Hola a todos',
        '03/11/2026, 09:08 - Beto Ejemplo: Buen día.',
        'Segunda línea del mismo mensaje',
        '',
        'Cuarta línea, después de una vacía',
        f'3/11/2026, 21:40 - Beto Ejemplo: {LRM}IMG-20261103-WA0001.jpg (archivo adjunto)',
        'Foto de la entrada',
        f'3/11/2026, 21:41 - Ana Prueba: {LRM}PTT-20261103-WA0002.opus (archivo adjunto)',
        f'3/11/2026, 21:42 - Beto Ejemplo: {LRM}STK-20261103-WA0003.webp (archivo adjunto)',
        f'3/11/2026, 21:43 - Ana Prueba: {LRM}VID-20261103-WA0004.mp4 (archivo adjunto)',
        f'3/11/2026, 21:44 - Beto Ejemplo: {LRM}Presupuesto 2026.pdf (archivo adjunto)',
        f'3/11/2026, 21:45 - Ana Prueba: {LRM}Carla Inventada.vcf (archivo adjunto)',
        f'3/11/2026, 21:46 - Beto Ejemplo: {LRM}notas.txt (archivo adjunto)',
        f'3/11/2026, 21:47 - Ana Prueba: {LRM}IMG-20261103-WA0005.jpg (archivo adjunto)',
        '12/11/2026, 10:00 - Beto Ejemplo: Nos vemos el martes <Se editó este mensaje.>',
        f'12/11/2026, 10:01 - {LRM}Beto Ejemplo fijó un mensaje.',
        f'12/11/2026, 10:02 - {LRM}+00 0 000 000-0000 se unió con el enlace del grupo.',
        f'12/11/2026, 10:03 - ~{NB}Dani Ficticio: Gracias por sumarme (llegué tarde)',
        '12/11/2026, 10:04 - Ana Prueba: Eliminaste este mensaje.',
        '12/11/2026, 10:05 - Beto Ejemplo: Se eliminó este mensaje.',
        '12/11/2026, 10:06 - Ana Prueba: ',
    ],
    # IMG-...WA0005.jpg is named in the chat but not in the zip, as seen on some real exports.
    media=['IMG-20261103-WA0001.jpg', 'PTT-20261103-WA0002.opus', 'STK-20261103-WA0003.webp',
           'VID-20261103-WA0004.mp4', 'Presupuesto 2026.pdf', 'Carla Inventada.vcf'],
    # A document sent in the chat that is itself a .txt: it must not be read as a chat.
    extra_txt={'notas.txt': 'lista de cosas\npara llevar\n'},
)

# Android, Spanish, 12 hour clock (U+202F inside "a. m."), with media. CRLF line endings.
CASES['android_es_12h_media'] = dict(
    txt='Chat de WhatsApp con Ana Prueba.txt', eol='\r\n',
    lines=[
        f'14/11/2026, 3:20{AM} - {ENC_ES}',
        f'14/11/2026, 3:21{AM} - Ana Prueba: Hola, ¿llegaste?',
        f'14/11/2026, 12:05{PM} - Beto Ejemplo: Sí, recién.',
        'Te mando la foto',
        f'14/11/2026, 12:06{PM} - Beto Ejemplo: IMG-20261114-WA0001.jpg (archivo adjunto)',
        f'14/11/2026, 11:59{PM} - Ana Prueba: PTT-20261114-WA0002.opus (archivo adjunto)',
    ],
    media=['IMG-20261114-WA0001.jpg', 'PTT-20261114-WA0002.opus'],
)

# Android, Spanish, exported "Sin archivos" (without media): the zip holds only the text.
CASES['android_es_without_media'] = dict(
    txt='Chat de WhatsApp con Beto Ejemplo.txt', eol='\n',
    lines=[
        f'5/12/2026, 18:00 - {ENC_ES}',
        '5/12/2026, 18:01 - Beto Ejemplo: <Multimedia omitido>',
        '5/12/2026, 18:02 - Ana Prueba: <Se omitió el mensaje de voz de reproducción única.>',
        '5/12/2026, 18:03 - Beto Ejemplo: <Video note omitted>',
        '5/12/2026, 18:04 - Ana Prueba: <Se omitieron los mensajes de visualización única.>',
        '5/12/2026, 18:05 - Beto Ejemplo: Listo',
    ],
    media=[],
)

# iOS, Spanish, 12 hour clock, with media. CRLF line endings, U+200E before some brackets and tags.
CASES['ios_es_media'] = dict(
    txt='_chat.txt', eol='\r\n',
    lines=[
        f'[14/11/26, 3:20:01{AM}] Ana Prueba: {LRM}{ENC_ES}',
        f'[14/11/26, 3:21:05{AM}] Ana Prueba: Hola, ¿llegaste?',
        f'[14/11/26, 12:22:10{PM}] Beto Ejemplo: Sí, recién.',
        'Te mando la foto',
        f'{LRM}[14/11/26, 12:22:40{PM}] Beto Ejemplo: {LRM}<adjunto: 00000005-PHOTO-2026-11-14-12-22-40.jpg>',
        f'{LRM}[14/11/26, 12:23:15{PM}] Ana Prueba: {LRM}<adjunto: 00000006-AUDIO-2026-11-14-12-23-15.opus>',
        f'{LRM}[14/11/26, 12:24:00{PM}] Beto Ejemplo: {LRM}<adjunto: 00000007-STICKER-2026-11-14-12-24-00.webp>',
        f'{LRM}[14/11/26, 12:25:30{PM}] Ana Prueba: Presupuesto 2026.pdf • {LRM}3 páginas {LRM}<adjunto: 00000008-Presupuesto 2026.pdf>',
        f'{LRM}[14/11/26, 12:26:00{PM}] Beto Ejemplo: {LRM}<adjunto: 00000009-Carla Inventada.vcf>',
        f'{LRM}[14/11/26, 12:27:00{PM}] Ana Prueba: {LRM}<adjunto: 00000010-PHOTO-2026-11-14-12-27-00.jpg>',
        f'[15/11/26, 9:00:00{AM}] Beto Ejemplo: Nos vemos el martes {LRM}<Se editó este mensaje.>',
        f'[15/11/26, 9:01:00{AM}] Ana Prueba: {LRM}Se eliminó este mensaje.',
        f'[15/11/26, 9:02:00{AM}] Beto Ejemplo: {LRM}Llamada. {LRM}Sin respuesta',
    ],
    # 00000010-PHOTO is named in the chat but not in the zip.
    media=['00000005-PHOTO-2026-11-14-12-22-40.jpg', '00000006-AUDIO-2026-11-14-12-23-15.opus',
           '00000007-STICKER-2026-11-14-12-24-00.webp', '00000008-Presupuesto 2026.pdf',
           '00000009-Carla Inventada.vcf'],
)

# iOS, Spanish, 24 hour clock, exported without media.
CASES['ios_es_without_media'] = dict(
    txt='_chat.txt', eol='\r\n',
    lines=[
        f'[5/12/26, 18:00:00] Beto Ejemplo: {LRM}{ENC_ES}',
        f'{LRM}[5/12/26, 18:01:00] Beto Ejemplo: {LRM}imagen omitida',
        f'{LRM}[5/12/26, 18:02:00] Ana Prueba: {LRM}audio omitido',
        '[5/12/26, 18:03:00] Beto Ejemplo: Listo',
    ],
    media=[],
)

ENC_EN = 'Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them. *Learn more*'

# Android, English (United States): month first, two digit year, "7:09 PM" with U+202F. LF.
CASES['android_en_media'] = dict(
    txt='WhatsApp Chat with Ana Test.txt', eol='\n',
    lines=[
        f'11/21/26, 7:09{NB}PM - {ENC_EN}',
        f'11/21/26, 7:10{NB}PM - Ana Test: Hi, are you there?',
        f'11/21/26, 7:11{NB}PM - Ben Sample: https://example.com/a/b',
        f'11/21/26, 7:14{NB}PM - Ana Test: \U0001F44D',
        f'11/21/26, 7:15{NB}PM - Ben Sample: {LRM}PTT-20261121-WA0000.opus (file attached)',
        f'11/21/26, 7:17{NB}PM - Ana Test: {LRM}IMG-20261121-WA0001.jpg (file attached)',
        'At the door',
        f'11/21/26, 7:20{NB}PM - Ben Sample: You deleted this message',
        f'11/21/26, 7:23{NB}PM - Ana Test: {LRM}VID-20261121-WA0002.mp4 (file attached)',
        'Short clip',
        f'11/21/26, 7:24{NB}PM - Ben Sample: This message was deleted',
        f'11/21/26, 7:25{NB}PM - Ana Test: First line',
        'second line',
        f'11/21/26, 7:28{NB}PM - Ben Sample: ',
        f'12/7/26, 12:01{NB}PM - Ana Test: {LRM}IMG-20261207-WA0003.jpg (file attached)',
        f'12/7/26, 12:02{NB}PM - Ben Sample: {LRM}VID-20261121-WA0002.mp4 (file attached)',
        f'12/13/26, 12:56{NB}AM - You scheduled a message',
        f'12/13/26, 1:05{NB}AM - Ana Test: See you',
    ],
    # IMG-...WA0003.jpg is named but not in the zip; VID-...WA0002.mp4 is named twice (forwarded).
    media=['PTT-20261121-WA0000.opus', 'IMG-20261121-WA0001.jpg', 'VID-20261121-WA0002.mp4'],
)

# Android, English (United States), exported without media.
CASES['android_en_without_media'] = dict(
    txt='WhatsApp Chat with Ben Sample.txt', eol='\n',
    lines=[
        f'11/21/26, 7:09{NB}PM - {ENC_EN}',
        f'11/21/26, 7:15{NB}PM - Ben Sample: <Media omitted>',
        f'11/21/26, 7:16{NB}PM - Ana Test: <Media omitted>',
        f'11/21/26, 7:20{NB}PM - Ben Sample: You deleted this message',
        f'11/21/26, 7:21{NB}PM - Ana Test: Done',
    ],
    media=[],
)

def build(out_zip):
    with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as z:
        for case, c in CASES.items():
            text = c['eol'].join(c['lines']) + c['eol']
            files = {c['txt']: text.encode('utf-8')}
            for m in c['media']:
                files[m] = fake_bytes(m)
            for name, body in c.get('extra_txt', {}).items():
                files[name] = body.encode('utf-8')
            for name, data in files.items():
                z.writestr(f'{case}/{name}', data)
        z.writestr('decoys/app.txt', '2026-11-03 09:05:00 - INFO service started\n')
        z.writestr('decoys/notes.txt', 'Case notes\n03/11/2026, 09:05 - not a chat line\n')


if __name__ == '__main__':
    build(sys.argv[1])
