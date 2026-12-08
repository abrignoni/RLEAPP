__artifacts_v2__ = {
    "icloudReturnsphotolibrary": {
        "name": "iCloud Returns - Photo Library",
        "description": "Photo library (Metadata.txt) from an iCloud law enforcement return, with media, and with EXIF and GPS for HEIC files.",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-09-16",
        "last_update_date": "2026-12-08",
        "requirements": "Pillow, heicreader",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Timestamp is the record's originalCreationDate. Latitude, Longitude and Exif "
                 "are filled only for HEIC files found in the return; blank on other file types "
                 "does not mean the file has none. A record whose file name does not decode as "
                 "ASCII, or ends in txt, is not reported. Media, Latitude, Longitude and Exif "
                 "come from the file of that name in the folder of the record's Metadata.txt. If "
                 "it is not there, files of that name under a cloudphotolibrary folder are "
                 "counted, leaving out any in or under a folder that holds a Metadata.txt. If "
                 "exactly one is left, it is used. Otherwise they are blank.",
        "paths": ('*/*/cloudphotolibrary/*',),
        "output_types": ['html', 'tsv', 'timeline', 'lava', 'kml'],
        "html_columns": ["Exif"],
        "artifact_icon": "photo",
    }
}

import base64
import json
import os

import heicreader
from PIL import Image

from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc, logfunc
from scripts.html_safe import esc

_EXIF_TAGS = {271: 'Manufacturer', 272: 'Model', 305: 'Software', 274: 'Orientation',
              306: 'Creation/Changed', 282: 'Resolution X', 283: 'Resolution Y', 316: 'Host device'}
_GPS_KEYS = ['GPSVersionID', 'GPSLatitudeRef', 'GPSLatitude', 'GPSLongitudeRef', 'GPSLongitude',
             'GPSAltitudeRef', 'GPSAltitude', 'GPSTimeStamp', 'GPSSatellites', 'GPSStatus',
             'GPSMeasureMode', 'GPSDOP', 'GPSSpeedRef', 'GPSSpeed', 'GPSTrackRef', 'GPSTrack',
             'GPSImgDirectionRef', 'GPSImgDirection', 'GPSMapDatum', 'GPSDestLatitudeRef',
             'GPSDestLatitude', 'GPSDestLongitudeRef', 'GPSDestLongitude', 'GPSDestBearingRef',
             'GPSDestBearing', 'GPSDestDistanceRef', 'GPSDestDistance', 'GPSProcessingMethod',
             'GPSAreaInformation', 'GPSDateStamp', 'GPSDifferential']


def _geotagging(gps_ifd):
    info = {}
    for k, v in (gps_ifd or {}).items():
        try:
            info[_GPS_KEYS[k]] = str(v)
        except IndexError:
            pass
    return info


def _gps_decimal(info):
    try:
        def dms(ref_key, val_key):
            ref = info[ref_key]
            parts = info[val_key].replace('(', '').replace(')', '').split(', ')
            dec = float(parts[0]) + float(parts[1]) / 60 + float(parts[2]) / 3600
            return dec * (-1 if ref in ('W', 'S') else 1)
        return dms('GPSLatitudeRef', 'GPSLatitude'), dms('GPSLongitudeRef', 'GPSLongitude')
    except (KeyError, IndexError, ValueError):
        return '', ''


def _exif_summary(image_path):
    """Return (lat, lon, exif_html) for an image, or ('', '', '') on failure."""
    try:
        if str(image_path).upper().endswith(('.HEIC', '.HEIF')):
            # The Exif TIFF block from the file, read with heicreader.
            exif = Image.Exif()
            raw = heicreader.raw_exif(image_path)
            if raw:
                exif.load(raw)
        else:
            exif = Image.open(image_path).getexif()
    except Exception:  # pylint: disable=broad-except
        return '', '', ''
    lat, lon = _gps_decimal(_geotagging(exif.get_ifd(0x8825)))
    summary = ''.join(f'{esc(_EXIF_TAGS.get(tag, tag))}: {esc(value)}<br>' for tag, value in exif.items())
    return lat, lon, summary


def _normal(path):
    return str(path).replace('\\', '/')


def _media_path(by_name, record_folders, filename, metadata_file):
    """The found file named filename for this Metadata.txt, or None.

    Two returns in one input can hold the same file name. The file beside the
    Metadata.txt wins. Failing that, a file elsewhere is used only when it is the one
    file of that name not in or under a folder that holds a Metadata.txt, since such a
    folder belongs to another photo library.
    """
    named = by_name.get(filename, {})
    beside = named.get(os.path.dirname(_normal(metadata_file)) + '/' + filename)
    if beside:
        return beside
    elsewhere = [path for normal, path in named.items()
                 if not any(normal.startswith(folder + '/') for folder in record_folders)]
    if len(elsewhere) == 1:
        return elsewhere[0]
    if named:
        logfunc(f'No media taken for "{filename}": it is not beside the Metadata.txt, '
                f'and {len(elsewhere)} files of that name sit outside photo library folders')
    return None


@artifact_processor
def icloudReturnsphotolibrary(context):
    files_found = [str(path) for path in context.get_files_found()]
    by_name = {}
    for path in files_found:
        by_name.setdefault(os.path.basename(_normal(path)), {})[_normal(path)] = path
    record_folders = {os.path.dirname(normal) for normal in by_name.get('Metadata.txt', {})}

    data_list = []
    source_path = ''
    for file_found in files_found:
        if os.path.basename(file_found) != 'Metadata.txt':
            continue
        source_path = file_found
        with open(file_found, 'rb') as fp:
            data = json.load(fp)

        for record in data:
            fields = record.get('fields')
            if not fields:
                continue
            filename_enc = fields.get('filenameEnc')
            if isinstance(filename_enc, dict):
                filename_enc = filename_enc.get('value')
            if not filename_enc:
                continue
            try:
                filename = base64.b64decode(filename_enc).decode('ascii')
            except (ValueError, UnicodeDecodeError):
                continue
            if filename.endswith('txt'):
                continue

            creation = fields.get('originalCreationDate')
            if isinstance(creation, dict):
                creation = creation.get('value')
            timestamp = convert_unix_ts_to_utc(creation) if creation else ''
            is_deleted = fields.get('isDeleted')
            is_expunged = fields.get('isExpunged')

            latitude = longitude = exifdata = ''
            media_path = _media_path(by_name, record_folders, filename, file_found)
            # check_in_media attaches a HEIC as a JPEG or PNG copy the report can show, or as
            # itself when it cannot be decoded.
            media_ref = check_in_media(media_path, filename) if media_path else None
            if filename.upper().endswith('HEIC') and media_path:
                latitude, longitude, exifdata = _exif_summary(media_path)

            data_list.append((timestamp, media_ref, filename, latitude, longitude, exifdata,
                              filename_enc, is_deleted, is_expunged))

    data_headers = (('Timestamp', 'datetime'), ('Media', 'media'), 'Filename', 'Latitude',
                    'Longitude', 'Exif', 'Filename base64', 'Is Deleted', 'Is Expunged')
    return data_headers, data_list, context.get_relative_path(source_path)
