from Apps.RandomWalksGenerator import find_what_input_lead_to_sink_state, \
    generate_Training_positive_walks_sink_state_is_rejected, \
    generate_prefixed_closed_negative_walks_sink_state_is_rejected
from Experiment_1.retrive_traces import retrieve_traces
from Form_Converters.GraphObj_DotFile_converter import dot_to_Graph, graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Sicco_EDSM.Sicco_EDSM import SiccoLearner
from Sicco_EDSM.sicco_dfasat import run_dfasat
from Utilities.Tree import Tree
from Utilities.write_clear_file import clear_file, write_to_file_in_new_line

def to_sting_sperated_by_comma(walk):
    walk_str = ''
    for i in range(len(walk)):
        label = walk[i]
        walk_str += label
        if i != len(walk) - 1:
            walk_str += ', '
    return walk_str

if __name__ == "__main__":
    file_name = 'TextEditor'
    ref_graph = dot_to_Graph(f'{file_name}.dot')
    map_from_any_state_to_sink_state = find_what_input_lead_to_sink_state(ref_graph)


    # generate random
    file_path_for_traces = f'Traces/{file_name}_Traces.txt'
    # clear files:
    clear_file(file_path_for_traces)
    _pos_walks = generate_Training_positive_walks_sink_state_is_rejected(6, 6, ref_graph,
                                                                         map_from_any_state_to_sink_state)
    print(f'positive walks: finished')
    _neg_walks = generate_prefixed_closed_negative_walks_sink_state_is_rejected(4, 6, ref_graph,
                                                                                map_from_any_state_to_sink_state)
    print(f'negative walks: finished')

    write_to_file_in_new_line(file_path_for_traces, '__________Learning_Positive Traces_________')
    for walk in _pos_walks:
        walk_str = to_sting_sperated_by_comma(walk)
        write_to_file_in_new_line(file_path_for_traces, walk_str)

    write_to_file_in_new_line(file_path_for_traces, '__________Learning_Negative Traces_________')
    for walk in _neg_walks:
        walk_str = to_sting_sperated_by_comma(walk)
        write_to_file_in_new_line(file_path_for_traces, walk_str)

    # _pos_walks, _neg_walks, Evaluation_pos_walks, Evaluation_neg_walks = retrieve_traces(f'Traces/{file_name}_Traces.txt')
    # print('Retrieve Traces: finished')

    _apta = Tree()
    _apta.build_labeled_tree(ref_graph, _pos_walks, _neg_walks)
    graph_to_dot(_apta.G, f"Learned_automata/{file_name}_APTA.dot")
    dot_to_png(f"Learned_automata/{file_name}_APTA.dot", f"Learned_automata/{file_name}_APTA.png")
    print('build APTA: finished')

    file_name_tracker = f'Learned_automata/{file_name}_classical_EDSM_Learner_tracker.txt'
    clear_file(file_name_tracker)

    sicco_edsm = SiccoLearner(_apta)
    sicco_edsm.setup(file_name_tracker)
    sicco_edsm.run_Sicco_learner()
    sicco_edsm.mergre_rejected_states()

    graph_to_dot(sicco_edsm.pta.G, f"Learned_automata/{file_name}_classical_edsm.dot")
    dot_to_png(f"Learned_automata/{file_name}_classical_edsm.dot", f"Learned_automata/{file_name}_classical_edsm.png")

    final_model = run_dfasat(sicco_edsm.pta.G, f'DFASAT/{file_name}')
    graph_to_dot(final_model, f"Learned_automata/{file_name}_dfasat.dot")
    dot_to_png(f"Learned_automata/{file_name}_dfasat.dot", f"Learned_automata/{file_name}_dfasat.png")
    # sicco_edsm.pta.G = final_model