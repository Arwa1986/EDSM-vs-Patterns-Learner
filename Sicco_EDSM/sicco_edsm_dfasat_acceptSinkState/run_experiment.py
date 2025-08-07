import os
import csv
from copy import deepcopy

from Apps.RandomWalksGenerator import generate_positive_walks, generate_prefixed_closed_negative_walks, \
    split_into_evaluation_and_training_lists
from Experiment_1.retrive_traces import retrieve_traces
from Sicco_EDSM.sicco_dfasat import run_dfasat
# from Experiment_1.retrive_traces import retrieve_traces
from Form_Converters.GraphObj_DotFile_converter import dot_to_Graph, graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Sicco_EDSM.Sicco_EDSM import SiccoLearner
from Utilities.Tree import Tree
from Utilities.evaluation import Evaluation
from Utilities.write_clear_file import write_to_file_in_new_line, clear_file


def run_sicco_EDSM(_apta, file_name):
    file_name_tracker = f'Learned_automata/{file_name}_classical_EDSM_Learner_tracker.txt'
    clear_file(file_name_tracker)

    sicco_edsm = SiccoLearner(_apta)
    sicco_edsm.setup(file_name_tracker)
    sicco_edsm.mergre_rejected_states()
    sicco_edsm.run_Sicco_learner()


    graph_to_dot(sicco_edsm.pta.G, f"Learned_automata/{file_name}_classical_edsm.dot")
    dot_to_png(f"Learned_automata/{file_name}_classical_edsm.dot", f"Learned_automata/{file_name}_classical_edsm.png")

    return sicco_edsm

def evaluate_save_learned_automata(_edsm, system_name, Evaluation_pos_walks, Evaluation_neg_walks, edsm_size, original_size):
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
                             'precision', 'recall', 'specificity', 'F_measure', 'Accuracy', 'BCR', 'APTA_size','EDSM_size','correct_merges', 'incorrect_merges','DFASAT_size', 'original_size', 'alpabet'])
        # Write the evaluation data
        writer.writerow([system_name, true_positive, true_negative, false_positive, false_negative,
                         precision, recall, specificity, F_measure, Accuracy, BCR, _edsm.sizeof_actual_system, edsm_size, _edsm.correct_merge_counter, _edsm.incorrect_merge_counter, len(_edsm.pta.G.get_all_states()), original_size, len(_edsm.pta.G.get_alphabet()),])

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

    # map_from_any_state_to_sink_state = find_what_input_lead_to_sink_state(ref_graph)
    # generate random walks
    _pos_walks = generate_positive_walks(400, 6, ref_graph)
    print(f'positive walks: finished')
    _neg_walks = generate_prefixed_closed_negative_walks(600, 6, ref_graph)
    print(f'negative walks: finished')
    # split the positive traces into training and evaluation traces
    Training_pos_walks, Evaluation_pos_walks = split_into_evaluation_and_training_lists(_pos_walks, 30)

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
            print(f'dot to graph: finished')
            print(f'alphabet size: {len(ref_graph.get_alphabet())}')
            ref_automata_size = len(ref_graph.get_all_states())
            # 2- generate random walks
            # Training_pos_walks, Training_neg_walks, Evaluation_pos_walks, Evaluation_neg_walks = generate_save_tracces(file_name, ref_graph)
            # print('generate random walks: finished')
            Training_pos_walks, Training_neg_walks, Evaluation_pos_walks, Evaluation_neg_walks = retrieve_traces(f'Traces/{file_name}_Traces.txt')
            print('Retrieve Traces: finished')
            # 3- build PTA
            _apta = Tree()
            _apta.build_labeled_tree(ref_graph, Training_pos_walks, Training_neg_walks)
            graph_to_dot(_apta.G, f"Learned_automata/{file_name}_APTA.dot")
            dot_to_png(f"Learned_automata/{file_name}_APTA.dot", f"Learned_automata/{file_name}_APTA.png")
            print('build APTA: finished')

            _apta1 = deepcopy(_apta)
            # _apta2 = deepcopy(_apta)

            sicco_edsm = run_sicco_EDSM(_apta1, file_name)
            edsm_size = len(sicco_edsm.pta.G.get_all_states())

            final_model = run_dfasat(sicco_edsm.pta.G, f'DFASAT/{file_name}')
            graph_to_dot(final_model, f"Learned_automata/{file_name}_dfasat.dot")
            dot_to_png(f"Learned_automata/{file_name}_dfasat.dot", f"Learned_automata/{file_name}_dfasat.png")
            sicco_edsm.pta.G = final_model


            evaluate_save_learned_automata(sicco_edsm, file_name + '_classical', Evaluation_pos_walks, Evaluation_neg_walks, edsm_size, ref_automata_size)
            print('run classical EDSM: finished')


            # biased_edsm = run_pattern_EDSM(_apta2, ref_graph, file_name)
            # # evaluate_save_learned_automata(biased_edsm, file_name+'_biased', Evaluation_pos_walks, Evaluation_neg_walks)
            # print('run biased EDSM: finished')