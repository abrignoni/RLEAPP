"""Find the media file a Snapchat return record names, within that record's own return.

Media files are named by media id, so two returns in one input can hold files of the
same name, and a lookup across every found file can return the other return's file.
"""
import os
import posixpath
import re


def _normal(path):
    return str(path).replace('\\', '/')


def _common_depth(path_a, path_b):
    depth = 0
    for part_a, part_b in zip(posixpath.dirname(path_a).split('/'),
                              posixpath.dirname(path_b).split('/')):
        if part_a != part_b:
            break
        depth += 1
    return depth


class SnapMedia:
    """Media lookup for one artifact run.

    A media file is found by its name, its name without the extension, or the
    "b~<id>" token of a media_v4 name. record_paths are the CSV files the artifact reads.
    """

    def __init__(self, files_found, record_paths):
        self.records = [_normal(path) for path in record_paths]
        self.by_key = {}
        for path in files_found:
            path = str(path)
            name = os.path.basename(path)
            if name.lower().endswith('.csv'):
                continue
            keys = [name, os.path.splitext(name)[0]]
            token = re.search(r'~(b~[^~]+)~v4', name)
            if token:
                keys.append(token.group(1))
            for key in dict.fromkeys(keys):
                self.by_key.setdefault(key, []).append((_normal(path), path))

    def find(self, token, record_path):
        """Return the found file for token as named in record_path, or None.

        The first file in the record's folder or below it wins. Failing that, a file
        is used when record_path is the one record closest to it (sharing the most
        leading folders), the closest such file first.
        """
        candidates = self.by_key.get(token, [])
        record = _normal(record_path)
        folder = posixpath.dirname(record) + '/'
        for normal, path in candidates:
            if normal.startswith(folder):
                return path

        best_depth, best_path = -1, None
        for normal, path in candidates:
            depth = _common_depth(record, normal)
            if any(_common_depth(other, normal) >= depth
                   for other in self.records if other != record):
                continue
            if depth > best_depth:
                best_depth, best_path = depth, path
        return best_path
