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


def _slashed(path):
    return str(path).replace('\\', '/')


def _input_folder(context):
    """The input folder as it was given, or ''. Only the folder seeker has a directory."""
    return str(getattr(context.get_seeker(), 'directory', None) or '')


def is_facebook(context, path):
    """True when path, a staged file, was in your_facebook_activity/messages.

    This is the text the Facebook artifact's pattern looks for, in the path the seeker matches it
    on: the input folder exactly as it was given, joined with the path inside it.
    """
    matched = _slashed(os.path.join(_input_folder(context), str(context.get_relative_path(str(path)))))
    return f'/{ACTIVITY_FOLDER}/messages/' in f'/{matched}'


def media_path(context, path, uri):
    """Where the file that a record in path names by uri is staged, or '' when it is outside the
    input. uri starts at the folder that holds your_facebook_activity."""
    given = _input_folder(context)
    above = [part for part in _slashed(os.path.abspath(given)).split('/') if part] if given else []
    inside = [part for part in _slashed(context.get_relative_path(str(path))).split('/') if part]
    parts = above + inside
    found = [index for index, pair in enumerate(zip(parts, parts[1:])) if pair == (ACTIVITY_FOLDER, 'messages')]
    wanted = [part for part in uri.split('/') if part]
    if not found or '..' in wanted:
        return ''
    outside = above[found[-1]:]
    if wanted[:len(outside)] != outside:
        return ''
    # Climbing from the staged file keeps its drive or share, and the name its folder was staged
    # under when that differs from the evidence's.
    root = str(path)
    for _ in range(len(inside) - max(found[-1] - len(above), 0)):
        root = os.path.dirname(root)
    return os.path.join(root, *wanted[len(outside):])
