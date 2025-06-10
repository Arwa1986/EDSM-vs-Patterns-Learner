import unittest

from DFASAT2.variables_definer import set_variables
from DFASAT2.DFASAT_Variables2 import X, Z, Y, W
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

        t7 = Transition(s7, s12, 'c/0')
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
            'a/1': {'followed_by': {'c/1': 20, 'b/1': 40}, 'not_followed_by': ['c/0', 'b/0'],
                    'percentage_of_appearance': 33},
            'a/0': {'followed_by': {}, 'not_followed_by': ['a/1', 'b/1', 'b/0', 'c/1', 'c/0'],
                    'percentage_of_appearance': 10},
            'b/1': {'followed_by': {'b/1': 30, 'a/1': 10, 'c/1': 50}, 'not_followed_by': ['b/0', 'c/0'],
                    'percentage_of_appearance': 40},
            'b/0': {'followed_by': {}, 'not_followed_by': ['a/1', 'b/1', 'b/0', 'c/1', 'c/0'],
                    'percentage_of_appearance': 10},
            'c/1': {'followed_by': {'c/1': 60, 'a/1': 10, 'b/1': 10}, 'not_followed_by': ['b/0', 'c/0'],
                    'percentage_of_appearance': 10}
        }
        self.num_of_colors = 4
        self.variables_map = set_variables(self.num_of_colors, self.graph)


    def test_X_variables(self):
        # check if each state has a variable assigned for each color
        states_labels = ['s0', 's10', 's7', 's11', 's12', 's13', 's14', 's15', 's16']
        for state in states_labels:
            for color_id in range(self.num_of_colors):
                X_variable = X(state, color_id)
                self.assertIn(X_variable, self.variables_map.values())
    def test_Z_variables(self):
        # check if each color has a variable assigned
        for color_id in range(self.num_of_colors):
            Z_variable = Z(color_id)
            self.assertIn(Z_variable, self.variables_map.values())
    def test_Y_variables(self):
        # check if each input has a variable assigned for each parent color and child color
        inputs = ['a', 'b', 'c']
        for input in inputs:
            for parent_color_id in range(self.num_of_colors):
                for child_color_id in range(self.num_of_colors):
                    Y_variable = Y(input, parent_color_id, child_color_id)
                    self.assertIn(Y_variable, self.variables_map.values())
    def test_W_variables(self):
        # check if each input has a variable assigned for each parent color and output
        inputs = ['a', 'b', 'c']
        for input in inputs:
            for parent_color_id in range(self.num_of_colors):
                for output in ['1', '0']:
                    W_variable = W(input, parent_color_id, output)
                    self.assertIn(W_variable, self.variables_map.values())
if __name__ == '__main__':
    unittest.main()