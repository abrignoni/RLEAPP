"""accPinger reads a .docx only when the document's own text names Pinger."""
import pathlib
import sys
import tempfile
import unittest
import zipfile
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import accPinger  # pylint: disable=wrong-import-position

_CONTENT_TYPES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '</Types>')
_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/></Relationships>')


_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def _paragraphs(texts):
    return ''.join(f'<w:p><w:r><w:t>{text}</w:t></w:r></w:p>' for text in texts)


def _write_docx(path, paragraphs, side_parts=None):
    """A minimal .docx; side_parts maps a part name such as word/header1.xml to its texts."""
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document {_W}><w:body>{_paragraphs(paragraphs)}</w:body></w:document>')
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('[Content_Types].xml', _CONTENT_TYPES)
        archive.writestr('_rels/.rels', _RELS)
        archive.writestr('word/document.xml', document)
        for name, texts in (side_parts or {}).items():
            tag = 'footnotes' if 'footnote' in name else 'hdr'
            archive.writestr(name, f'<w:{tag} {_W}>{_paragraphs(texts)}</w:{tag}>')


def _run(paths, root):
    context = SimpleNamespace(
        get_files_found=lambda: [str(p) for p in paths],
        get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
    return accPinger.accPinger.__wrapped__(context)


class AccPingerDocumentGateTest(unittest.TestCase):
    def test_an_unrelated_document_gives_no_row(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            agenda = root / 'club' / 'agenda.docx'
            _write_docx(agenda, ['Made up meeting agenda', 'Item one'])
            headers, rows, source = _run([agenda], root)
        self.assertEqual(headers, ('User Data',))
        self.assertEqual(rows, [])
        self.assertEqual(source, '')

    def test_a_document_naming_pinger_gives_one_row(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            account = root / 'return' / 'account.docx'
            agenda = root / 'return' / 'agenda.docx'
            _write_docx(account, ['PINGER, INC.', 'Made up account field'])
            _write_docx(agenda, ['Made up meeting agenda'])
            headers, rows, source = _run([agenda, account], root)
        self.assertEqual(headers, ('User Data',))
        self.assertEqual(len(rows), 1)
        self.assertIn('Made up account field', rows[0][0])
        self.assertEqual(source, str(account))

    def test_each_row_names_its_own_document(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            first = root / 'a' / 'one.docx'
            second = root / 'b' / 'two.docx'
            _write_docx(first, ['Pinger first'])
            _write_docx(second, ['pinger second'])
            headers, rows, source = _run([second, first], root)
        self.assertEqual(headers, ('User Data', 'Source File'))
        self.assertEqual([row[1] for row in rows], ['a/one.docx', 'b/two.docx'])
        self.assertIn('first', rows[0][0])
        self.assertIn('second', rows[1][0])
        self.assertEqual(source.split('\n'), [str(first), str(second)])

    def test_a_name_only_in_a_header_or_footnote_gives_a_row(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            header = root / 'h' / 'letter.docx'
            footnote = root / 'f' / 'note.docx'
            _write_docx(header, ['Made up body'], {'word/header1.xml': ['Pinger letterhead']})
            _write_docx(footnote, ['Made up body two'], {'word/footnotes.xml': ['PINGER note']})
            _, rows, _ = _run([header, footnote], root)
        self.assertEqual([row[1] for row in rows], ['f/note.docx', 'h/letter.docx'])

    def test_a_header_word_split_across_runs_gives_a_row(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            letter = root / 'letter.docx'
            _write_docx(letter, ['Made up body'])
            with zipfile.ZipFile(letter, 'a') as archive:
                archive.writestr('word/header1.xml', f'<w:hdr {_W}><w:p><w:r><w:t>Pin</w:t></w:r>'
                                 '<w:r><w:t>ger made up</w:t></w:r></w:p></w:hdr>')
            _, rows, _ = _run([letter], root)
        self.assertEqual(len(rows), 1)

    def test_each_unreadable_shape_is_skipped_and_named(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            no_body = root / 'a_no_body.docx'
            with zipfile.ZipFile(no_body, 'w') as archive:
                archive.writestr('[Content_Types].xml', _CONTENT_TYPES)
            bad_body = root / 'b_bad_body.docx'
            with zipfile.ZipFile(bad_body, 'w') as archive:
                archive.writestr('[Content_Types].xml', _CONTENT_TYPES)
                archive.writestr('_rels/.rels', _RELS)
                archive.writestr('word/document.xml', '<w:document')
            good = root / 'c_account.docx'
            _write_docx(good, ['Pinger made up'])
            with patch.object(accPinger, 'logfunc') as log:
                _, rows, source = _run([no_body, bad_body, good], root)
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, str(good))
        logged = ' '.join(call[0][0] for call in log.call_args_list)
        self.assertIn('a_no_body.docx', logged)
        self.assertIn('b_bad_body.docx', logged)

    def test_an_encrypted_member_is_skipped_and_later_documents_are_read(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            locked = root / 'a_locked.docx'
            _write_docx(locked, ['Made up body'], {'word/header1.xml': ['Made up header']})
            data = bytearray(locked.read_bytes())
            local = data.find(b'PK\x03\x04', data.find(b'word/header1.xml') - 40)
            data[local + 6] |= 1  # general purpose flag bit 0: member is encrypted
            central = data.rfind(b'word/header1.xml') - 46
            data[central + 8] |= 1
            locked.write_bytes(bytes(data))
            good = root / 'b_account.docx'
            _write_docx(good, ['Pinger made up'])
            with patch.object(accPinger, 'logfunc') as log:
                _, rows, source = _run([locked, good], root)
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, str(good))
        self.assertIn('a_locked.docx', log.call_args[0][0])
        self.assertIn('RuntimeError', log.call_args[0][0])

    def test_an_unreadable_docx_is_skipped_and_the_rest_are_read(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            broken = root / 'a' / 'broken.docx'
            broken.parent.mkdir(parents=True)
            broken.write_bytes(b'not a zip')
            good = root / 'b' / 'account.docx'
            _write_docx(good, ['Pinger made up'])
            with patch.object(accPinger, 'logfunc') as log:
                headers, rows, source = _run([broken, good], root)
        self.assertEqual(headers, ('User Data',))
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, str(good))
        self.assertIn('a/broken.docx', log.call_args[0][0])


if __name__ == '__main__':
    unittest.main()
