import re

from DFASAT2.DFASAT_Variables2 import X, Y, W, Z
from Utilities.write_clear_file import write_to_file_in_new_line

clauses_counter = 0

def build_formula(num_of_colors, graph, file_path, exploration_map, variables_map):
    build_base_formula(num_of_colors, graph, file_path, variables_map)
    build_extra_formula(num_of_colors, graph, file_path, exploration_map, variables_map)
    return clauses_counter

def build_base_formula(num_of_colors, graph, file_path, variables_map):
    print('building base formula...')
    # 1- each state (red or non-red) must have exactly-1 color
    print('building exactly-1 color ...')
    clauses_list= exactly_1_color(num_of_colors, graph, variables_map)
    write_to_file('c exactly_1_color', clauses_list, file_path)

    # 2- each state either accepted or rejected
    print('building separate colors ...')
    clauses_list = separate_colors(num_of_colors, graph, variables_map)
    write_to_file('c separate_colors', clauses_list, file_path)

    # 3- exactly-1 parent
    print('building exactly_1_parent_relation ...')
    clauses_list= exactly_1_parent_relation(num_of_colors, graph, variables_map)
    write_to_file('c exactly_1_parent_relation', clauses_list, file_path)

    # 4- one output for each input
    print('building one_output_for_each_input ...')
    clauses_list = one_output_for_each_input(num_of_colors, graph, variables_map)
    write_to_file('c one_output_for_each_input', clauses_list, file_path)

    # 5- if parent has color --> child has color
    print('building child_colored_when_parent_colored ...')
    clauses_list= child_colored_when_parent_colored(num_of_colors, graph, variables_map)
    write_to_file('c child_colored_when_parent_colored', clauses_list, file_path)


def build_extra_formula(num_of_colors,  graph, file_path, exploration_map, variables_map):
    print('building extra formula...')

    # 6- symmetry breaking: each red state must have different color
    print('building different_colors_for_red_states ...')
    stateLabel_colorID_map, clauses_list = different_colors_for_red_states(graph, variables_map)
    write_to_file('c different_colors_for_red_states', clauses_list, file_path)

    # 7- SYMMETRY BREAKING: transitions between red states must remain between the same states
    print('building no_changes_to_transitions_between_red_states ...')
    clauses_list = no_changes_to_transitions_between_red_states(graph, stateLabel_colorID_map, variables_map)
    write_to_file('c no_changes_to_transitions_between_red_states', clauses_list, file_path)

   # 8- if state is rejected , it can only have transitions to itself
    print('building rejected_are_sink_states ...')
    clauses_list = rejected_are_sink_states(num_of_colors, graph, variables_map)
    write_to_file('c rejected_are_sink_states', clauses_list, file_path)

    # 9- pattern: a_label should not follow b_label
    print('building b_should_not_follow_a ...')
    clauses_list = ''
    for event, data in exploration_map.items():
        for non_follower in data.get('not_followed_by', []):
            clauses_list += f'c {non_follower}_should_not_follow_{event}\n'
            clauses_list += b_should_not_follow_a(num_of_colors, variables_map, a=event, b=non_follower)
    write_to_file_in_new_line(file_path, clauses_list, )


def different_colors_for_red_states(graph, variables_map):
    clauses_list =[]
    global clauses_counter
    red_states = graph.get_red_states()
    current_variable = 0
    color_id = 0
    temp_map = {}
    for state in red_states:
        _clause = ''
        current_variable = [k for k, v in variables_map.items() if v == X(state.label, color_id)]
        _clause += f'{current_variable[0]} '
        temp_map[state.label] = color_id
        color_id += 1
        clauses_list.append(_clause)
    return temp_map, clauses_list

def exactly_1_color(num_of_colors, graph, variables_map):
    clauses_list = []
    global clauses_counter
    states = graph.get_all_states()
    for s in states:
        _clause_at_most_1 = ''
        _clause_at_least_1 = ''
        for color_id in range(num_of_colors):
            current_variable = [k for k, v in variables_map.items() if v == X(s.label, color_id)]
            _clause_at_most_1 += f'-{current_variable[0]} '
            _clause_at_least_1 += f'{current_variable[0]} '
        clauses_list.append(_clause_at_most_1)
        clauses_list.append(_clause_at_least_1)
    return clauses_list

def exactly_1_parent_relation(num_of_colors, graph, variables_map):
    clause_list = []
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
                clause_list.append(_clause_target_at_most_one_color)
                clause_list.append(_clause_target_at_least_one_color)
    return clause_list

def separate_colors(num_of_colors, graph, variables_map):
    clauses_list = []
    global clauses_counter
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
            clauses_list.append(_clause)
    return clauses_list

def child_colored_when_parent_colored(num_of_colors, graph, variables_map):
    clauses_list = []
    global clauses_counter
    transitions = graph.get_all_transitions()
    for t in transitions:
        for parent_color_id in range(num_of_colors):
            parent_variable = [k for k, v in variables_map.items() if v == X(t.from_state.label, parent_color_id)]
            for child_color_id in range(num_of_colors):
                child_variable = [k for k, v in variables_map.items() if v == X(t.to_state.label, child_color_id)]
                parent_relation_variable = [k for k, v in variables_map.items() if v == Y(t.input, parent_color_id, child_color_id)]
                if parent_variable and child_variable and parent_relation_variable:
                    #_clause1: A parent relation is set when a state and its parent are colored
                    # _clause2: A parent relation forces a state once the parent is colored
                    _clause1 = ''; _clause2 = ''
                    # if parent_variable[0] == child_variable[0]:
                    #     _clause1 = f'-{child_variable[0]} {parent_relation_variable[0]} '
                    #     _clause2 = f'{child_variable[0]} -{parent_relation_variable[0]} '
                    # else:
                    _clause1 = f'-{parent_variable[0]} -{child_variable[0]} {parent_relation_variable[0]} '
                    _clause2 += f'-{parent_variable[0]} {child_variable[0]} -{parent_relation_variable[0]} '
                    clauses_list.append(_clause1)
                    clauses_list.append(_clause2)
    return clauses_list


def one_output_for_each_input(num_of_colors, graph, variables_map):
    clauses_list=[]
    global clauses_counter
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
            clauses_list.append(_clause1)
            clauses_list.append(_clause2)
    return clauses_list

def no_changes_to_transitions_between_red_states(graph, stateLabel_colorID_map, variables_map):
    clauses_list = []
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
                clauses_list.append(_clause_Y)
            _clause_W = ''
            current_variable = [k for k, v in variables_map.items() if v == W(t.input, parent_color_id, t.output)]
            if current_variable:
                _clause_W += f'{current_variable[0]} '
                clauses_list.append(_clause_W)
    return clauses_list

def rejected_are_sink_states(num_of_colors, graph, variables_map):
    clauses_list =[]
    global clauses_counter
    # ¬Z(c) ==> ^ for in input (Y(i, c, c))
    for color_id in range(num_of_colors):
        Z_var = [k for k, v in variables_map.items() if v == Z(color_id)]
        if Z_var:

            for i in graph.get_input_alphabet():
                _clause = ''
                current_variable = [k for k, v in variables_map.items() if v == Y(i, color_id, color_id)]
                if current_variable:
                    _clause += f'{Z_var[0]} {current_variable[0]} '
                clauses_list.append(_clause)
    return clauses_list

def b_should_not_follow_a(num_of_colors, variables_map, a, b):
    clauses_list = []
    _clause = ''
    global clauses_counter
    # (Y(a.input,i,j) ⋀  W(a.input,i,a.output) ⋀ Y(b.input,j,k) ⋀  W(b.input,i,b.output) ⋀ Zj ) ⇒ ¬Zk where i!=j!=K
    a_input, a_output = split_input_output(a)
    b_input, b_output = split_input_output(b)

    for i in range(num_of_colors):
        W_a_input_i_output = [k for k, v in variables_map.items() if v == W(a_input, i, a_output)]
        if W_a_input_i_output:
            for j in range(num_of_colors):
                Y_a_input_i_j = [k for k, v in variables_map.items() if v == Y(a_input, i, j)]
                Z_j = [k for k, v in variables_map.items() if v == Z(j)]
                W_b_input_j_output = [k for k, v in variables_map.items() if v == W(b_input, j, b_output)]
                if Y_a_input_i_j and W_a_input_i_output and W_b_input_j_output and Z_j:
                    for k in range(num_of_colors):
                        if i==j and j==k:
                            continue
                        else:
                            Y_b_input_j_k = [x for x, v in variables_map.items() if v == Y(b_input, j, k)]
                            Z_k = [x for x, v in variables_map.items() if v == Z(k)]
                            if Y_a_input_i_j and W_a_input_i_output and Y_b_input_j_k and W_b_input_j_output and Z_j and Z_k:
                                _clause += f'-{Y_a_input_i_j[0]} -{W_a_input_i_output[0]} -{Y_b_input_j_k[0]} -{W_b_input_j_output[0]} -{Z_j[0]} -{Z_k[0]} 0\n'
                                # clauses_list.append(_clause)
    return _clause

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

def write_to_file(little_string, content_list, file_path):
    global clauses_counter
    with open(file_path, 'a') as f:
        f.write(f'{little_string}\n')
        for item in content_list:
            f.write(f"{item}0\n") #0 in minisat means end of clause
            clauses_counter += 1
