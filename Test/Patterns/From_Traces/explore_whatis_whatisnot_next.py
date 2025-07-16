import unittest
from Patterns.pattern_from_traces.Explore_PTA import explor_whatis_whatisnot_next, print_Exploration_map
from Utilities.APTA import Tree


class TestExplorWhatisWhatisnotNext(unittest.TestCase):
    def setUp(self):
        self.apta = Tree()
        pos_traces = [['a/1', 'a/1', 'b/1'],
                      ['a/1', 'a/1', 'a/1', 'a/1', 'a/1'],
                      ['a/1', 'b/1']]
        neg_traces = [['b/1', 'b/2'],
                      ['a/1', 'a/2'],
                      ['b/2']]
        self.apta.build_tree(pos_traces, neg_traces)


    def test_explor_whatis_whatisnot_next(self):
        result = explor_whatis_whatisnot_next(self.apta, [])
        print_Exploration_map(result)
        # Check the structure of the result
        for a in self.apta.G.get_alphabet():
            self.assertIn(a, result)

        # Check followed_by and not_followed_by keys
        for a in self.apta.G.get_alphabet():
            self.assertIn('followed_by', result[a])
            self.assertIn('not_followed_by', result[a])
            self.assertIn('percentage_of_appearance', result[a])

        # Check specific values
        for a in self.apta.G.get_alphabet():
            self.assertIn(a, result['a/2']['not_followed_by'])
            self.assertIn(a, result['b/2']['not_followed_by'])
            self.assertIn(a, result['b/1']['not_followed_by'])
        self.assertEqual(result['a/1']['followed_by'].get('a/1'), 80)
        self.assertEqual(result['a/1']['followed_by'].get('b/1'), 40)
        self.assertIn('a/2', result['a/1']['not_followed_by'])
        self.assertIn('b/2', result['a/1']['not_followed_by'])
        self.assertEqual(result['a/1']['percentage_of_appearance'], 45)
        self.assertEqual(result['b/1']['percentage_of_appearance'], 27)
        self.assertEqual(result['a/2']['percentage_of_appearance'], 9)
        self.assertEqual(result['b/2']['percentage_of_appearance'], 18)

if __name__ == '__main__':
    unittest.main()