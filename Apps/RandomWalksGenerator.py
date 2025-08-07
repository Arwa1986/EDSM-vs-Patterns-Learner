import random
import re
from copy import copy

from Graph import Graph
from State import State
from Transition import Transition


def generate_random_walks(graph:Graph, max_length, positive_walks_size, negative_walks_size):
    positive_walks = generate_Training_positive_walks_sink_state_is_rejected(positive_walks_size, max_length, graph)
    negative_walks = generate_prefixed_closed_negative_walks_sink_state_is_rejected(negative_walks_size, max_length, graph)

    return positive_walks, negative_walks

# def genetare_transition_cover_walks(graph, max_length, positive_walks_size):
#     positive_walks = []
#     i = 0
#     all_states = graph.get_all_states()
#     all_transitions = set(graph.get_outgoing_transitions_for_list_of_states(None, all_states))
#     discovered_transitions = set()
#     loop_counter = 0
#     while discovered_transitions != all_transitions:
#         loop_counter += 1
#         # walk_length = random.randint(1, max_length)
#         walk_length = max_length
#         walk = []
#         current_state = graph.initial_state
#         for j in range(walk_length):
#             input = random.choice(graph.input_alphabet)
#             transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input)
#             walk.append(transition.label)
#             if transition not in discovered_transitions:
#                 discovered_transitions.add(transition)
#                 break
#             current_state = graph.get_target_state(current_state, input)
#         if walk not in positive_walks:
#             positive_walks.append(walk)
#             i += 1
#     print(f'loop counter: {loop_counter}')
#     return positive_walks

# def generate_Training_positive_walks(positive_walks_size, max_length, graph):
#     positive_walks = []
#     i = 0
#     all_states = graph.get_all_states()
#     all_transitions = set(graph.get_outgoing_transitions_for_list_of_states(None, all_states))
#     discovered_transitions = set()
#     loop_counter = 0
#     while i < positive_walks_size or (discovered_transitions!=all_transitions):
#         loop_counter += 1
#         walk_length = random.randint(1, max_length)
#         walk = []
#         current_state = graph.initial_state
#         for j in range(walk_length):
#             input_key = f'{random.choice(graph.input_alphabet)}'
#             transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input_key)
#             walk.append(f'{transition.input_key}/{transition.output_key}')
#             if transition not in discovered_transitions:
#                 discovered_transitions.add(transition)
#             current_state = graph.get_target_state(current_state, input_key)
#         if walk not in positive_walks:
#             positive_walks.append(walk)
#             i += 1
#     print(f'loop counter: {loop_counter}')
#     return positive_walks
# def generate_Training_positive_walks(positive_walks_size, max_length, graph):
def generate_positive_walks(positive_walks_size, graph):
    # positive walks that are not neccessarily cover all transitions and states
    positive_walks = []
    while len(positive_walks) < positive_walks_size :
        walk = []
        current_state = graph.initial_state
        _continue = True
        while _continue:
            input_key = f'{random.choice(graph.input_alphabet)}'
            transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input_key)
            walk.append(f'{transition.input_key}/{transition.output_key}')
            current_state = graph.get_target_state(current_state, input_key)
            _continue = toss_a_coin()
        if walk not in positive_walks:
            positive_walks.append(walk)
    return positive_walks

def generate_prefixed_closed_negative_walks(negative_walks_size, graph):
    negative_walks = []
    while len(negative_walks) < negative_walks_size:
        walk = []
        current_state = graph.initial_state
        _continue = True
        while _continue:
            input_key = f'{random.choice(graph.input_alphabet)}'
            output_key = graph.get_output(current_state, input)
            walk.append(f'{input_key}/{output_key}')
            current_state = graph.get_target_state(current_state, input)
            _continue = toss_a_coin()
        # generate the last transition that makes the walk negative. (add not exsitiing transition to the walk)
        input_key = f'{random.choice(graph.input_alphabet)}'
        output_key = get_not_exist_output(current_state, input_key, graph)
        walk.append(f'{input_key}/{output_key}')

        if walk not in negative_walks:
            negative_walks.append(walk)

    return negative_walks

def get_not_exist_output(state, input_key, graph):
    actual_output_key = graph.get_output(state, input_key)
    output_list_exclude_actual_output = [output for output in graph.output_alphabet if output != actual_output_key]

    random_not_exist_output_key = f'{random.choice(output_list_exclude_actual_output)}'
    return random_not_exist_output_key

def get_not_exist_output2(state, input, graph):
    alphabet = graph.get_alphabet()
    actual_output = graph.get_output(state, input)
    output_list_exclude_actual_output = [output for output in range(graph.output_counter) if output != actual_output]
    random_not_exist_output = random.choice(output_list_exclude_actual_output)
    not_found = True
    visited_output = []
    while not_found and len(visited_output) < len(output_list_exclude_actual_output):
        random_not_exist_output = random.choice([output for output in output_list_exclude_actual_output if output not in visited_output])
        visited_output.append(random_not_exist_output)
        reject_label = f'{input}/{random_not_exist_output}'
        reject_label2 = f'{input}/{random_not_exist_output}'
        if reject_label in alphabet or reject_label2 in alphabet:
            not_found = False

    match = re.search(r'\s*/\s*', reject_label)
    if match:
        output_start = match.end()
        random_not_exist_output = reject_label[output_start:]
    return random_not_exist_output

def long_enough():
    random_float = random.uniform(0, 1)
    return random_float == 0.7

def split_into_evaluation_and_training_lists(walks, evaluation_walks_size=30):
    Evaluation_pos_walks = []
    random_index_list = []
    evaluation_walks_size = int((evaluation_walks_size/100) * len(walks))
    for i in range(evaluation_walks_size):
        random_index = random.randint(0, len(walks) - 1)
        if random_index not in random_index_list:
            random_index_list.append(random_index)
            # add the evaluation traces
            Evaluation_pos_walks.append(walks[random_index])

    Training_pos_walks = []
    for i in range(len(walks) - 1):
        # remove the evaluation traces
        if i not in random_index_list:
            Training_pos_walks.append(walks[i])

    return Evaluation_pos_walks,Training_pos_walks

def generate_Training_positive_walks_sink_state_is_rejected(positive_walks_size, max_length, graph, map_from_any_state_to_sink_state):
    positive_walks = []

    while len(positive_walks) < positive_walks_size :
        walk = []
        current_state = graph.initial_state
        _continue = True
        while _continue:
            input = pick_random_input_to_accepted_state(graph, map_from_any_state_to_sink_state, current_state)
            transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input)
            walk.append(f'{transition.input_key}/{transition.output_key}')
            current_state = graph.get_target_state(current_state, input)
            input_to_sink_state = []
            _continue = toss_a_coin()
        if walk not in positive_walks:
            positive_walks.append(walk)
    return positive_walks

def pick_random_input_to_accepted_state(graph, map_from_any_state_to_sink_state, current_state):
    random_input = random.choice(
        [inp_key for inp_key in range(graph.input_counter) if
         inp_key not in map_from_any_state_to_sink_state[current_state.label]]
    )
    return f'{random_input}'
def toss_a_coin():
    random_float = random.uniform(0, 1)
    if random_float < 0.5:
        return False
    else:
        return True

def generate_prefixed_closed_negative_walks_sink_state_is_rejected(negative_walks_size, max_length, graph, map_from_any_state_to_sink_state):
    negative_walks = []
    while len(negative_walks) < negative_walks_size:
        walk = []
        current_state = graph.initial_state
        _continue = toss_a_coin()
        while _continue:
            input = pick_random_input_to_accepted_state(graph, map_from_any_state_to_sink_state, current_state)
            transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input)
            walk.append(f'{transition.input_key}/{transition.output_key}')
            current_state = graph.get_target_state(current_state, input)
            _continue = toss_a_coin()
        # generate the last transition that makes the walk negative. (add not exsitiing transition to the walk)
        found_rejected_transition = False
        visited_input = []
        while not found_rejected_transition:
            input = f'{random.choice(range(graph.input_counter))}'
            if input not in visited_input:
                visited_input.append(input)
                transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input)
                if transition.to_state.color == 'yellow':  # sink state
                    last_label = f'{transition.input_key}/{transition.output_key}'
                    found_rejected_transition = True
                else:
                    output = get_not_exist_output2(current_state, input, graph)
                    if output:
                        last_label = f'{input}/{output}'
                        found_rejected_transition = True
        walk.append(last_label)

        if walk not in negative_walks:
            negative_walks.append(walk)

    return negative_walks

def find_what_input_lead_to_sink_state(graph):
    inputs_to_sink_state = {}
    for state in graph.get_all_states():
        inputs_to_sink_state[state.label] = []
        out_transitions = graph.get_outgoing_transitions_for_state(state)
        for ot in out_transitions:
            if ot.to_state.color == 'yellow' or ot.to_state.type == 'rejected':
                inputs_to_sink_state[state.label].append(ot.input_key)
    return inputs_to_sink_state

def generate_pos_walks_with_limited_loops(walks_size, graph, map_from_any_state_to_sink_state):
    positive_walks =[]
    while len(positive_walks)< walks_size:
        walk = []
        current_state = graph.get_initial_state()
        _continue = True
        previous_transition_is_a_loop = False
        while _continue:
            input = pick_random_input_to_accepted_state(graph, map_from_any_state_to_sink_state, current_state)
            transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input)
            if not previous_transition_is_a_loop:
                walk.append(transition)
                _continue = toss_a_coin()
                if transition.to_state == current_state:
                    previous_transition_is_a_loop = True
                current_state = graph.get_target_state(current_state, input)
            elif transition.to_state != current_state:
                previous_transition_is_a_loop = False
                walk.append(transition)
                current_state = graph.get_target_state(current_state, input)
                _continue = toss_a_coin()
        if walk not in positive_walks:
            positive_walks.append(walk)
    return positive_walks

def generate_neg_walks_with_limited_loops(walks_size, graph, map_from_any_state_to_sink_state):
    negative_walks = []
    while len(negative_walks) < walks_size:
        walk = []
        current_state = graph.get_initial_state()
        _continue = True
        previous_transition_is_a_loop = False
        while _continue:
            input = pick_random_input_to_accepted_state(graph, map_from_any_state_to_sink_state, current_state)
            transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input)
            if not previous_transition_is_a_loop:
                walk.append(transition)
                _continue = toss_a_coin()
                if transition.to_state == current_state:
                    previous_transition_is_a_loop = True
                current_state = graph.get_target_state(current_state, input)
            elif transition.to_state != current_state:
                previous_transition_is_a_loop = False
                walk.append(transition)
                current_state = graph.get_target_state(current_state, input)
                _continue = toss_a_coin()
        # generate the last transition that makes the walk negative. (add not exsitiing transition to the walk)
        found_rejected_transition = False
        visited_input = []
        last_transition = Transition(from_state=current_state, to_state=None, label='')
        while not found_rejected_transition:
            input = random.choice(graph.input_alphabet)
            if input not in visited_input:
                visited_input.append(input)
                transition = graph.get_outgoing_transitions_for_state_with_input(current_state, input)
                if transition.to_state.color == 'yellow':  # sink state
                    last_transition.label = transition.label
                    last_transition.to_state = transition.to_state
                    found_rejected_transition = True
                else:
                    output = get_not_exist_output2(current_state, input, graph)
                    if output:
                        last_transition.label = input + ' / ' + output
                        found_rejected_transition = True
        walk.append(last_transition)
        if walk not in negative_walks:
            negative_walks.append(walk)
    return negative_walks

if __name__ == '__main__':
    # Create the state objects
    state0 = State(0)
    state1 = State(1)
    state2 = State(2)

    # Create the graph representation
    graph = {
        state0: {
            state0: [Transition(state0, state0, "b / 2")],
            state1: [Transition(state0, state1, "a / 1")]
        },
        state1: {
            state0: [Transition(state1, state0, "a / 1")],
            state2: [Transition(state1, state2, "b / 1")]
        },
        state2: {
            state1: [Transition(state2, state1, "b / 1")],
            state2: [Transition(state2, state2, "a / 2")]
        }
    }

    # Create the graph object
    G = Graph()
    G.graph = graph
    G.set_initial_state(state0)
    G.set_input_alphabet(['a', 'b'])
    G.set_output_alphabet(['1', '2'])

    # positive_walks = generate_Training_positive_walks(5, 5, G)
    # for walk in positive_walks:
    #     print(walk)
    # print('=======================')
    # positive_walks = genetare_transition_cover_walks(G, 5, 5)
    # for walk in positive_walks:
    #     print(walk)