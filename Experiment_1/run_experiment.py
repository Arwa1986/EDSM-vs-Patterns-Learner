import os
import csv
from copy import deepcopy

from Apps.RandomWalksGenerator import generate_Training_positive_walks_sink_state_is_rejected, \
    generate_prefixed_closed_negative_walks_sink_state_is_rejected, split_into_evaluation_and_training_lists, \
    find_what_input_lead_to_sink_state
from Form_Converters.GraphObj_DotFile_converter import dot_to_Graph, graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Patterns.pattern_from_traces.Explore_PTA import explor_whatis_whatisnot_next, save_Exploration_map_to_file
from Utilities.APTA import APTA
from Utilities.Learner import Learner
from Utilities.evaluation import Evaluation
from Utilities.write_clear_file import write_to_file_in_new_line, clear_file


def run_classical_EDSM(_apta, file_name):
    file_name_tracker = f'Learned_automata/{file_name}_classical_EDSM_Learner_tracker.txt'
    clear_file(file_name_tracker)

    classical_edsm = Learner(_apta)
    classical_edsm.setup(file_name_tracker, '')
    classical_edsm.run_EDSM_learner()

    graph_to_dot(classical_edsm.pta.G, f"Learned_automata/{file_name}_classical_edsm.dot")
    dot_to_png(f"Learned_automata/{file_name}_classical_edsm.dot", f"Learned_automata/{file_name}_classical_edsm.png")

    return classical_edsm

def run_pattern_EDSM(_apta, ref_graph, file_name):
    # Explore the PTA
    Exploration_map = explor_whatis_whatisnot_next(_apta, ref_graph.get_alphabet())
    save_Exploration_map_to_file(Exploration_map, f'Traces/{file_name}_exploration_map.txt')
    file_name_tracker = f'Learned_automata/{file_name}_biased_EDSM_Learner_tracker.txt'
    clear_file(file_name_tracker)

    # run EDSM learner
    baised_edsm = Learner(_apta)
    baised_edsm.setup('', file_name_tracker)
    baised_edsm.exploration_map = Exploration_map

    baised_edsm.run_EDSM_with_pattern_learner([])

    graph_to_dot(baised_edsm.pta.G, f"Learned_automata/{file_name}_baised_edsm.dot")
    dot_to_png(f"Learned_automata/{file_name}_baised_edsm.dot", f"Learned_automata/{file_name}_baised_edsm.png")

    return baised_edsm


def evaluate_save_learned_automata(_edsm, system_name, Evaluation_pos_walks, Evaluation_neg_walks):
    # evaluate the learned automata
    write_to_file_in_new_line('EDSM_Learner_Traces', '__________EVALUATION______________')
    write_to_file_in_new_line('EDSM_Learner_Traces', '__________Positive Traces_________')
    for walk in Evaluation_pos_walks:
        walk_str = ''
        for label in walk:
            walk_str += label
            walk_str += ', '
        write_to_file_in_new_line('EDSM_Learner_Traces', walk_str)
    write_to_file_in_new_line('EDSM_Learner_Traces', '__________Negative Traces_________')
    for walk in Evaluation_neg_walks:
        walk_str = ''
        for label in walk:
            walk_str += label
            walk_str += ', '
        write_to_file_in_new_line('EDSM_Learner_Traces', walk_str)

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
                         precision, recall, specificity, F_measure, Accuracy, BCR, _edsm.sizeof_actual_system, _edsm.pta.G.get_all_states(), _edsm.correct_merge_counter, _edsm.incorrect_merge_counter])


def generate_save_tracces(file_name, ref_graph):
    file_path_for_traces = f'Traces/{file_name}_EDSM_Learner_Traces.txt'
    # clear files:
    clear_file(file_path_for_traces)

    map_from_any_state_to_sink_state = find_what_input_lead_to_sink_state(ref_graph)
    # generate random walks
    _pos_walks = generate_Training_positive_walks_sink_state_is_rejected(100, 6, ref_graph, map_from_any_state_to_sink_state)
    print(f'positive walks: finished')
    _neg_walks = generate_prefixed_closed_negative_walks_sink_state_is_rejected(40, 6, ref_graph, map_from_any_state_to_sink_state)
    print(f'negative walks: finished')
    # split the positive traces into training and evaluation traces
    Evaluation_pos_walks, Training_pos_walks = split_into_evaluation_and_training_lists(_pos_walks, 30)

    write_to_file_in_new_line(file_path_for_traces, '__________Learning______________')
    write_to_file_in_new_line(file_path_for_traces, '__________Positive Traces_________')
    for walk in Training_pos_walks:
        walk_str = ''
        for label in walk:
            walk_str += label
            walk_str += ', '
        write_to_file_in_new_line(file_path_for_traces, walk_str)

    Evaluation_neg_walks, Training_neg_walks = split_into_evaluation_and_training_lists(_neg_walks, 10)
    write_to_file_in_new_line(file_path_for_traces, '__________Negative Traces_________')
    for walk in Training_neg_walks:
        walk_str = ''
        for label in walk:
            walk_str += label
            walk_str += ', '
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
            print(f'dot to graph: finished')

            # 2- generate random walks
            Training_pos_walks, Training_neg_walks, Evaluation_pos_walks, Evaluation_neg_walks = generate_save_tracces(file_name, ref_graph)
            print('generate random walks: finished')

            # 3- build PTA
            _apta = APTA()
            _apta.build_labeled_pta(ref_graph, Training_pos_walks, Training_neg_walks)
            print('build APTA: finished')

            _apta1 = deepcopy(_apta)
            _apta2 = deepcopy(_apta)

            classical_edsm = run_classical_EDSM(_apta1, file_name)
            evaluate_save_learned_automata(classical_edsm, file_name, Evaluation_pos_walks, Evaluation_neg_walks)
            print('run classical EDSM: finished')

            biased_edsm = run_pattern_EDSM(_apta2, ref_graph, file_name)
            evaluate_save_learned_automata(biased_edsm, file_name, Evaluation_pos_walks, Evaluation_neg_walks)
            print('run biased EDSM: finished')