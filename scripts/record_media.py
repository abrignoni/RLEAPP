"""Tell which of several same-named files belongs with a record file.

A return or archive names its media by a file name or id. When one input holds two
returns, the same name can be found in both, and taking the first or last match can
give a record the other return's file.

Each found file is given to one record folder: the deepest record folder that holds the
file, or if none holds it, the record folder sharing the most leading folders with it.
A tie between two record folders gives the file to neither. A record takes only the
files given to its own folder, those inside the folder first. A caller whose layout
keeps media inside the record's folder takes only those (held_only).
"""
import posixpath

from scripts.context import Context


def _evidence_path(path):
    """Where the file sits in the evidence, as the seeker recorded it, else path.

    A staged copy's folder can join folders the evidence keeps apart (a name with a
    character the examiner's file system cannot hold is copied under another name), so
    folders are compared by the evidence path.
    """
    try:
        info = Context.get_seeker().file_infos.get(str(path))
    except (AttributeError, ValueError):
        info = None
    return info.source_path if info and info.source_path else str(path)


def _parts(folder):
    return [part for part in folder.split('/') if part]


def _folder(path):
    # normpath folds "." and "x/.." parts, so two spellings of one folder match.
    return posixpath.dirname(posixpath.normpath(_evidence_path(path).replace('\\', '/')))


def _common(parts_a, parts_b):
    depth = 0
    for part_a, part_b in zip(parts_a, parts_b):
        if part_a != part_b:
            break
        depth += 1
    return depth


class RecordFolders:
    """The folders of the record files one artifact reads, and the files each owns."""

    def __init__(self, record_paths):
        self.folders = list(dict.fromkeys(_folder(path) for path in record_paths))
        self._parts = [_parts(folder) for folder in self.folders]
        self._owner = {}

    def owner(self, file_path):
        """The record folder file_path belongs to, or None."""
        file_folder = _folder(file_path)
        if file_folder in self._owner:
            return self._owner[file_folder]
        file_parts = _parts(file_folder)
        holding = [(len(parts), folder) for folder, parts in zip(self.folders, self._parts)
                   if file_parts[:len(parts)] == parts]
        if holding:
            owner = max(holding)[1]
        else:
            scores = sorted(((_common(parts, file_parts), folder)
                             for folder, parts in zip(self.folders, self._parts)),
                            reverse=True)
            owner = None
            if scores and (len(scores) == 1 or scores[0][0] > scores[1][0]):
                owner = scores[0][1]
        self._owner[file_folder] = owner
        return owner

    def files_for(self, candidates, record_path, held_only=False):
        """The candidates that belong to record_path's folder, in their given order.

        Those inside the folder come first. With held_only, a candidate outside the
        folder is never taken.
        """
        folder = _folder(record_path)
        held, near = [], []
        for candidate in candidates:
            if self.owner(candidate) != folder:
                continue
            inside = _parts(_folder(candidate))[:len(_parts(folder))] == _parts(folder)
            (held if inside else near).append(candidate)
        return held if held_only else held + near

    def pick(self, candidates, record_path, held_only=False):
        """The first candidate that belongs to record_path's folder, or None."""
        mine = self.files_for(candidates, record_path, held_only)
        return mine[0] if mine else None
