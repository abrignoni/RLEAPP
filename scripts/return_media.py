"""Find the media file a return's record names, within the return that holds the record.

A record names its media by file name alone. Two returns, chats or libraries in one input
can hold different files under one name, so a lookup by name over every found file can
attach another return's file to the record.
"""
import posixpath

from scripts.ilapfuncs import logfunc


def _normal(path):
    return str(path).replace('\\', '/')


class ReturnMedia:
    """Media lookup for one artifact run.

    Folders and names are compared as the evidence holds them, because a staged copy's
    name can differ from it. record_paths are all the files the artifact reads records from.
    """

    def __init__(self, context, record_paths):
        self.infos = getattr(context.get_seeker(), 'file_infos', None) or {}
        self.record_count = len(record_paths)
        self.by_name = {}
        self.by_stem = {}
        for found in context.get_files_found():
            path = self._evidence_path(found)
            name = posixpath.basename(path)
            self.by_name.setdefault(name, {})[path] = str(found)
            self.by_stem.setdefault(posixpath.splitext(name)[0], {})[path] = str(found)

    def _evidence_path(self, found):
        return _normal(getattr(self.infos.get(str(found)), 'source_path', None) or found)

    def find(self, name, record_path, levels_up=0, any_extension=False):
        """Return the found file a record in record_path names, or None.

        The return's folder is the one that holds record_path, or the one levels_up above
        it. The file beside record_path wins, then the only file of that name in the
        return's folder. With any_extension, a recorded name that has no extension
        also takes a file that has that name before its extension, when no file there has
        the recorded name itself. When record_path is the only file
        of records, a file outside the return's folder can fit too. When several files fit,
        none is taken.
        """
        if not name:
            return None
        beside = folder = posixpath.dirname(self._evidence_path(record_path))
        for _ in range(levels_up):
            folder = posixpath.dirname(folder)
        prefix = f'{folder}/' if folder else ''
        named = [self.by_name.get(name, {})]
        if any_extension and not posixpath.splitext(name)[1]:
            named.append(self.by_stem.get(name, {}))
        # Both kinds of name are tried in the return before looking outside it.
        tries = [{path: found for path, found in files.items() if path.startswith(prefix)}
                 for files in named]
        if self.record_count == 1:
            tries += named
        for files in tries:
            near = [found for path, found in files.items() if posixpath.dirname(path) == beside]
            fits = near or list(files.values())
            if len(fits) == 1:
                return fits[0]
            if fits:
                logfunc(f'{len(fits)} files fit the media name "{name}"; none was taken')
                return None
        logfunc(f'No media file found for "{name}" in its own return')
        return None
