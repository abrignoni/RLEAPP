"""Where a file sits in a Facebook "Download Your Information" export.

The export keeps its threads in your_facebook_activity/messages, laid out like an Instagram
export's messages folder, so that pair of folders is what tells the two apart. It is also what
the Facebook artifact's search pattern needs, so a thread is left out of the Instagram artifacts
only when the Facebook one reads it. When the folder input is inside the export, the staged paths
no longer carry those names. They are then taken from the input folder's own path, which the
folder seeker matches patterns on too.
"""
import os

ACTIVITY_FOLDER = 'your_facebook_activity'


def _parts(path):
    return [part for part in str(path).replace('\\', '/').split('/') if part]


def _input_parts(context):
    """The input folder's path as it was given, which is the form the folder seeker matches
    patterns on. Only that seeker has a directory."""
    return _parts(getattr(context.get_seeker(), 'directory', None) or '')


def _activity_index(parts):
    """The position of the last your_facebook_activity that directly holds messages, or None."""
    found = [index for index, pair in enumerate(zip(parts, parts[1:])) if pair == (ACTIVITY_FOLDER, 'messages')]
    return found[-1] if found else None


def is_facebook(context, path):
    """True when path, a staged file, was in your_facebook_activity/messages."""
    return _activity_index(_input_parts(context) + _parts(context.get_relative_path(str(path)))) is not None


def media_path(context, path, uri):
    """Where the file that a record in path names by uri is staged, or '' when it is outside the
    input. uri starts at the folder that holds your_facebook_activity."""
    path = str(path)
    above, inside = _input_parts(context), _parts(context.get_relative_path(path))
    if _parts(path)[-len(inside):] != inside:
        # Staged under another name than the evidence's: go by the staged path alone.
        above, inside = [], _parts(path)
    index = _activity_index(above + inside)
    wanted = _parts(uri)
    if index is None or '..' in wanted:
        return ''
    outside = above[index:]
    if wanted[:len(outside)] != outside:
        return ''
    # Climbing from path keeps its drive or share, which its parts do not.
    root = path
    for _ in range(len(inside) - max(index - len(above), 0)):
        root = os.path.dirname(root)
    return os.path.join(root, *wanted[len(outside):])
