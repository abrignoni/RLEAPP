"""Read the text of a return whose files hold backslash escapes, such as '\\u00e9', beside plain text."""

import codecs
import io
import re

# The escapes Python's unicode_escape codec reads, but for '\N{name}'. One it would refuse, such as the '\U' of
# 'C:\Users', does not match and stays as written.
_ESCAPE = re.compile(r'''(?P<bytes>(?:\\x[0-9a-fA-F]{2})+)|\\(?:u[0-9a-fA-F]{4}|U(?:000[0-9a-fA-F]|0010)[0-9a-fA-F]{4}'''
                     r'''|[0-7]{1,3}|["'\\abfnrtv\n])''')
_PAIR = re.compile('[\ud800-\udbff][\udc00-\udfff]')


def _one_byte_each(exc):
    if not isinstance(exc, UnicodeDecodeError):
        raise exc
    return exc.object[exc.start:exc.end].decode('latin-1'), exc.end


codecs.register_error('return_text.latin1', _one_byte_each)


def _utf8(data):
    """Bytes read as UTF-8; those that are not UTF-8 are taken as one Latin-1 character each."""
    return data.decode('utf-8', 'return_text.latin1')


def unescape(data, byte_escapes=False):
    """The text of the bytes of a file, with its escapes read.

    The bytes are read as UTF-8 before the escapes, so an escape cannot change how a character
    beside it is read, and the text 'Ã©' stays as it is. '\\xNN' is the character with that number.
    With byte_escapes it is one byte, read as UTF-8 or, failing that, as Latin-1. The two UTF-16
    halves of one character are joined. A half on its own is written as '\\ud83d', since neither
    the database nor the reports can hold it.
    """
    def read(match):
        if byte_escapes and match['bytes']:
            return _utf8(bytes.fromhex(match['bytes'].replace('\\x', '')))
        return match.group().encode('ascii').decode('unicode_escape')

    text = _ESCAPE.sub(read, _utf8(data.removeprefix(b'\xef\xbb\xbf')))
    text = _PAIR.sub(lambda pair: pair.group().encode('utf-16-le', 'surrogatepass').decode('utf-16-le'), text)
    return text.encode('utf-8', 'backslashreplace').decode('utf-8')


def open_escaped(path, byte_escapes=False):
    """The file at path as text lines, with its escapes read. See unescape."""
    with open(path, 'rb') as handle:
        return io.StringIO(unescape(handle.read(), byte_escapes), newline=None)
