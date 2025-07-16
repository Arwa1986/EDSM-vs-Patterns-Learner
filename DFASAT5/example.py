from DFASAT5.dfasat5 import run_dfasat
from Form_Converters.GraphObj_DotFile_converter import graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Graph import Graph
from State import State
from Transition import Transition

if __name__ == "__main__":
    # Example usage
    graph = Graph()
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
    s17 = State('s17', 'rejected')

    t3 = Transition(s0, s7, 'a/1')
    t1 = Transition(s0, s0, 'b/1')
    t2 = Transition(s0, s10, 'c/1')
    t2_2 = Transition(s0, s17, 'b/0')

    t6 = Transition(s10, s0, 'a/1')
    t5 = Transition(s10, s11, 'b/0')
    t4 = Transition(s10, s7, 'c/1')

    t7 = Transition(s7, s12, 'a/0')
    t9 = Transition(s7, s10, 'b/1')
    t8 = Transition(s7, s13, 'c/1')

    t10 = Transition(s13, s14, 'a/1')
    t11 = Transition(s13, s15, 'b/0')
    t12 = Transition(s13, s16, 'c/1')

    graph.graph = {
        s0: {s0: [t1], s10: [t2], s7: [t3], s17: [t2_2]},
        s10: {s0: [t6], s11: [t5], s7: [t4]},
        s7: {s12: [t7], s10: [t9], s13: [t8]},
        s11: {},
        s12: {},
        s13: {s14: [t10], s15: [t11], s16: [t12]},
        s14: {},
        s15: {},
        s16: {},
        s17:{}
    }
    graph.set_alphabet(['a/1', 'a/0', 'b/1', 'b/0', 'c/1'])
    graph.set_input_alphabet(['a', 'b', 'c'])
    graph.set_output_alphabet(['1', '0'])
    graph.set_initial_state(s0)
    exploration_map = {
        'a/1': {'followed_by': {'c/1': 20, 'b/1': 40, 'a/1':20}, 'not_followed_by': ['c/0', 'b/0', 'a/0'],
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
    graph.set_alphabet(['a/1', 'a/0', 'b/1', 'b/0','c/1'])
    graph.set_input_alphabet(['a', 'b', 'c'])
    graph.set_output_alphabet(['1', '0'])
    graph.set_initial_state(s0)

    # Add states and transitions to the graph
    system_name ='system1'
    model_graph = run_dfasat(graph,exploration_map,system_name)

    graph_to_dot(model_graph, f'{system_name}.dot')
    dot_to_png(f'{system_name}.dot', f'{system_name}.png')
