__artifacts_v2__ = {
    "accPinger": {
        "name": "Pinger - Account",
        "description": "HTML of each .docx file whose text contains the letters Pinger. Written for the account "
                       "document of a Pinger law enforcement return.",
        "author": "@AlexisBrignoni",
        "creation_date": "2023-07-17",
        "last_update_date": "2026-12-06",
        "requirements": "mammoth",
        "category": "Pinger",
        "notes": "A .docx file gives a row only when its text contains the letters Pinger in any case. "
                 "The module does not check that a document is an account record. The text checked is "
                 "the document body as extracted by the mammoth library, plus the text of the header, "
                 "footer, footnote and endnote parts that carry the standard part names. A name that "
                 "appears only in an image, such as a logo, only in a link address, only in a comment "
                 "or only in deleted tracked-change text is not seen, and that document gives no row. "
                 "No rows does not show that the input holds no Pinger document. This check was "
                 "written without a real Pinger return to run it on. A .docx file that cannot be read "
                 "as a Word document is skipped and named in the log. User Data is the HTML the "
                 "mammoth library produces from the document body and its footnotes and endnotes. "
                 "Page headers and footers are not in it, so open the source document to see "
                 "everything. The tags and entities in the stored value are the converter's. The "
                 "HTML report shows that markup as escaped text and does not render it. When more "
                 "than one document gives a row, a Source File column is added with the "
                 "evidence-relative path of each row's document.",
        "paths": ('*/*.docx',),
        "output_types": ['html', 'tsv', 'lava'],
        "multiline_columns": ["User Data"],
        "artifact_icon": "user",
    }
}

import os
import re
import zipfile
import xml.etree.ElementTree as ET
from xml.parsers.expat import ExpatError

import mammoth

from scripts.ilapfuncs import artifact_processor, logfunc

_W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
_SIDE_PARTS = re.compile(r'word/(header\d*|footer\d*|footnotes|endnotes)\.xml')


def _side_text(docx_file):
    """Text of the document's page headers, footers, footnotes and endnotes."""
    parts = []
    with zipfile.ZipFile(docx_file) as package:
        for name in sorted(package.namelist()):
            if _SIDE_PARTS.fullmatch(name):
                root = ET.fromstring(package.read(name))
                # Word splits a word across runs, so the runs of one paragraph join with no space.
                parts.extend(''.join(node.text or '' for node in paragraph.iter(f'{_W}t'))
                             for paragraph in root.iter(f'{_W}p'))
    return ' '.join(parts)


def _names_pinger(docx_file):
    """True when the body, headers, footers, footnotes or endnotes contain Pinger, in any case."""
    body = mammoth.extract_raw_text(docx_file).value
    docx_file.seek(0)
    return 'pinger' in (body + ' ' + _side_text(docx_file)).casefold()


@artifact_processor
def accPinger(context):
    documents = []
    for file_found in sorted(str(f) for f in context.get_files_found()):
        basename = os.path.basename(file_found)
        if basename.startswith('~') or basename.startswith('.'):
            continue
        with open(file_found, 'rb') as docx_file:
            try:
                if not _names_pinger(docx_file):
                    continue
                docx_file.seek(0)
                result = mammoth.convert_to_html(docx_file)
            except (zipfile.BadZipFile, KeyError, ValueError, OSError, RuntimeError,
                    NotImplementedError, ET.ParseError, ExpatError) as error:
                logfunc(f'accPinger: skipped {context.get_relative_path(file_found)}, '
                        f'not readable as a Word document ({type(error).__name__})')
                continue
        documents.append((file_found, result.value))

    if len(documents) > 1:
        data_headers = ('User Data', 'Source File')
        data_list = [(value, context.get_relative_path(path)) for path, value in documents]
    else:
        data_headers = ('User Data',)
        data_list = [(value,) for _, value in documents]
    source_path = '\n'.join(path for path, _ in documents)
    return data_headers, data_list, source_path
