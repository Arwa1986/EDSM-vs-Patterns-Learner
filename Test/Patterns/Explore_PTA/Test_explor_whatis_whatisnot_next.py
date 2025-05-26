import unittest

from Graph import Graph
from Patterns.pattern_from_traces.Explore_PTA import explor_whatis_whatisnot_next
from State import State
from Transition import Transition
from Utilities.PTA import PTA


class MyTestCase(unittest.TestCase):
    def setUp(self):
        s0 = State(0)
        s1 = State(1)
        s2 = State(2)
        s3 = State(3)
        t1 = Transition(s0, s1, 'a/1')
        t2 = Transition(s0, s3, 'b/0')
        t3 = Transition(s0, s3, 'c/0')
        t4 = Transition(s1, s1, 'a/1')
        t5 = Transition(s1, s2, 'b/1')
        t6 = Transition(s1, s3, 'c/0')
        t7 = Transition(s2, s1, 'a/1')
        t8 = Transition(s2, s2, 'b/1')
        t9 = Transition(s2, s1, 'c/1')
        RefDFA = Graph()
        RefDFA.graph = {s0: {s1: [t1], s3: [t2, t3]},
                        s1: {s1: [t4], s2: [t5], s3: [t6]},
                        s2: {s1: [t7, t9], s2: [t8]}
                        }
        RefDFA.initial_state = s0
        RefDFA.set_alphabet(['a/1', 'b/1', 'b/0', 'c/1', 'c/0'])
        RefDFA.set_input_alphabet(['a', 'b', 'c'])
        RefDFA.set_output_alphabet(['1', '0'])
        traces = [
            ['a/1', 'b/1', 'c/1'],
            ['a/1', 'b/1', 'a/1'],
            ['a/1', 'a/1', 'b/1', 'b/1']
        ]
        self.pta_labeled = PTA()
        self.pta_labeled.build_labeled_pta(RefDFA, traces)

    def test_explor_whatis_whatisnot_next(self):
        alphabet = ['a/1', 'b/1', 'b/0', 'c/1', 'c/0']
        exploration_map = explor_whatis_whatisnot_next(self.pta_labeled, alphabet)
        print(exploration_map)
        self.assertEqual(True, True)  # add assertion here


if __name__ == '__main__':
    unittest.main()
