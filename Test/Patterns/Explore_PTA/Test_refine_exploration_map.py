import unittest

from Graph import Graph
from Patterns.pattern_from_traces.Explore_PTA import explor_whatis_whatisnot_next, refine_exploration_map
from State import State
from Transition import Transition
from Utilities.PTA import PTA


class MyTestCase(unittest.TestCase):
    def setUp(self):
        s0 = State(0, type='accepted')
        s1 = State(1, type='accepted')
        s2 = State(2, type='accepted')
        s3 = State(3, type='rejected')
        t1 = Transition(s0, s0, 'a/1')
        t2 = Transition(s0, s3, 'b/0')
        t3 = Transition(s0, s3, 'c/0')
        # t4 = Transition(s1, s1, 'a/1')
        t5 = Transition(s0, s2, 'b/1')
        # t6 = Transition(s1, s3, 'c/0')
        t7 = Transition(s2, s1, 'a/1')
        t8 = Transition(s2, s2, 'b/1')
        t9 = Transition(s2, s1, 'c/1')
        self.DFA_graph = Graph()
        self.DFA_graph.graph = {s0: {s0: [t1], s3: [t2, t3], s2:[t5]},
                        s1: {},
                        s2: {s1: [t7, t9], s2: [t8]},
                        s3:{}
                        }
        self.DFA_graph.initial_state = s0
        self.DFA_graph.set_alphabet(['a/1', 'b/1', 'b/0', 'c/1', 'c/0'])
        self.DFA_graph.set_input_alphabet(['a', 'b', 'c'])
        self.DFA_graph.set_output_alphabet(['1', '0'])

        self.exploration_map = {
            'a/1': {'followed_by': {},
                    'not_followed_by': ['a/1', 'c/1', 'b/1'],
                    'percentage_of_appearance': 43},
            'c/1': {'followed_by': {},
                    'not_followed_by': ['a/1', 'c/1', 'b/1'],
                    'percentage_of_appearance': 14},
            'b/1': {'followed_by': {},
                    'not_followed_by': ['a/1', 'c/1', 'b/1'],
                    'percentage_of_appearance': 43}
        }

    def test_something(self):
        result_exploration_map = refine_exploration_map(self.DFA_graph, self.exploration_map)
        expected_exploration_map = {
            'a/1': {'followed_by': {},
                    'not_followed_by': ['c/1'],
                    'percentage_of_appearance': 43},
            'c/1': {'followed_by': {},
                    'not_followed_by': ['a/1', 'c/1', 'b/1'],
                    'percentage_of_appearance': 14},
            'b/1': {'followed_by': {},
                    'not_followed_by': [],
                    'percentage_of_appearance': 43}
        }
        for event, data in result_exploration_map.items():
            self.assertIn(event, expected_exploration_map.keys())
            self.assertEqual(data['not_followed_by'], expected_exploration_map[event]['not_followed_by'])


if __name__ == '__main__':
    unittest.main()
