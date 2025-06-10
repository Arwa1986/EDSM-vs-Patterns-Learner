import re

from DFASAT2.DFASAT_Variables2 import W, Y, Z, X

variables_counter = 0
variables_map = {}

def set_variables(number_of_colors, graph):
    #1- variables for coloring every state
    build_variables_color_for_every_state(number_of_colors, graph)
    #2- variables for accepted/rejected colors
    # build_variables_accepted_rejected_colors(number_of_colors)
    #3- variables for parent_relation
    build_variables_parent_relation(number_of_colors, graph)
    #4- variables for output_relation
    build_variables_output_relation(number_of_colors, graph)
    return variables_map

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


# def build_variables_accepted_rejected_colors(number_of_colors):
#     global variables_counter, variables_map, Z_end_index
#     for color_id in range(number_of_colors):
#             if Z(color_id) not in variables_map.values():
#                 variables_counter += 1
#                 variables_map[variables_counter] = Z(color_id)
#     Z_end_index = variables_counter
#     return variables_map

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