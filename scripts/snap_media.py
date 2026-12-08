"""Find the media file a Snapchat return record names, within that record's own return.

Media files are named by media id, so two returns in one input can hold files of the
same name, and a lookup across every found file can return the other return's file.
"""
import os
import re

from scripts.record_media import RecordFolders

# The CSV files the Snapchat return artifacts read.
RECORD_FILES = ('conversations.csv', 'ai_conversations.csv', 'memories.csv',
                'reported_conversations.csv', 'story.csv')


class SnapMedia:
    """Media lookup for one artifact run.

    A media file is found by its name, its name without the extension, or the
    "b~<id>" token of a media_v4 name. Each CSV file that one of the Snapchat return
    artifacts reads marks the folder of a return, whichever artifact reads it.
    """

    def __init__(self, files_found):
        files_found = [str(path) for path in files_found]
        self.folders = RecordFolders(
            [path for path in files_found if os.path.basename(path).startswith(RECORD_FILES)])
        self.by_key = {}
        for path in files_found:
            name = os.path.basename(path)
            if name.lower().endswith('.csv'):
                continue
            keys = [name, os.path.splitext(name)[0]]
            token = re.search(r'~(b~[^~]+)~v4', name)
            if token:
                keys.append(token.group(1))
            for key in dict.fromkeys(keys):
                self.by_key.setdefault(key, []).append(path)

    def find(self, token, record_path):
        """The first file named by token that belongs to record_path's return, or None."""
        return self.folders.pick(self.by_key.get(token, []), record_path)
