import os
import csv
from copy import deepcopy

from Apps.RandomWalksGenerator import generate_Training_positive_walks_sink_state_is_rejected, \
    generate_prefixed_closed_negative_walks_sink_state_is_rejected, split_into_evaluation_and_training_lists, \
    find_what_input_lead_to_sink_state
from DFASAT5.dfasat5 import run_dfasat
from Experiment_1.retrive_traces import retrieve_traces
from Form_Converters.GraphObj_DotFile_converter import dot_to_Graph, graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Patterns.pattern_from_traces.Explore_PTA import explor_whatis_whatisnot_next, save_Exploration_map_to_file, \
    refine_exploration_map, hard_vs_soft_patterns
from Utilities.Tree import Tree
from Utilities.Learner import Learner
from Utilities.evaluation import Evaluation
from Utilities.write_clear_file import write_to_file_in_new_line, clear_file


def run_classical_EDSM(_apta, file_name):
    file_name_tracker = f'Learned_automata/{file_name}_classical_EDSM_Learner_tracker.txt'
    clear_file(file_name_tracker)

    classical_edsm = Learner(_apta)
    classical_edsm.setup(file_name_tracker, '')
    classical_edsm.run_EDSM_learner()
    classical_edsm.mergre_rejected_states()

    graph_to_dot(classical_edsm.pta.G, f"Learned_automata/{file_name}_classical_edsm.dot")
    dot_to_png(f"Learned_automata/{file_name}_classical_edsm.dot", f"Learned_automata/{file_name}_classical_edsm.png")

    return classical_edsm

def run_pattern_EDSM(_apta, ref_graph, file_name):
    # Explore the PTA
    Exploration_map = explor_whatis_whatisnot_next(_apta, _apta.G.get_alphabet())
    save_Exploration_map_to_file(Exploration_map, f'Traces/{file_name}_exploration_map.txt')
    file_name_tracker = f'Learned_automata/{file_name}_biased_EDSM_Learner_tracker.txt'
    clear_file(file_name_tracker)

    # run EDSM learner
    biased_edsm = Learner(_apta)
    biased_edsm.setup('', file_name_tracker)
    biased_edsm.exploration_map = Exploration_map
    hard_patterns, soft_patterns = hard_vs_soft_patterns(Exploration_map)
    save_Exploration_map_to_file(hard_patterns, f'Traces/{file_name}_hard_map.txt')
    save_Exploration_map_to_file(soft_patterns, f'Traces/{file_name}_soft_map.txt')

    # biased_edsm.run_EDSM_with_pattern_learner(hard_patterns, soft_patterns)
    biased_edsm.mergre_rejected_states()
    # graph_to_dot(biased_edsm.pta.G, f"Learned_automata/{file_name}_baised_edsm.dot")
    # dot_to_png(f"Learned_automata/{file_name}_baised_edsm.dot", f"Learned_automata/{file_name}_baised_edsm.png")
    # biased_edsm.sizeof_actual_system = len(biased_edsm.pta.G.get_all_states())

    # if Biased-EDSM made mistakes, refine the exploration map
    # refined_map = refine_exploration_map(biased_edsm.pta.G, biased_edsm.exploration_map)
    # run DFASAT_Patterns for mealy-machine
    final_model = run_dfasat(biased_edsm.pta.G, hard_patterns, f'DFASAT/{file_name}')
    graph_to_dot(final_model, f"Learned_automata/{file_name}_dfasat.dot")
    dot_to_png(f"Learned_automata/{file_name}_dfasat.dot", f"Learned_automata/{file_name}_dfasat.png")
    biased_edsm.pta.G = final_model
    return biased_edsm


def evaluate_save_learned_automata(_edsm, system_name, Evaluation_pos_walks, Evaluation_neg_walks):
    # evaluate the learned automata
    e = Evaluation(_edsm, Evaluation_pos_walks, Evaluation_neg_walks)
    true_positive, true_negative, false_positive, false_negative, precision, recall, specificity, F_measure, Accuracy, BCR = e.evaluate()

    # Write the evaluation results to a CSV file
    csv_file = 'evaluation_results.csv'
    file_exists = os.path.isfile(csv_file)

    with open(csv_file, mode='a', newline='') as file:
        writer = csv.writer(file)
        if not file_exists:
            # Write the header if the file does not exist
            writer.writerow(['system_name','true_positive', 'true_negative', 'false_positive', 'false_negative',
                             'precision', 'recall', 'specificity', 'F_measure', 'Accuracy', 'BCR', 'actual_size','size_after_learning','correct_merges', 'incorrect_merges'])
        # Write the evaluation data
        writer.writerow([system_name, true_positive, true_negative, false_positive, false_negative,
                         precision, recall, specificity, F_measure, Accuracy, BCR, _edsm.sizeof_actual_system, len(_edsm.pta.G.get_all_states()), _edsm.correct_merge_counter, _edsm.incorrect_merge_counter])

def to_sting_sperated_by_comma(walk):
    walk_str = ''
    for i in range(len(walk)):
        label = walk[i]
        walk_str += label
        if i != len(walk) - 1:
            walk_str += ', '
    return walk_str

def generate_save_tracces(file_name, ref_graph):
    file_path_for_traces = f'Traces/{file_name}_Traces.txt'
    # clear files:
    clear_file(file_path_for_traces)

    map_from_any_state_to_sink_state = find_what_input_lead_to_sink_state(ref_graph)
    # generate random walks
    _pos_walks = generate_Training_positive_walks_sink_state_is_rejected(10, 6, ref_graph, map_from_any_state_to_sink_state)
    print(f'positive walks: finished')
    _neg_walks = generate_prefixed_closed_negative_walks_sink_state_is_rejected(10, 6, ref_graph, map_from_any_state_to_sink_state)
    print(f'negative walks: finished')
    # split the positive traces into training and evaluation traces
    Evaluation_pos_walks, Training_pos_walks = split_into_evaluation_and_training_lists(_pos_walks, 30)

    write_to_file_in_new_line(file_path_for_traces, '__________Learning_Positive Traces_________')
    for walk in Training_pos_walks:
        walk_str = to_sting_sperated_by_comma(walk)
        write_to_file_in_new_line(file_path_for_traces, walk_str)

    Evaluation_neg_walks, Training_neg_walks = split_into_evaluation_and_training_lists(_neg_walks, 10)
    write_to_file_in_new_line(file_path_for_traces, '__________Learning_Negative Traces_________')
    for walk in Training_neg_walks:
        walk_str = to_sting_sperated_by_comma(walk)
        write_to_file_in_new_line(file_path_for_traces, walk_str)

    write_to_file_in_new_line(file_path_for_traces, '__________EVALUATION_Positive Traces_________')
    for walk in Evaluation_pos_walks:
        walk_str = to_sting_sperated_by_comma(walk)
        write_to_file_in_new_line(file_path_for_traces, walk_str)
    write_to_file_in_new_line(file_path_for_traces, '__________EVALUATION_Negative Traces_________')
    for walk in Evaluation_neg_walks:
        walk_str = to_sting_sperated_by_comma(walk)
        write_to_file_in_new_line(file_path_for_traces, walk_str)

    return Training_pos_walks, Training_neg_walks, Evaluation_pos_walks, Evaluation_neg_walks


if __name__ == '__main__':
    # Directory containing the files
    directory = 'Ref_automata_with_sink_state'

    # Retrieve and print file names
    for file_name in os.listdir(directory):
        if os.path.isfile(os.path.join(directory, file_name)):
            ## 1- dot to Dictionary
            file_name = os.path.splitext(file_name)[0]
            print(f'==========START:{file_name}=========')

            ref_graph = dot_to_Graph(f'{directory}/{file_name}.dot')
            graph_to_dot(ref_graph, f"refined_ref_automata/{file_name}_withKeys.dot")
            dot_to_png(f"refined_ref_automata/{file_name}_withKeys.dot", f"Ref_automata_with_sink_state/{file_name}_withKeys.png")
            print(f'dot to graph: finished')
            write_to_file_in_new_line(f'refined_ref_automata/{file_name}_input_map.txt', ref_graph.map_to_string(ref_graph.input_map))
            write_to_file_in_new_line( f'refined_ref_automata/{file_name}_output_map.txt', ref_graph.map_to_string(ref_graph.output_map))
            print(f'alphabet size: {len(ref_graph.get_alphabet())}')

            # 2- generate random walks
            Training_pos_walks, Training_neg_walks, Evaluation_pos_walks, Evaluation_neg_walks = generate_save_tracces(file_name, ref_graph)
            print('generate random walks: finished')
            # Training_pos_walks, Training_neg_walks, Evaluation_pos_walks, Evaluation_neg_walks = retrieve_traces(f'Traces/{file_name}_Traces.txt')
            # print('Retrieve Traces: finished')
            # 3- build PTA
            _apta = Tree()
            _apta.build_labeled_tree(ref_graph, Training_pos_walks, Training_neg_walks)
            graph_to_dot(_apta.G, f"Learned_automata/{file_name}_APTA2.dot")
            dot_to_png(f"Learned_automata/{file_name}_APTA2.dot", f"Learned_automata/{file_name}_APTA2.png")
            print('build APTA: finished')

            _apta1 = deepcopy(_apta)
            # _apta2 = deepcopy(_apta)

            classical_edsm = run_classical_EDSM(_apta1, file_name)
            # evaluate_save_learned_automata(classical_edsm, file_name+'_classical', Evaluation_pos_walks, Evaluation_neg_walks)
            print('run classical EDSM: finished')

            # biased_edsm = run_pattern_EDSM(_apta2, ref_graph, file_name)
            # evaluate_save_learned_automata(biased_edsm, file_name+'_biased', Evaluation_pos_walks, Evaluation_neg_walks)
            # print('run biased EDSM: finished')