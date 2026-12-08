"""Find the media file an Instagram record names, within that record's own archive.

A record names its media by a path relative to the archive. Two archives in one input can
hold that same path, so a lookup across every found file can return the other archive's
file.
"""
import posixpath

from scripts.ilapfuncs import logfunc


def _normal(path):
    return str(path).replace('\\', '/')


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

        The file under the nearest folder above record_path wins. Failing that, a file
        elsewhere is used when it is the only one with that path and the folder it sits
        in holds none of the record files.
        """
        named = self.by_name.get(posixpath.basename(uri), {})
        folder = posixpath.dirname(_normal(record_path))
        while folder:
            match = named.get(posixpath.join(folder, uri))
            if match:
                return match
            parent = posixpath.dirname(folder)
            if parent == folder:
                break
            folder = parent

        suffix = '/' + uri
        elsewhere = [
            path for normal, path in named.items()
            if normal.endswith(suffix) and not any(
                record.startswith(normal[:-len(uri)]) for record in self.record_paths)]
        if len(elsewhere) == 1:
            return elsewhere[0]
        logfunc(f'No media file for "{uri}" in the archive of its record')
        return None
