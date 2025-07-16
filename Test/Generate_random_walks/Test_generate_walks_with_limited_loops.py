import unittest

from Apps.RandomWalksGenerator import generate_pos_walks_with_limited_loops, find_what_input_lead_to_sink_state, \
    generate_neg_walks_with_limited_loops
from Graph import Graph
from State import State
from Transition import Transition


class MyTestCase(unittest.TestCase):
    def setUp(self):
        self.G = Graph()

        self.state0 = State(0, type='accepted')
        self.state1 = State(1, type='accepted')
        self.state2 = State(2, type='rejected')

        self.G.graph = {
            self.state0: {
                self.state0: [Transition(self.state0, self.state0, 'a / 1')],
                self.state1: [Transition(self.state0, self.state1, 'b / 1')],
                self.state2: [Transition(self.state0, self.state2, 'c / 2')]},

            self.state1: {
                self.state0: [Transition(self.state1, self.state0, 'c / 1')],
                self.state2: [Transition(self.state1, self.state2, 'a / 2')],
                self.state1: [Transition(self.state1, self.state1, 'b / 1')]},

            self.state2: {
                self.state2: [
                    Transition(self.state2, self.state2, 'c / 2'),
                    Transition(self.state2, self.state2, 'b / 2'),
                    Transition(self.state2, self.state2, 'a / 2')]
            }
        }
        self.G.set_initial_state(self.state0)
        self.G.set_input_alphabet(['a', 'b', 'c'])
        self.G.set_output_alphabet(['1', '2'])
        self.G.set_alphabet(['a / 1', 'b / 1', 'c / 1'])

    def test_generate_pos_walks_with_limited_loops(self):
        map_to_sink_state = find_what_input_lead_to_sink_state(self.G)
        resulted_pos_walk = generate_pos_walks_with_limited_loops(5, self.G, map_to_sink_state)
        fail = False
        for walk in resulted_pos_walk:
            previous_transition_is_loop = False
            for transition in walk:
                if previous_transition_is_loop:
                    if transition.from_state == transition.to_state:
                        fail = True
                        break
                    else:
                        fail = False
                        previous_transition_is_loop = False
                else:
                    if transition.from_state == transition.to_state:
                        previous_transition_is_loop = True
                    else:
                        previous_transition_is_loop = False
                self.assertEqual(transition.to_state.type, 'accepted', "each state of the walk should be an accepted state.")
            self.assertFalse(fail, "There are loops followed by another loops in the positive walks where they should not be allowed.")

    def test_generate_neg_walks_with_limited_loops(self):
        map_to_sink_state = find_what_input_lead_to_sink_state(self.G)
        resulted_neg_walk = generate_neg_walks_with_limited_loops(5, self.G, map_to_sink_state)
        fail = False
        for walk in resulted_neg_walk:
            print(walk)
            previous_transition_is_loop = False
            for transition in walk:
                if previous_transition_is_loop:
                    if transition.from_state == transition.to_state:
                        fail = True
                        break
                    else:
                        fail = False
                        previous_transition_is_loop = False
                else:
                    if transition.from_state == transition.to_state:
                        previous_transition_is_loop = True
                    else:
                        previous_transition_is_loop = False
                if transition == walk[-1]:
                    if transition.to_state:
                        self.assertEqual(transition.to_state.type, 'rejected', "the last state of the walk should be an rejected state.")
                else:
                    self.assertEqual(transition.to_state.type, 'accepted', "each state of the walk should be an accepted state.")
            self.assertFalse(fail, "There are loops followed by another loops in the positive walks where they should not be allowed.")
if __name__ == '__main__':
    unittest.main()
