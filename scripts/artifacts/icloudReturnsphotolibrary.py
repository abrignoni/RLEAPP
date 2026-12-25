__artifacts_v2__ = {
    "icloudReturnsphotolibrary": {
        "name": "iCloud Returns - Photo Library",
        "description": "Photo library (Metadata.txt) from an iCloud law enforcement return, with media, and with EXIF and GPS for HEIC files.",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-09-16",
        "last_update_date": "2026-12-24",
        "requirements": "Pillow, heicreader",
        "category": "Apple (iCloud, AirDrop)",
        "notes": "Timestamp is the record's originalCreationDate, read as Unix time and shown in "
                 "UTC. GPS Positioning Error is EXIF GPS tag 31, which Exiv2 describes as the "
                 "horizontal positioning error in meters "
                 "(https://github.com/Exiv2/exiv2/blob/bb47d8c1adac89806402a87312189f1d43243b85/src/tags_int.cpp#L2424-L2426). "
                 "Reading that tag was checked on HEIC photos from iphone11_ios17 (iOS 17.3), "
                 "not on an iCloud return. Latitude, Longitude, GPS Positioning Error and Exif "
                 "are filled only for HEIC files found in the return; blank on other file types "
                 "does not mean the file has none. A record with no fields or no file name, or "
                 "whose file name does not decode as ASCII or ends in txt, is not reported. "
                 "Library Folder is the path, in the input, of the folder that holds the "
                 "cloudphotolibrary folder the record came from. Media, Latitude, Longitude, GPS "
                 "Positioning Error and Exif come from the file with the record's file name "
                 "beside the record's Metadata.txt, or else from the only file of that name "
                 "below the folder that holds that Metadata.txt. When the input holds one "
                 "Metadata.txt, the only file of that name anywhere in the matched files is used "
                 "too. They are blank when no file or several files fit. Two records of one "
                 "library that name the same file show the same media. Exif lists only the tags "
                 "of the image's main Exif directory. Tags in the Exif sub-directory, such as "
                 "the original capture time, are not listed. 34665 and 34853 are pointers to "
                 "sub-directories.",
        "paths": ('*/*/cloudphotolibrary/*',),
        "output_types": ['html', 'tsv', 'timeline', 'lava', 'kml'],
        "multiline_columns": ["Exif"],
        "artifact_icon": "photo",
    }
}

import base64
import json
import math
import os

import heicreader
from PIL import Image

from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc
from scripts.return_media import ReturnMedia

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
    """Return (lat, lon, positioning error, exif text) for an image, or four empty values on failure."""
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
        return '', '', '', ''
    gps_ifd = exif.get_ifd(0x8825)
    lat, lon = _gps_decimal(_geotagging(gps_ifd))
    try:
        error = float(gps_ifd[31])
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        error = ''
    if error != '' and not math.isfinite(error):
        error = ''  # Pillow reads 0/0 as nan
    summary = '\n'.join(f"{_EXIF_TAGS.get(tag, tag)}: {'' if value is None else value}" for tag, value in exif.items())
    return lat, lon, error, summary


def _library_folder(relative_path):
    """The folder above the cloudphotolibrary folder a Metadata.txt sits in."""
    parts = str(relative_path).replace('\\', '/').split('/')[:-1]
    if 'cloudphotolibrary' in parts:
        parts = parts[:len(parts) - 1 - parts[::-1].index('cloudphotolibrary')]
    return '/'.join(parts)


@artifact_processor
def icloudReturnsphotolibrary(context):
    sources = [str(f) for f in context.get_files_found() if os.path.basename(str(f)) == 'Metadata.txt']
    media = ReturnMedia(context, sources)

    data_list = []
    for file_found in sources:
        library = _library_folder(context.get_relative_path(file_found))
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

            latitude = longitude = gps_error = exifdata = ''
            media_path = media.find(filename, file_found)
            # check_in_media attaches a HEIC as a JPEG or PNG copy the report can show, or as
            # itself when it cannot be decoded.
            media_ref = check_in_media(media_path, filename) if media_path else None
            if filename.upper().endswith('HEIC') and media_path:
                latitude, longitude, gps_error, exifdata = _exif_summary(media_path)

            data_list.append((timestamp, media_ref, filename, library, latitude, longitude, gps_error, exifdata,
                              filename_enc, is_deleted, is_expunged))

    data_headers = (('Timestamp', 'datetime'), ('Media', 'media'), 'Filename', 'Library Folder',
                    'Latitude', 'Longitude', ('GPS Positioning Error (m)', 'number'), 'Exif', 'Filename base64', 'Is Deleted', 'Is Expunged')
    return data_headers, data_list, '\n'.join(sources)
