import re

from DFASAT2.DFASAT_Variables2 import X, Y, Z, W
from Form_Converters.GraphObj_DotFile_converter import graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Graph import Graph
from State import State
from Transition import Transition
from Utilities.write_clear_file import write_to_file_in_new_line, clear_file
import subprocess

variables_counter = 0
variables_map = {}
clauses_counter = 0
X_end_index = 0
Y_end_index = 0
Z_end_index = 0
W_end_index = 0
def run_dfasat(graph):
    formula_file_path = 'dfasat_formula.txt'
    clear_file(formula_file_path)

    red_states = graph.get_red_states()
    num_of_colors = len(red_states)

    set_variables(num_of_colors, graph)

    build_formula(num_of_colors, graph, formula_file_path)

    sat_result = run_minisat(formula_file_path)

    model_graph_obj = None
    if sat_result == "UNSAT":
        print ("UNSAT")
        num_of_colors += 1
        #  try again
    elif sat_result == "Unknown output format":
        print("Unknown output format")
    else:
        model_dict = get_model(sat_result)
        model_graph_obj = dict_to_graph(model_dict, graph, sat_result)

    print(variables_map)
    # print(model)
    return model_graph_obj

def build_formula(num_of_colors, graph, file_path):
    build_base_formula(num_of_colors, graph, file_path)
    build_extra_formula(num_of_colors, graph, file_path)

def build_base_formula(num_of_colors, graph, file_path):
    # 1- each state (red or non-red) must have exactly-1 color
    exactly_1_color(num_of_colors, graph, file_path)
    # 2- exactly-1 parent
    # exactly_1_parent_relation(num_of_colors, graph, file_path)
    # 3- each state either accepted or rejected
    separate_colors(num_of_colors, graph, file_path)
    # 4- if parent has color --> child has color
    child_colored_when_parent_colored(num_of_colors, graph, file_path)
    # 5- Deterministic: each input/output exit a color must target one color
    # transitions_target_one_color(num_of_colors, graph, file_path)
    # 6- one output for each input
    one_output_for_each_input(num_of_colors, graph, file_path)

def build_extra_formula(num_of_colors,  graph, file_path):
    # 5- symmetry breaking: each red state must have different color
    stateLabel_colorID_map = different_colors_for_red_states(graph, file_path)
    # 6- SYMMETRY BREAKING: transitions between red states must remain between the same states
    no_changes_to_transitions_between_red_states(graph, file_path, stateLabel_colorID_map)
    # 7- if state is rejected , it can only have transitions to itself
    rejected_are_sink_states(num_of_colors, graph, file_path)
    # 6- any pattern


def different_colors_for_red_states(graph, file_path):
    write_to_file_in_new_line(file_path, 'c different_colors_for_red_states')
    global variables_map, clauses_counter
    red_states = graph.get_red_states()
    current_variable = 0
    color_id = 0
    temp_map = {}
    for state in red_states:
        _clause = ''
        current_variable = [k for k, v in variables_map.items() if v == X(state.label, color_id)]
        _clause += f'{current_variable[0]} 0'
        temp_map[state.label] = color_id
        color_id += 1
        clauses_counter += 1
        write_to_file_in_new_line(file_path, _clause)
    return temp_map

def exactly_1_color(num_of_colors, graph, file_path):
    write_to_file_in_new_line(file_path, 'c exactly_1_color')
    global variables_map, clauses_counter
    states = graph.get_all_states()
    for s in states:
        _clause_at_most_1 = ''
        _clause_at_least_1 = ''
        for color_id in range(num_of_colors):
            current_variable = [k for k, v in variables_map.items() if v == X(s.label, color_id)]
            _clause_at_most_1 += f'-{current_variable[0]} '
            _clause_at_least_1 += f'{current_variable[0]} '
        _clause_at_most_1 += '0'
        _clause_at_least_1 += '0'
        clauses_counter += 2
        write_to_file_in_new_line(file_path, _clause_at_most_1)
        write_to_file_in_new_line(file_path, _clause_at_least_1)

def exactly_1_parent_relation(num_of_colors, graph, file_path):
    write_to_file_in_new_line(file_path, 'c exactly_1_parent_relation')
    global clauses_counter
    inputs_list = graph.get_input_alphabet()
    for i in inputs_list:
        for parent_color_id in range(num_of_colors):
            _clause_target_at_most_one_color = ''
            _clause_target_at_least_one_color = ''
            for child_color_id in range(num_of_colors):
                current_variable = [k for k, v in variables_map.items() if v == Y(i, parent_color_id, child_color_id)]
                if current_variable:
                    _clause_target_at_most_one_color += f'-{current_variable[0]} '
                    _clause_target_at_least_one_color += f'{current_variable[0]} '
            if _clause_target_at_most_one_color and _clause_target_at_least_one_color:
                _clause_target_at_most_one_color += f'0'
                _clause_target_at_least_one_color += f'0'
                clauses_counter += 2
                write_to_file_in_new_line(file_path, _clause_target_at_most_one_color)
                write_to_file_in_new_line(file_path, _clause_target_at_least_one_color)

def separate_colors(num_of_colors, graph, file_path):
    write_to_file_in_new_line(file_path, 'c separate_colors')
    global variables_map, clauses_counter
    states = graph.get_all_states()
    for s in states:

        for color_id in range(num_of_colors):
            _clause = ''
            current_variable_X = [k for k, v in variables_map.items() if v == X(s.label, color_id)]
            current_variable_Z = [k for k, v in variables_map.items() if v == Z(color_id)]
            if s.type == 'accepted':
                _clause += f'-{current_variable_X[0]} {current_variable_Z[0]} '
            else:
                _clause += f'-{current_variable_X[0]} -{current_variable_Z[0]} '
            _clause += '0'
            clauses_counter += 1
            write_to_file_in_new_line(file_path, _clause)

def child_colored_when_parent_colored(num_of_colors, graph, file_path):
    write_to_file_in_new_line(file_path, 'c child_colored_when_parent_colored')
    global variables_map, clauses_counter
    transitions = graph.get_all_transitions()
    for t in transitions:
        for parent_color_id in range(num_of_colors):
            parent_variable = [k for k, v in variables_map.items() if v == X(t.from_state.label, parent_color_id)]
            for child_color_id in range(num_of_colors):
                child_variable = [k for k, v in variables_map.items() if v == X(t.to_state.label, child_color_id)]
                parent_relation_variable = [k for k, v in variables_map.items() if v == Y(t.input, parent_color_id, child_color_id)]
                #_clause1: A parent relation is set when a state and its parent are colored
                _clause1 = ''
                _clause1 += f'-{parent_variable[0]} -{child_variable[0]} {parent_relation_variable[0]} 0'
                write_to_file_in_new_line(file_path, _clause1)
                #_clause2: A parent relation forces a state once the parent is colored
                _clause2 = ''
                _clause2 += f'-{parent_variable[0]} {child_variable[0]} -{parent_relation_variable[0]} 0'
                write_to_file_in_new_line(file_path, _clause2)
                clauses_counter += 2

# def transitions_target_one_color(num_of_colors, graph, file_path):
#     write_to_file_in_new_line(file_path, 'c transitions_target_one_color')
#     inputs = graph.get_input_alphabet()
#     outputs = graph.get_output_alphabet()
#     global clauses_counter
#     for i in inputs:
#         for o in outputs:
#             for parent_color_id in range(num_of_colors):
#                 _clause = ''
#                 for child_color_id in range(num_of_colors):
#                     current_variable = [k for k, v in variables_map.items() if v == Y(i, o, parent_color_id, child_color_id)]
#                     if current_variable:
#                         _clause += f'-{current_variable[0]} '
#                 if _clause:
#                     _clause += '0'
#                     clauses_counter += 1
#                     write_to_file_in_new_line(file_path, _clause)

def one_output_for_each_input(num_of_colors, graph, file_path):
    write_to_file_in_new_line(file_path, 'c one_output_for_each_input')
    global variables_map, clauses_counter
    inputs = graph.get_input_alphabet()
    outputs = graph.get_output_alphabet()
    for i in inputs:
        for parent_color_id in range(num_of_colors):
            _clause1 = ''
            _clause2 = ''
            for o in outputs:
                current_variable = [k for k, v in variables_map.items() if v == W(i, parent_color_id, o)]
                if current_variable:
                    _clause1 += f'-{current_variable[0]} '
                    _clause2 += f'{current_variable[0]} '
            _clause1 += '0'
            _clause2 += '0'
            clauses_counter += 2
            write_to_file_in_new_line(file_path, _clause1)
            write_to_file_in_new_line(file_path, _clause2)

def no_changes_to_transitions_between_red_states(graph, file_path, stateLabel_colorID_map):
    global clauses_counter
    red_states = graph.get_red_states()
    outgoing_transitions_for_red_states = graph.get_outgoing_transitions_for_list_of_states(None, red_states)
    for t in outgoing_transitions_for_red_states:
        if t.to_state.color == 'red':
            _clause_Y = ''

            parent_color_id = stateLabel_colorID_map[t.from_state.label]
            child_color_id = stateLabel_colorID_map[t.to_state.label]
            current_variable = [k for k, v in variables_map.items() if v == Y(t.input, parent_color_id, child_color_id)]
            if current_variable:
                _clause_Y += f'{current_variable[0]} '
                _clause_Y += '0'
                clauses_counter += 1
                write_to_file_in_new_line(file_path, _clause_Y)
            _clause_W = ''
            current_variable = [k for k, v in variables_map.items() if v == W(t.input, parent_color_id, t.output)]
            if current_variable:
                _clause_W += f'{current_variable[0]} '
                _clause_W += '0'
                clauses_counter += 1
                write_to_file_in_new_line(file_path, _clause_W)

def rejected_are_sink_states(num_of_colors, graph, file_path):
    write_to_file_in_new_line(file_path, 'c rejected_are_sink_states')
    global variables_map, clauses_counter
    # ¬Z(c) ==> ^ for in input (Y(i, c, c))
    for color_id in range(num_of_colors):
        Z_var = [k for k, v in variables_map.items() if v == Z(color_id)]
        if Z_var:

            for i in graph.get_input_alphabet():
                _clause = ''
                current_variable = [k for k, v in variables_map.items() if v == Y(i, color_id, color_id)]
                if current_variable:
                    _clause += f'{Z_var[0]} {current_variable[0]} '
                _clause += '0'
                clauses_counter += 1
                write_to_file_in_new_line(file_path, _clause)

def set_variables(number_of_colors, graph):
    #1- variables for coloring every state
    build_variables_color_for_every_state(number_of_colors, graph)
    #2- variables for accepted/rejected colors
    build_variables_accepted_rejected_colors(number_of_colors)
    #3- variables for parent_relation
    build_variables_parent_relation(number_of_colors, graph)
    #4- variables for output_relation
    build_variables_output_relation(number_of_colors, graph)

def build_variables_color_for_every_state(num_of_colors, graph):
    global variables_counter, variables_map, X_end_index
    states = graph.get_all_states()
    for s in states:
        for color_id in range(num_of_colors):
            if X(s.label, color_id) not in variables_map.values():
                variables_counter += 1
                variables_map[variables_counter] = X(s.label, color_id)
    X_end_index = variables_counter
    return variables_map


def build_variables_accepted_rejected_colors(number_of_colors):
    global variables_counter, variables_map, Z_end_index
    for color_id in range(number_of_colors):
            if Z(color_id) not in variables_map.values():
                variables_counter += 1
                variables_map[variables_counter] = Z(color_id)
    Z_end_index = variables_counter
    return variables_map

def build_variables_parent_relation(num_of_colors, graph):
    global variables_counter, variables_map, Y_end_index
    alphabet = graph.get_alphabet()
    for a in alphabet:
        _input, _output  = split_input_output(a)
        for parent_color_id in range(num_of_colors):
            for child_color_id in range(num_of_colors):
                if Y(_input, parent_color_id, child_color_id) not in variables_map.values():
                    variables_counter += 1
                    variables_map[variables_counter] = Y(_input, parent_color_id, child_color_id)
    Y_end_index = variables_counter
    return variables_map

def build_variables_output_relation(num_of_colors, graph):
    global variables_counter, variables_map, W_end_index
    alphabet = graph.get_alphabet()
    for a in alphabet:
        _input, _output = split_input_output(a)
        for parent_color_id in range(num_of_colors):
            for o in graph.get_output_alphabet():
                if W(_input, parent_color_id, o) not in variables_map.values():
                    variables_counter += 1
                    variables_map[variables_counter] = W(_input, parent_color_id, o)
    W_end_index = variables_counter
    return variables_map

def split_input_output(label):
    match = re.search(r'\s*/\s*', label)
    _input = None
    _output = None
    if match:
        input_end = match.start()
        output_start = match.end()
        _input = label[:input_end]
        _output = label[output_start:]
    return _input, _output

def run_minisat(input_cnf):
    output_file = 'result.txt'
    global clauses_counter
    global variables_counter
    write_to_file_in_new_line(input_cnf, 'p cnf ' + str(variables_counter) + ' ' + str(clauses_counter))

    result = subprocess.run(['minisat', input_cnf, output_file], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    with open(output_file, 'r') as f:
        lines = f.readlines()

    if not lines:
        return "Unknown error or empty result"

    if lines[0].strip() == "UNSAT":
        return "UNSAT"
    elif lines[0].strip() == "SAT":
        model = list(map(int, lines[1].split()))
        # Filter out the zero at the end
        model = [v for v in model if v != 0]
        return model
    else:
        return "Unknown output format"

def get_model(sat_solution):
    global variables_map, X_end_index, Y_end_index, Z_end_index, W_end_index
    model = None
    graph_dict = {}

    accepted_rejected_map = {}
    for var_index in range(X_end_index+1,Z_end_index+1):
        variable = variables_map[var_index]
        if isinstance(variable, Z):
            if sat_solution[var_index-1] > 0 : #
                accepted_rejected_map[variable.color_id] = State(label=variable.color_id, type='accepted')
            else:
                accepted_rejected_map[variable.color_id] = State(label=variable.color_id, type='rejected')

    transition_map_temp = {}
    for var_index in range(Z_end_index+1,Y_end_index+1):
        if sat_solution[var_index-1] > 0:
            variable = variables_map[var_index]
            if isinstance(variable, Y):
                parent_color_id = variable.parent_color_id
                child_color_id = variable.child_color_id
                input = f'{variable.input}'
                if (parent_color_id, input) not in transition_map_temp:
                    transition_map_temp[(parent_color_id, input)] = {"output" :None, "child_color_id": child_color_id}
                else:
                    transition_map_temp[(parent_color_id, input)]["child_color_id"] = child_color_id

    for var_index in range(Y_end_index+1,W_end_index+1):
        if sat_solution[var_index-1] > 0:
            variable = variables_map[var_index]
            if isinstance(variable, W):
                parent_color_id = variable.color_id
                output = variable.output
                input = variable.input
                if (parent_color_id, input) not in transition_map_temp:
                    transition_map_temp[(parent_color_id, input)] = {"output" :output, "child_color_id": None}
                else:
                    transition_map_temp[(parent_color_id, input)]["output"] = output
    # Create the graph_dict
    for k,state in accepted_rejected_map.items():
        graph_dict[state] = {}
    for (parent_color_id, input), transition in transition_map_temp.items():
        child_color_id = transition["child_color_id"]
        parent_state = next((state for state in accepted_rejected_map.values() if state.label == parent_color_id), None)
        child_state =  next((state for state in accepted_rejected_map.values() if state.label == child_color_id), None)
        if parent_state and child_state:
            if parent_state not in graph_dict.keys():
                graph_dict[parent_state] = {child_state : [Transition(parent_state, child_state, f'{input}/{transition["output"]}')]}
            elif child_state not in graph_dict[parent_state].keys():
                graph_dict[parent_state][child_state] = [Transition(parent_state, child_state, f'{input}/{transition["output"]}')]
            else:
                graph_dict[parent_state][child_state].append(Transition(parent_state, child_state, f'{input}/{transition["output"]}'))

    return graph_dict

def dict_to_graph(model_dict, graph, sat_result):
    new_graph_obj = Graph()
    new_graph_obj.set_input_alphabet(graph.get_input_alphabet())
    new_graph_obj.set_output_alphabet(graph.get_output_alphabet())
    new_graph_obj.set_alphabet(graph.get_alphabet())
    new_graph_obj.graph = model_dict
    # set the initial state
    initial_state_in_partial_model= graph.get_initial_state()
    var_list = [k for k, v in variables_map.items() if isinstance(v,X) and v.state_label == initial_state_in_partial_model.label]
    for var in var_list:
        if var in sat_result and var > 0:
            color_for_initial_state = variables_map[var].color_id
            ref_state = next((state for state in new_graph_obj.graph.keys() if state.label == color_for_initial_state), None)
            ref_state.isInitial = True
            new_graph_obj.set_initial_state(new_graph_obj.graph[ref_state])
            break

    return new_graph_obj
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

    t3 = Transition(s0, s7, 'a/1')
    t1 = Transition(s0,s0, 'b/1')
    t2 = Transition(s0,s10, 'c/1')

    t6 = Transition(s10, s0, 'a/1')
    t5 = Transition(s10, s11, 'b/0')
    t4 = Transition(s10,s7, 'c/1')


    t7 = Transition(s7,s12, 'a/0')
    t9 = Transition(s7,s10, 'b/1')
    t8 = Transition(s7,s13, 'c/1')


    t10 = Transition(s13,s14, 'a/1')
    t11 = Transition(s13,s15, 'b/0')
    t12 = Transition(s13,s16, 'c/1')

    graph.graph = {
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
    graph.set_alphabet(['a/1', 'a/0', 'b/1', 'b/0','c/1'])
    graph.set_input_alphabet(['a', 'b', 'c'])
    graph.set_output_alphabet(['1', '0'])
    graph.set_initial_state(s0)
    # Add states and transitions to the graph
    model_graph = run_dfasat(graph)

    graph_to_dot(model_graph, 'graph.dot')
    dot_to_png('graph.dot', 'graph.png')

    # result = run_minisat('rand1_2_theory.cnf')
    # print(result)