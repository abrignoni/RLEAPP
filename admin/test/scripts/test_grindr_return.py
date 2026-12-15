"""Return Folder labels in grindrReturn.

The conversation key is '<label> #<position>', so two returns that share a label would share
conversation keys and LAVA would merge their threads. These tests drive the module's label
assignment with made-up paths; no return data is involved.
"""
import os
import sys
import types
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import grindrReturn as gr  # noqa: E402  pylint: disable=wrong-import-position


def _context(data_folder, zip_name=None, directory=None):
    seeker = types.SimpleNamespace()
    if zip_name:
        seeker.zip_file = types.SimpleNamespace(filename=zip_name)
    if directory:
        seeker.directory = directory
    return types.SimpleNamespace(get_data_folder=lambda: data_folder, get_seeker=lambda: seeker)


class GrindrLabelTest(unittest.TestCase):

    def labels(self, context, roots):
        gr._set_labels(context, roots)  # pylint: disable=protected-access
        return {root: gr._folder(root) for root in roots}  # pylint: disable=protected-access

    def assertUnique(self, labels):
        self.assertEqual(len(set(labels.values())), len(labels), labels)

    def test_zip_root_and_nested_folder_of_the_zip_name(self):
        data = 'C:/out/data'
        roots = [data, f'{data}/Production']
        labels = self.labels(_context(data, zip_name='C:/in/Production.zip'), roots)
        self.assertEqual(labels[data], 'Production')
        self.assertUnique(labels)

    def test_same_folder_name_under_two_parents(self):
        data = 'C:/out/data'
        roots = [f'{data}/a/100000003', f'{data}/b/100000003', f'{data}/returns/100000001']
        labels = self.labels(_context(data, directory='C:/in/case'), roots)
        self.assertEqual(labels[f'{data}/a/100000003'], 'a/100000003')
        self.assertEqual(labels[f'{data}/b/100000003'], 'b/100000003')
        self.assertEqual(labels[f'{data}/returns/100000001'], '100000001')

    def test_folder_input_is_labelled_by_its_name(self):
        data = 'C:/out/data'
        labels = self.labels(_context(data, directory='C:/in/100000009/'), [data])
        self.assertEqual(labels[data], '100000009')

    def test_extended_length_prefix_on_root(self):
        data = 'C:/out/data'
        labels = self.labels(_context(data, zip_name='C:/in/100000010.zip'), ['//?/C:/out/data'])
        self.assertEqual(labels['//?/C:/out/data'], '100000010')

    def test_labels_cleared_between_runs(self):
        data = 'C:/out/data'
        self.labels(_context(data, zip_name='C:/in/First.zip'), [data])
        labels = self.labels(_context(data, zip_name='C:/in/Second.zip'), [data])
        self.assertEqual(labels[data], 'Second')


if __name__ == '__main__':
    unittest.main()
