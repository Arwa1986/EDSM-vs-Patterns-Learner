import unittest

from Graph import Graph
from State import State
from Transition import Transition
from Utilities.Tree import Tree


class MyTestCase(unittest.TestCase):
    def setUp(self):
        # s0 = State(0, isInitial=True, type='accepted')
        # s1 = State(1, type='accepted')
        # s2 = State(2, type='accepted')
        # s3 = State(3, type='rejected')
        # self.RefDFA_G = Graph()
        # self.RefDFA_G.graph={
        #     s0: {
        #         s1:[Transition(s0, s1, 'open / 1')],
        #         s0:[Transition(s0, s0, 'load / 1')],
        #         s3:[Transition(s0, s3, 'edit / 0'), Transition(s0, s3, 'exit / 0'), Transition[s0, s3, 'save / 0']]
        #     },
        #     s1: {
        #         s2:[Transition(s1, s2, 'edit / 1')],
        #         s0:[Transition(s1, s0, 'exit / 2')],
        #         s3:[Transition(s1, s3, 'open / 0'), Transition(s1, s3, 'load / 0'), Transition(s1, s3, 'save / 0')]
        #     },
        #     s2: {
        #         s1:[Transition(s2, s1, 'save / 1')],
        #         s2:[Transition(s2, s2, 'edit / 1')],
        #         s3:[Transition(s2, s3, 'open / 0'), Transition(s2, s3, 'load / 0'), Transition(s2, s3, 'exit / 0')]
        #     },
        #     s3: {
        #         s3: [Transition(s3, s3, 'save / 0'),
        #              Transition(s3, s3, 'edit / 0'),
        #              Transition(s3, s3, 'exit / 0'),
        #              Transition(s3, s3, 'open / 0'),
        #              Transition(s3, s3, 'load / 0')]
        #         }
        # }
        # self.RefDFA_G.initial_state = State(0)
        self.Pos_traces=[
            ['open / 1', 'edit / 1', 'save / 1'],
            ['load / 1', 'open / 1', 'exit / 2'],
            ['load / 1', 'open / 1', 'edit / 1', 'save / 1'],
            ['load / 1', 'open / 1', 'edit / 1', 'save / 1', 'exit / 2']
        ]
        self.Neg_traces = [
            ['open / 1', 'edit / 1', 'save / 1', 'save / 1'],
            ['load / 1', 'open / 1', 'exit / 2', 'edit / 1'],
            ['load / 1', 'open / 1', 'edit / 1', 'save / 1', 'load / 0'],
            ['open / 1', 'exit / 2', 'save / 0']
        ]

    def test_something(self):
        apta = Tree()
        apta.build_tree(self.Pos_traces, self.Neg_traces)
        apta.G.print_graph()
        states_list=[]
        for i in range(14):
            states_list[i] = State(i)
            if i == 0:
                states_list[i].isInitial = True
            if i in [10, 11, 12, 14]:
                states_list[i].type = 'rejected'
            else:
                states_list[i].type = 'accepted'
        expected_tree = Graph()
        expected_tree.graph ={
            states_list[0]:{
            },
            states_list[1]: {
            },
            states_list[3]: {
            },
            states_list[4]: {
            },
            states_list[5]: {
            },
        }


if __name__ == '__main__':
    unittest.main()
