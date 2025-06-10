from DFASAT2.DFASAT_Variables2 import Z, Y, W, X
from Graph import Graph
from State import State
from Transition import Transition


def get_model(sat_solution, variables_map, initial_state_in_partial_model, number_of_colors):
    graph_dict = {}
    accepted_rejected_map = {}
    transition_map_temp = {}
    initial_state_color_id = None
    for var_index, variable in variables_map.items():
        if isinstance(variable, X) and variable.state_label == initial_state_in_partial_model.label and sat_solution[var_index-1]>0:
            initial_state_color_id = variable.color_id
        # elif isinstance(variable, Z):
        #     if sat_solution[var_index - 1] > 0:  #
        #         if variable.color_id not in accepted_rejected_map.keys():
        #             accepted_rejected_map[variable.color_id] = State(label=variable.color_id, type='accepted')
        #         else:
        #             accepted_rejected_map[variable.color_id].type='accepted'
        #     else:
        #         if variable.color_id not in accepted_rejected_map.keys():
        #             accepted_rejected_map[variable.color_id] = State(label=variable.color_id, type='rejected')
        #         else:
        #             accepted_rejected_map[variable.color_id].type='rejected'
        elif isinstance(variable, Y) and sat_solution[var_index-1] > 0:
            parent_color_id = variable.parent_color_id
            child_color_id = variable.child_color_id
            input = variable.input
            if (parent_color_id, input) not in transition_map_temp:
                transition_map_temp[(parent_color_id, input)] = {"output" :None, "child_color_id": child_color_id}
            else:
                transition_map_temp[(parent_color_id, input)]["child_color_id"] = child_color_id
        elif isinstance(variable, W) and sat_solution[var_index-1] > 0:
            parent_color_id = variable.color_id
            output = variable.output
            input = variable.input
            if (parent_color_id, input) not in transition_map_temp:
                transition_map_temp[(parent_color_id, input)] = {"output" :output, "child_color_id": None}
            else:
                transition_map_temp[(parent_color_id, input)]["output"] = output

    # Create the graph_dict
    # for k,state in accepted_rejected_map.items():
    #     if state.label == initial_state_color_id:
    #         state.isInitial = True
    #     graph_dict[state] = {}
    for color_id in range(number_of_colors):
        state = State(label=color_id, type='accepted')
        if color_id == initial_state_color_id:
            state.isInitial = True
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

def dict_to_graph(model_dict, graph):#, sat_result, variables_map
    new_graph_obj = Graph()
    new_graph_obj.set_input_alphabet(graph.get_input_alphabet())
    new_graph_obj.set_output_alphabet(graph.get_output_alphabet())
    new_graph_obj.set_alphabet(graph.get_alphabet())
    new_graph_obj.graph = model_dict
    # set the initial state
    for state in model_dict.keys():
        if state.isInitial:
            new_graph_obj.set_initial_state(state)
            break
    new_graph_obj.print_graph()

    return new_graph_obj