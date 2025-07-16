import unittest

from Graph import Graph
from State import State
from Transition import Transition
from Utilities.Learner import Learner
from Utilities.PTA import PTA


class MyTestCase(unittest.TestCase):
    def setUp(self):
        G = Graph()

        self.state0 = State(0, type='accepted', isInitial=True)
        G.set_initial_state(self.state0)
        self.state1 = State(1, type='accepted')
        self.state2 = State(2, type='accepted')
        self.state3 = State(3, type='accepted')
        self.state4 = State(4, type='accepted')
        self.state5 = State(5, type='accepted')
        self.state6 = State(6, type='accepted')
        self.state7 = State(7, type='rejected')

        self.state4.color = 'red'
        self.state0.color = 'red'
        self.state1.color = 'red'
        transition0= Transition(self.state0, self.state1, 'a/1')
        transition00 = Transition(self.state0, self.state6, 'b/1')
        transition1 = Transition(self.state1, self.state2, 'a/2')
        transition11 = Transition(self.state1, self.state1, 'b/1')
        transition2 = Transition(self.state2, self.state3, 'b/2')
        transition22 = Transition(self.state2, self.state5, 'a/1')
        transition3 = Transition(self.state3, self.state4, 'b/1')
        transition4 = Transition(self.state4, self.state7, 'b/2')
        transition5 = Transition(self.state5, self.state6, 'b/1')
        G.graph = {
            self.state0: {
                        self.state1: [transition0],
                        self.state6: [transition00]},
            self.state1: {
                        self.state1: [transition11],
                        self.state2: [transition1]},
            self.state2: {self.state3: [transition2],
                          self.state5: [transition22]},
            self.state3: {self.state4: [transition3]},
            self.state4: {self.state7:[transition4]},
            self.state5: {self.state6: [transition5]},
            self.state6: {}
        }

        pta = PTA()
        pta.G = G
        self.edsm = Learner(pta)
        self.edsm.setup('','')

    def test_states_with_same_input_different_output(self):
        compatible = self.edsm.is_input_compatible2([self.state2, self.state5])
        self.assertFalse(compatible, 'states are not input compatible')  # add assertion here

    def test_states_with_same_input_same_output(self):
        compatible = self.edsm.is_input_compatible2([self.state3, self.state5])
        self.assertTrue(compatible, 'states are not input compatible')  # add assertion here

    def test_states_with_different_input_same_output(self):
        compatible = self.edsm.is_input_compatible2([self.state0, self.state5])
        self.assertTrue(compatible, 'states are not input compatible')

    def test_states_with_same_input_different_output_target_state_of_same_type(self):
        compatible = self.edsm.is_input_compatible2([self.state0, self.state2])
        self.assertFalse(compatible, 'states are not input compatible')

    def test_states_with_same_input_different_output_target_state_of_different_type(self):
        compatible = self.edsm.is_input_compatible2([self.state3, self.state5, self.state6])
        self.assertTrue(compatible, 'states are not input compatible')
if __name__ == '__main__':
    unittest.main()
