import unittest
from DFASAT4.formula_builder4 import different_colors_for_red_states, no_changes_to_transitions_between_red_states, \
    rejected_are_sink_states, b_should_not_follow_a
from DFASAT4.variables_definer4 import set_variables
from Graph import Graph
from State import State
from Transition import Transition


class MyTestCase(unittest.TestCase):
    def setUp(self):
        # Example usage
        self.graph = Graph()
        s0 = State('s0', 'accepted', True)
        s0.color = 'red'
        s10 = State('s10', 'accepted')
        s10.color = 'red'
        s7 = State('s7', 'accepted')
        s7.color = 'red'
        s11 = State('s11', 'rejected')
        s11.color = 'red'
        s12 = State('s12', 'rejected')
        s13 = State('s13', 'accepted')
        s14 = State('s14', 'accepted')
        s15 = State('s15', 'rejected')
        s16 = State('s16', 'accepted')

        t3 = Transition(s0, s7, 'a/1')
        t1 = Transition(s0, s0, 'b/1')
        t2 = Transition(s0, s10, 'c/1')

        t6 = Transition(s10, s0, 'a/1')
        t5 = Transition(s10, s11, 'b/0')
        t4 = Transition(s10, s7, 'c/1')

        t7 = Transition(s7, s12, 'a/0')
        t9 = Transition(s7, s10, 'b/1')
        t8 = Transition(s7, s13, 'c/1')

        t10 = Transition(s13, s14, 'a/1')
        t11 = Transition(s13, s15, 'b/0')
        t12 = Transition(s13, s16, 'c/1')

        self.graph.graph = {
            s0: {s0: [t1], s10: [t2], s7: [t3]},
            s10: {s0: [t6], s11: [t5], s7: [t4]},
            s7: {s12: [t7], s10: [t9], s13: [t8]},
            s11: {},
            s12: {},
            s13: {s14: [t10], s15: [t11], s16: [t12]},
            s14: {},
            s15: {},
            s16: {}
        }
        self.graph.set_alphabet(['a/1', 'a/0', 'b/1', 'b/0', 'c/1'])
        self.graph.set_input_alphabet(['a', 'b', 'c'])
        self.graph.set_output_alphabet(['1', '0'])
        self.graph.set_initial_state(s0)
        exploration_map = {
            'a/1': {'followed_by': {'c/1': 20, 'b/1': 40}, 'not_followed_by': ['c/0', 'b/0', 'a/0'],
                    'percentage_of_appearance': 33},
            'a/0': {'followed_by': {}, 'not_followed_by': ['a/1', 'b/1', 'b/0', 'c/1', 'a/0'],
                    'percentage_of_appearance': 10},
            'b/1': {'followed_by': {'b/1': 30, 'a/1': 10, 'c/1': 50}, 'not_followed_by': ['b/0', 'a/0'],
                    'percentage_of_appearance': 40},
            'b/0': {'followed_by': {}, 'not_followed_by': ['a/1', 'b/1', 'b/0', 'c/1', 'a/0'],
                    'percentage_of_appearance': 10},
            'c/1': {'followed_by': {'c/1': 60, 'a/1': 10, 'b/1': 10}, 'not_followed_by': ['b/0', 'a/0'],
                    'percentage_of_appearance': 10}
        }
        self.num_of_colors = 4
        self. variables_map = set_variables(self.num_of_colors, self.graph)

    def test_different_colors_for_red_states(self):
        stateLabel_colorID_map, clauses_list = different_colors_for_red_states(self.graph, self.variables_map)
        # Check if the stateLabel_colorID_map contains the correct color IDs for red states
        for state in self.graph.get_red_states():
            self.assertIn(state.label, stateLabel_colorID_map)
            color_id = stateLabel_colorID_map[state.label]
            self.assertIn(color_id, range(self.num_of_colors))
        # Ensure all red state have different color IDs
        red_state_colors = [stateLabel_colorID_map[state.label] for state in self.graph.get_red_states()]
        self.assertEqual(len(red_state_colors), len(set(red_state_colors)))

        expected_clauses = ['1 ', '6 ', '11 ', '16 ']
        for item in expected_clauses:
            self.assertIn(item, clauses_list)

    def test_no_changes_to_transitions_between_red_states(self):
        stateLabel_colorID_map = {
            's0': 0,
            's10': 1,
            's7': 2,
            's11': 3,
        }
        clauses_list = no_changes_to_transitions_between_red_states(self.graph, stateLabel_colorID_map, self.variables_map)
        expected_clauses = ['57 ', '97 ', '74 ', '105 ', '43 ', '89 ', '45 ', '91 ', '64 ', '100 ', '79 ', '107 ', '66 ', '101 ']
        for item in expected_clauses:
            self.assertIn(item, clauses_list)

    def test_rejected_are_sink_states(self):
        clauses_list = rejected_are_sink_states(self.num_of_colors, self.graph, self.variables_map)
        expected_clauses = ['37 41 ',
                            '37 57 ',
                            '37 73 ',
                            '38 46 ',
                            '38 62 ',
                            '38 78 ',
                            '39 51 ',
                            '39 67 ',
                            '39 83 ',
                            '40 56 ',
                            '40 72 ',
                            '40 88 ']
        for item in expected_clauses:
            self.assertIn(item, clauses_list)
    def test_b_should_not_follow_a(self):
        clauses_list = b_should_not_follow_a(self.num_of_colors, self.variables_map, a='a/1', b='c/0')
        expected_clauses = [
                '-41 -89 -74 -106 -37 -38 ',
                '-41 -89 -75 -106 -37 -39 ',
                '-41 -89 -76 -106 -37 -40 ',
                '-42 -89 -77 -108 -38 -37 ',
                '-42 -89 -78 -108 -38 -38 ',
                '-42 -89 -79 -108 -38 -39 ',
                '-42 -89 -80 -108 -38 -40 ',
                '-43 -89 -81 -110 -39 -37 ',
                '-43 -89 -82 -110 -39 -38 ',
                '-43 -89 -83 -110 -39 -39 ',
                '-43 -89 -84 -110 -39 -40 ',
                '-44 -89 -85 -112 -40 -37 ',
                '-44 -89 -86 -112 -40 -38 ',
                '-44 -89 -87 -112 -40 -39 ',
                '-44 -89 -88 -112 -40 -40 ',
                '-45 -91 -73 -106 -37 -37 ',
                '-45 -91 -74 -106 -37 -38 ',
                '-45 -91 -75 -106 -37 -39 ',
                '-45 -91 -76 -106 -37 -40 ',
                '-46 -91 -77 -108 -38 -37 ',
                '-46 -91 -79 -108 -38 -39 ',
                '-46 -91 -80 -108 -38 -40 ',
                '-47 -91 -81 -110 -39 -37 ',
                '-47 -91 -82 -110 -39 -38 ',
                '-47 -91 -83 -110 -39 -39 ',
                '-47 -91 -84 -110 -39 -40 ',
                '-48 -91 -85 -112 -40 -37 ',
                '-48 -91 -86 -112 -40 -38 ',
                '-48 -91 -87 -112 -40 -39 ',
                '-48 -91 -88 -112 -40 -40 ',
                '-49 -93 -73 -106 -37 -37 ',
                '-49 -93 -74 -106 -37 -38 ',
                '-49 -93 -75 -106 -37 -39 ',
                '-49 -93 -76 -106 -37 -40 ',
                '-50 -93 -77 -108 -38 -37 ',
                '-50 -93 -78 -108 -38 -38 ',
                '-50 -93 -79 -108 -38 -39 ',
                '-50 -93 -80 -108 -38 -40 ',
                '-51 -93 -81 -110 -39 -37 ',
                '-51 -93 -82 -110 -39 -38 ',
                '-51 -93 -84 -110 -39 -40 ',
                '-52 -93 -85 -112 -40 -37 ',
                '-52 -93 -86 -112 -40 -38 ',
                '-52 -93 -87 -112 -40 -39 ',
                '-52 -93 -88 -112 -40 -40 ',
                '-53 -95 -73 -106 -37 -37 ',
                '-53 -95 -74 -106 -37 -38 ',
                '-53 -95 -75 -106 -37 -39 ',
                '-53 -95 -76 -106 -37 -40 ',
                '-54 -95 -77 -108 -38 -37 ',
                '-54 -95 -78 -108 -38 -38 ',
                '-54 -95 -79 -108 -38 -39 ',
                '-54 -95 -80 -108 -38 -40 ',
                '-55 -95 -81 -110 -39 -37 ',
                '-55 -95 -82 -110 -39 -38 ',
                '-55 -95 -83 -110 -39 -39 ',
                '-55 -95 -84 -110 -39 -40 ',
                '-56 -95 -85 -112 -40 -37 ',
                '-56 -95 -86 -112 -40 -38 ',
                '-56 -95 -87 -112 -40 -39 '
                ]

        for item in expected_clauses:
            self.assertIn(item, clauses_list)
if __name__ == '__main__':
    unittest.main()
