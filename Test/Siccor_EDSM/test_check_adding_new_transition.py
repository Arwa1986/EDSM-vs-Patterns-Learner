import unittest
from Graph import Graph
from State import State
from Transition import Transition
from Utilities.Sicco_EDSM import SiccoLearner
from Utilities.Tree import Tree


class MyTestCase(unittest.TestCase):
    def setUp(self):
        s0 = State(0, isInitial=True, type='accepted')
        self.s1 = State(1, type='accepted'); s2 = State(2, type='accepted')
        s3 = State(3, type='accepted'); s4 = State(4, type='accepted')
        self.s5 = State(5, type='accepted'); s6 = State(6, type='accepted')
        s7 = State(7, type='accepted'); s8 = State(8, type='accepted')
        s9 = State(9, type='rejected'); s10 = State(10, type='rejected')
        s11 = State(11, type='rejected'); s12 = State(12, type='rejected')
        s13 = State(13, type='accepted'); s14 = State(14, type='rejected')
        apta = Tree()
        apta.G.set_initial_state(s0)
        apta.G.graph = {
            s0: {
                self.s1: [Transition(s0, self.s1, 'open / 1')],
                s4: [Transition(s0, s4, 'load / 1')]
            },
            self.s1: {
                s2: [Transition(self.s1, s2, 'edit / 1')],
                s13: [Transition(self.s1, s13, 'exit / 2')]
            },
            s2: {s3: [Transition(s2, s3, 'save / 1')]},
            s3: {s10: [Transition(s3, s10, 'save / 1')]},
            s4: {self.s5: [Transition(s4, self.s5, 'open / 1')]},
            self.s5: {
                s6: [Transition(self.s5, s6, 'exit / 2')],
                s7: [Transition(self.s5, s7, 'edit / 1')]
            },
            s6: {s11: [Transition(s6, s11, 'edit / 1')]},
            s7: {s8: [Transition(s7, s8, 'save / 1')]},
            s8: {
                s9: [Transition(s8, s9, 'exit / 2')],
                s12: [Transition(s8, s12, 'load / 0')]
            },
            s9: {},  # No outgoing transitions
            s10: {},  # No outgoing transitions
            s11: {},  # No outgoing transitions
            s12: {},  # No outgoing transitions
            s13: {s14: [Transition(s13, s14, 'save / 0')]},
            s14: {}  # No outgoing transitions
        }
        self.sicco = SiccoLearner(apta)
        self.sicco.setup('')

    def test_something(self):
        result = self.sicco.adding_new_transition(self.s1, [self.s1, self.s5])
        self.assertFalse(result)  # add assertion here


if __name__ == '__main__':
    unittest.main()
