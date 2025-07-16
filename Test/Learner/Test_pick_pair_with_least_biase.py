import unittest

from Utilities.APTA import Tree
from Utilities.DISJOINTSETS import DisjointSet
from Utilities.Learner import Learner


class MyTestCase(unittest.TestCase):
    def setUp(self):
        self.list_of_ds = []
        ds1 = DisjointSet()
        ds1.merging_score = 100
        ds1.biased_score = 80
        self.list_of_ds.append(ds1)

        ds2 = DisjointSet()
        ds2.merging_score = 60
        ds2.biased_score = 55
        self.list_of_ds.append(ds2)

    def test_something(self):
        edsm = Learner(Tree)
        # edsm.setup('', 'test_tracker.txt')
        resulted_ds = edsm.pick_pair_with_least_biase(self.list_of_ds)
        expected_ds = self.list_of_ds[1]
        self.assertEqual(resulted_ds, expected_ds)

if __name__ == '__main__':
    unittest.main()
