"""The EXIF reader returns the GPS positioning error beside the position. All values are made up."""
import pathlib
import sys
import tempfile
import unittest

from PIL import Image
from PIL.TiffImagePlugin import IFDRational

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import icloudReturnsphotolibrary as photos  # noqa: E402  pylint: disable=wrong-import-position


class GpsError(unittest.TestCase):
    def read(self, **tags):
        exif = Image.Exif()
        exif[305] = 'made up'
        exif.get_ifd(0x8825).update({1: 'N', 2: (10.0, 30.0, 0.0), 3: 'W', 4: (20.0, 0.0, 0.0),
                                     **{int(key[1:]): value for key, value in tags.items()}})
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'a.jpg'
            Image.new('RGB', (8, 8)).save(path, exif=exif)
            return photos._exif_summary(str(path))[:3]  # pylint: disable=protected-access

    def test_present_and_absent(self):
        self.assertEqual(self.read(t31=IFDRational(65, 10)), (10.5, -20.0, 6.5))
        self.assertEqual(self.read(), (10.5, -20.0, ''))
        self.assertEqual(self.read(t31=IFDRational(0, 0)), (10.5, -20.0, ''))


if __name__ == '__main__':
    unittest.main()
