"""Where a file sits in a Facebook "Download Your Information" export.

The export keeps its content under your_facebook_activity, in the same messages layout an
Instagram export uses, so that folder is what tells the two apart. When the folder input is
your_facebook_activity itself, or a folder inside it, the staged paths no longer carry the name.
It is then taken from the input folder's own path, which the seeker also matches patterns on.
"""
import os

ACTIVITY_FOLDER = 'your_facebook_activity'


def input_prefix(context):
    """The input folder's path from your_facebook_activity down, or '' when it is not in one.

    Only the folder seeker has a directory.
    """
    directory = getattr(context.get_seeker(), 'directory', None)
    if not directory:
        return ''
    parts = os.path.abspath(str(directory)).replace('\\', '/').split('/')
    return '/'.join(parts[parts.index(ACTIVITY_FOLDER):]) if ACTIVITY_FOLDER in parts else ''


def is_facebook(context, path):
    """True when path, a staged file, was under your_facebook_activity."""
    relative = str(context.get_relative_path(str(path))).replace('\\', '/')
    return ACTIVITY_FOLDER in relative.split('/') or bool(input_prefix(context))


def media_path(context, path, uri):
    """Where the file a record in path names by uri is staged. uri starts at the export's root."""
    normalized = str(path).replace('\\', '/')
    relative = str(context.get_relative_path(str(path))).replace('\\', '/')
    prefix = input_prefix(context)
    if ACTIVITY_FOLDER in relative.split('/'):
        start = len(normalized) - len(relative) if normalized.endswith(relative) else 0
        root = str(path)[:normalized.index(f'/{ACTIVITY_FOLDER}/', max(start - 1, 0))]
    elif prefix and normalized.endswith('/' + relative) and uri.startswith(prefix + '/'):
        root = str(path)[:-len(relative) - 1]
        uri = uri[len(prefix) + 1:]
    else:
        return ''
    return os.path.join(root, uri.replace('/', os.sep))
