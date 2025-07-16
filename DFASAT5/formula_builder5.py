import re

from DFASAT5.DFASAT_Variables5 import X, Y, W, Z, YW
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

    # # 3- exactly-1 parent
    # print('building exactly_1_parent_relation ...')
    # clauses_list= exactly_1_parent_relation(num_of_colors, graph, variables_map)
    # write_to_file('c exactly_1_parent_relation', clauses_list, file_path)

    # # 4- one output for each input
    # print('building one_output_for_each_input ...')
    # clauses_list = one_output_for_each_input(num_of_colors, graph, variables_map)
    # write_to_file('c one_output_for_each_input', clauses_list, file_path)

    # 5- if parent has color --> child has color
    print('building child_colored_when_parent_colored ...')
    clauses_list= child_colored_when_parent_colored(num_of_colors, graph, variables_map)
    write_to_file('c child_colored_when_parent_colored', clauses_list, file_path)


def build_extra_formula(num_of_colors,  graph, file_path, exploration_map, variables_map):
    print('building extra formula...')

    # 6- symmetry breaking: each red state must have different color
    print('building different_colors_for_red_states ...')
    stateLabel_colorID_map, clauses_list, sink_state_color = different_colors_for_red_states(graph, variables_map)
    write_to_file('c different_colors_for_red_states', clauses_list, file_path)

    # 7- SYMMETRY BREAKING: transitions between red states must remain between the same states
    print('building no_changes_to_transitions_between_red_states ...')
    clauses_list = no_changes_to_transitions_between_red_states(graph, stateLabel_colorID_map, variables_map)
    write_to_file('c no_changes_to_transitions_between_red_states', clauses_list, file_path)

   # 8- if state is rejected , it can only have transitions to itself
    print('building rejected_are_sink_states ...')
    clauses_list = rejected_are_sink_states(num_of_colors, graph, variables_map, sink_state_color)
    write_to_file('c rejected_are_sink_states', clauses_list, file_path)

    print('building traget_1_accepted_state_per_input ...')
    clauses_list = traget_1_accepted_state_per_input(num_of_colors, graph, variables_map, sink_state_color)
    write_to_file('c traget_1_accepted_state_per_input', clauses_list, file_path)

    print('building at_least_1_transition_from_any_state ...')
    clauses_list = at_least_1_transition_from_any_state(num_of_colors, graph, variables_map)
    write_to_file('c at_least_1_transition_from_any_state', clauses_list, file_path)
    # 9- pattern: a_label should not follow b_label
    print('building b_should_not_follow_a ...')

    # rank_events_by_appearance:
    # ranked = sorted(exploration_map.items(), key=lambda item: item[1].get('percentage_of_appearance', 0), reverse=True)
    # ranked_exploration_map = dict(ranked)
    # counter = 1
    # for event, data in ranked_exploration_map.items():
    #     if counter>= len(exploration_map.keys())/2:  # only half of the events
    #         break
    #     clauses_list = ''
    #     for non_follower in data.get('not_followed_by', []):
    #         clauses_list += f'c {non_follower}_should_not_follow_{event}\n'
    #         clauses_list += b_should_not_follow_a(num_of_colors, variables_map, a=event, b=non_follower)
    #     write_to_file_in_new_line(file_path, clauses_list )
    #     counter+=1

    for event, data in exploration_map.items():
        # if event
        clauses_list = ''
        for non_follower in data.get('not_followed_by', []):
            clauses_list += f'c {non_follower}_should_not_follow_{event}\n'
            clauses_list += b_should_not_follow_a(num_of_colors, variables_map, a=event, b=non_follower)
        write_to_file_in_new_line(file_path, clauses_list)



def different_colors_for_red_states(graph, variables_map):
    clauses_list =[]
    global clauses_counter
    red_states = graph.get_red_states()
    current_variable = 0
    color_id = 0
    sink_state_color = 0
    temp_map = {}
    red_rejected_list = []
    for state in red_states:
        if state.type == 'accepted':
            _clause = ''
            current_variable = variables_map[X(state.label, color_id)]
            _clause += f'{current_variable} '
            temp_map[state.label] = color_id
            color_id += 1
            clauses_list.append(_clause)
        elif state.type == 'rejected':
            red_rejected_list.append(state.label)
    if len(red_rejected_list) > 0:
        for state in red_rejected_list:
            _clause = ''
            current_variable = variables_map[X(state, color_id)]
            _clause += f'{current_variable} '
            temp_map[state] = color_id
            clauses_list.append(_clause)
            sink_state_color = color_id
    else:
        sink_state_color = color_id
    return temp_map, clauses_list, sink_state_color

def exactly_1_color(num_of_colors, graph, variables_map):
    clauses_list = []
    global clauses_counter
    states = graph.get_all_states()
    for s in states:
        _clause_at_most_1 = ''
        _clause_at_least_1 = ''
        for color_id in range(num_of_colors):
            current_variable = variables_map[X(s.label, color_id)]
            _clause_at_most_1 += f'-{current_variable} '
            _clause_at_least_1 += f'{current_variable} '
        clauses_list.append(_clause_at_most_1)
        clauses_list.append(_clause_at_least_1)
    return clauses_list

def at_least_1_transition_from_any_state(num_of_colors, graph, variables_map):
    clauses_list = []
    for prnt_clr_id in range(num_of_colors):
        _clause = ''
        for input in graph.get_input_alphabet():
            for child_clr_id in range(num_of_colors):
                for output in graph.get_output_alphabet():
                    current_variable = variables_map[YW(input, output, prnt_clr_id, child_clr_id)]
                    if current_variable:
                        _clause += f'{current_variable} '
        clauses_list.append(_clause)
    return clauses_list

def traget_1_accepted_state_per_input(num_of_colors, graph, variables_map, sink_state_color):
    clauses_list = []
    for prnt_clr_id in range(num_of_colors):

        for input in graph.get_input_alphabet():
            for child_clr_id in range(num_of_colors):
                for output in graph.get_output_alphabet():
                    condition_YW_variable = variables_map[YW(input, output, prnt_clr_id, child_clr_id)]
                    condition_Z_variable = variables_map[Z(child_clr_id)]
                    for other_output in graph.get_output_alphabet():
                        _clause = ''
                        if other_output != output:
                            consecuance_variable = variables_map[YW(input, other_output, prnt_clr_id, sink_state_color)]
                            if condition_YW_variable and condition_Z_variable and consecuance_variable:
                                _clause += f'-{condition_YW_variable} -{condition_Z_variable} {consecuance_variable} '
                                clauses_list.append(_clause)
                #YW(load, 0, 0, 0) & Z(0) ⇒ ¬YW(load, j, 0, 1) & ¬YW(load, j, 0, 2) & ¬YW(load, j, 0, j) where j!=sink-state-color
                for other_child_clr_id in range(num_of_colors):
                    if other_child_clr_id != child_clr_id and other_child_clr_id != sink_state_color:
                        for output in graph.get_output_alphabet():
                            _clause = ''
                            condition_YW_variable = variables_map[YW(input, output, prnt_clr_id, child_clr_id)]
                            condition_Z_variable = variables_map[Z(child_clr_id)]
                            if condition_YW_variable and condition_Z_variable:
                                consecuance_variable = variables_map[YW(input, output, prnt_clr_id, other_child_clr_id)]
                                if consecuance_variable:
                                    _clause += f'-{condition_YW_variable} -{condition_Z_variable} -{consecuance_variable} '
                                    clauses_list.append(_clause)
    return clauses_list

# def exactly_1_parent_relation(num_of_colors, graph, variables_map):
#     clause_list = []
#     global clauses_counter
#     inputs_list = graph.get_input_alphabet()
#     for i in inputs_list:
#         for parent_color_id in range(num_of_colors):
#             _clause_target_at_most_one_color = ''
#             _clause_target_at_least_one_color = ''
#             for child_color_id in range(num_of_colors):
#                 current_variable = variables_map[Y(i, parent_color_id, child_color_id)]
#                 if current_variable:
#                     _clause_target_at_most_one_color += f'-{current_variable} '
#                     _clause_target_at_least_one_color += f'{current_variable} '
#             if _clause_target_at_most_one_color and _clause_target_at_least_one_color:
#                 clause_list.append(_clause_target_at_most_one_color)
#                 clause_list.append(_clause_target_at_least_one_color)
#     return clause_list

def separate_colors(num_of_colors, graph, variables_map):
    clauses_list = []
    # global clauses_counter
    states = graph.get_all_states()
    for s in states:

        for color_id in range(num_of_colors):
            _clause = ''
            current_variable_X = variables_map[X(s.label, color_id)]
            current_variable_Z = variables_map[Z(color_id)]
            if s.type == 'accepted':
                _clause += f'-{current_variable_X} {current_variable_Z} '
            else:
                _clause += f'-{current_variable_X} -{current_variable_Z} '
            clauses_list.append(_clause)
    return clauses_list

def child_colored_when_parent_colored(num_of_colors, graph, variables_map):
    clauses_list = []
    # global clauses_counter
    transitions = graph.get_all_transitions()
    for t in transitions:
        for parent_color_id in range(num_of_colors):
            parent_variable = variables_map[X(t.from_state.label, parent_color_id)]
            for child_color_id in range(num_of_colors):
                child_variable = variables_map[X(t.to_state.label, child_color_id)]
                parent_relation_variable = variables_map[YW(t.input, t.output, parent_color_id, child_color_id)]
                if parent_variable and child_variable and parent_relation_variable:
                    #_clause1: A parent relation is set when a state and its parent are colored
                    # _clause2: A parent relation forces a state once the parent is colored
                    _clause1 = ''; _clause2 = ''
                    # if parent_variable[0] == child_variable[0]:
                    #     _clause1 = f'-{child_variable[0]} {parent_relation_variable[0]} '
                    #     _clause2 = f'{child_variable[0]} -{parent_relation_variable[0]} '
                    # else:
                    _clause1 = f'-{parent_variable} -{child_variable} {parent_relation_variable} '
                    _clause2 += f'-{parent_variable} {child_variable} -{parent_relation_variable} '
                    clauses_list.append(_clause1)
                    clauses_list.append(_clause2)
    return clauses_list


# def one_output_for_each_input(num_of_colors, graph, variables_map):
#     clauses_list=[]
#     global clauses_counter
#     inputs = graph.get_input_alphabet()
#     outputs = graph.get_output_alphabet()
#     for i in inputs:
#         for parent_color_id in range(num_of_colors):
#             _clause1 = ''
#             _clause2 = ''
#             for o in outputs:
#                 current_variable = variables_map[W(i, parent_color_id, o)]
#                 if current_variable:
#                     _clause1 += f'-{current_variable} '
#                     _clause2 += f'{current_variable} '
#             clauses_list.append(_clause1)
#             clauses_list.append(_clause2)
#     return clauses_list

def no_changes_to_transitions_between_red_states(graph, stateLabel_colorID_map, variables_map):
    clauses_list = []
    # global clauses_counter
    red_states = graph.get_red_states()
    outgoing_transitions_for_red_states = graph.get_outgoing_transitions_for_list_of_states(None, red_states)
    for t in outgoing_transitions_for_red_states:
        if t.to_state.color == 'red':
            parent_color_id = stateLabel_colorID_map[t.from_state.label]
            child_color_id = stateLabel_colorID_map[t.to_state.label]
            current_variable = variables_map[YW(t.input, t.output, parent_color_id, child_color_id)]
            if current_variable:
                _clause_YW = f'{current_variable} '
                clauses_list.append(_clause_YW)
            # current_variable = variables_map[W(t.input, parent_color_id, t.output)]
            # if current_variable:
            #     _clause_W = f'{current_variable} '
            #     clauses_list.append(_clause_W)
    return clauses_list

def rejected_are_sink_states(num_of_colors, graph, variables_map, sink_state_color):
    clauses_list =[]
    # global clauses_counter
    # ¬Z(c) ==> ^ for in input (Y(i, c, c))
    # for color_id in range(num_of_colors):
    #     Z_var = variables_map[Z(color_id)]
    #     if Z_var:
    for i in graph.get_input_alphabet():
        _clause = f''
        for o in graph.get_output_alphabet():
            if YW(i, o, sink_state_color, sink_state_color) in variables_map.keys():
                current_variable = variables_map[YW(i, o, sink_state_color, sink_state_color)]
                if current_variable:
                    _clause += f'{current_variable} '
        clauses_list.append(_clause)
    return clauses_list

def b_should_not_follow_a(num_of_colors, variables_map, a, b):
    clauses_list = []
    _clause = ''
    # global clauses_counter
    # (Y(a.input,a.output,i,j) ⋀ Y(b.input,b.output,j,k) ⋀ Zj ) ⇒ ¬Zk where i!=j!=K
    a_input, a_output = split_input_output(a)
    b_input, b_output = split_input_output(b)

    for i in range(num_of_colors):
        # W_a_input_i_output = variables_map[W(a_input, i, a_output)]
        # if W_a_input_i_output:
            for j in range(num_of_colors):
                YW_a_i_j = variables_map[YW(a_input, a_output, i, j)]
                Z_j = variables_map[Z(j)]
                # W_b_input_j_output = variables_map[W(b_input, j, b_output)]
                if YW_a_i_j and Z_j:
                    for k in range(num_of_colors):
                        # if i==j and j==k:
                        #     continue
                        # else:
                            YW_b_j_k = variables_map[YW(b_input, b_output, j, k)]
                            Z_k = variables_map[Z(k)]
                            if YW_a_i_j and YW_b_j_k and Z_j and Z_k:
                                _clause += f'-{YW_a_i_j} -{YW_b_j_k} -{Z_j} -{Z_k} 0\n'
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
