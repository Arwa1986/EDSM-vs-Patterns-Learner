from DFASAT5.variables_definer5 import set_variables
from DFASAT5.formula_builder5 import build_formula
from DFASAT5.visualizer5 import get_model, dict_to_graph
from Utilities.write_clear_file import write_to_file_in_new_line, clear_file
import subprocess

def run_dfasat(graph, exploration_map, system_name):
    model_graph_obj = None
    print("Running DFASAT...")
    red_states = graph.get_red_states()
    num_of_colors = get_number_of_colors(red_states)
    number_of_states = len(graph.get_all_states())
    sat_result = "UNSAT"
    while sat_result == "UNSAT" and num_of_colors <= number_of_states:
        print(f"Number of colors: {num_of_colors}")
        print(f"Number of states in the partial model: {number_of_states}")
        formula_file_path = f'{system_name}_dfasat_formula.txt'
        clear_file(formula_file_path)

        variables_map = set_variables(num_of_colors, graph)
        clear_file(f'{system_name}_dfasat_variables.txt')
        for var_name, var_value in variables_map.items():
           write_to_file_in_new_line(f'{system_name}_dfasat_variables.txt', f"{var_name}: {var_value}")
        print("Set Variables: finished")
        print("building formula...")
        clauses_size = build_formula(num_of_colors, graph, formula_file_path, exploration_map, variables_map)

        print('Running minisat...')
        sat_result = run_minisat(formula_file_path, system_name, len(variables_map), clauses_size)

        if sat_result == "UNSAT":
            print ("UNSAT")
            num_of_colors += 1
        elif sat_result == "Unknown output format":
            print("Unknown output format")
            break
        else:
            model_dict = get_model(sat_result, variables_map, graph.get_initial_state())
            model_graph_obj = dict_to_graph(model_dict, graph)#, sat_result
            sat_result = "SAT"

    return model_graph_obj


def run_minisat(input_cnf, system_name, variables_size, clauses_size):
    output_file = f'{system_name}_SAT_result.txt'
    write_to_file_in_new_line(input_cnf, 'p cnf ' + str(variables_size) + ' ' + str(clauses_size))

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

def get_number_of_colors(red_states):
    number_of_colors = 0
    for state in red_states:
        if state.type == 'accepted':
            number_of_colors +=1
    # add a color for the rejected state
    number_of_colors += 1  # for the rejected state
    return number_of_colors