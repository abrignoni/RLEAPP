"""Find the media file an Instagram record names, within that record's own archive.

A record names its media by a path relative to the archive. Two archives in one input can
hold that same path, so a lookup across every found file can return the other archive's
file.
"""
import posixpath

from scripts.ilapfuncs import logfunc


def _normal(path):
    return str(path).replace('\\', '/')


def _archive_folder(record_path):
    """The folder of the archive a record file belongs to.

    It is the folder above the one the record file sits in (content, or a personal
    information folder), or above messages for a thread file. A your_..._activity or
    outer personal_information folder around that is part of the same archive.
    """
    parts = _normal(record_path).split('/')[:-1]
    top = len(parts) - 1
    if posixpath.basename(_normal(record_path)).startswith('message_') and 'messages' in parts:
        top = len(parts) - 1 - parts[::-1].index('messages')
    while top > 0 and (parts[top - 1] == 'personal_information'
                       or (parts[top - 1].startswith('your_')
                           and parts[top - 1].endswith('_activity'))):
        top -= 1
    return '/'.join(parts[:top])


class ArchiveMedia:
    """Media lookup for one artifact run.

    record_paths are all the JSON files the artifact reads records from.
    """

    def __init__(self, files_found, record_paths):
        self.record_paths = [_normal(path) for path in record_paths]
        self.by_name = {}
        for path in files_found:
            normal = _normal(path)
            self.by_name.setdefault(posixpath.basename(normal), {})[normal] = str(path)

    def find(self, uri, record_path):
        """Return the found file for uri as recorded in record_path, or None.

        The file under the nearest folder above record_path, up to the record's archive
        folder, wins. Failing that, a file
        elsewhere is used when it is the only one found with that path and the folder
        the path starts from holds none of the record files.
        """
        named = self.by_name.get(posixpath.basename(uri), {})
        folder = posixpath.dirname(_normal(record_path))
        top = _archive_folder(record_path)
        while folder:
            match = named.get(posixpath.join(folder, uri))
            if match:
                return match
            parent = posixpath.dirname(folder)
            if folder == top or parent == folder:
                break
            folder = parent

        suffix = '/' + uri
        elsewhere = [normal for normal in named if normal.endswith(suffix)]
        if len(elsewhere) == 1:
            start = elsewhere[0][:-len(uri)]
            if not any(record.startswith(start) for record in self.record_paths):
                return named[elsewhere[0]]
        logfunc(f'No media file taken for "{uri}"')
        return None
