from Apps.RandomWalksGenerator import generate_Training_positive_walks_sink_state_is_rejected, \
      generate_prefixed_closed_negative_walks_sink_state_is_rejected, split_into_evaluation_and_training_lists, \
      find_what_input_lead_to_sink_state
from Form_Converters.GraphObj_DotFile_converter import dot_to_Graph, graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Patterns.pattern_from_traces.Explore_PTA import explor_whatis_whatisnot_next, save_Exploration_map_to_file
from Utilities.APTA import Tree
# from State import State
# from Form_Converters.Dictionary_Networkx_Converter import networkx_to_dictionary
# from Form_Converters.DotFile_Networks_converter import dot_to_multidigraph
from Utilities.Learner import Learner
from Utilities.PTA import PTA
from Utilities.evaluation import Evaluation
from Utilities.write_clear_file import write_to_file_in_new_line, clear_file

# clear files:
clear_file('EDSM_Learner_Traces')
clear_file('EDSM_Learner_tracker.txt')

## 1- dot to Dictionary
ref_graph = dot_to_Graph('coffeemachine.dot')

# 3- generate random walks
_map = find_what_input_lead_to_sink_state(ref_graph)
_pos_walks = generate_Training_positive_walks_sink_state_is_rejected(5, 6, ref_graph, _map)
_neg_walks = generate_prefixed_closed_negative_walks_sink_state_is_rejected(5, 6, ref_graph, _map)
# split the positive traces into training and evaluation traces
Evaluation_CM_pos_walks, Training_CM_pos_walks= split_into_evaluation_and_training_lists(_pos_walks, 1)

write_to_file_in_new_line('EDSM_Learner_Traces', '__________Learning______________')
write_to_file_in_new_line('EDSM_Learner_Traces', '__________Positive Traces_________')
for walk in Training_CM_pos_walks:
      walk_str = ''
      for label in walk:
            walk_str+=label
            walk_str+=', '
      write_to_file_in_new_line('EDSM_Learner_Traces', walk_str)

Evaluation_CM_neg_walks, Training_CM_neg_walks= split_into_evaluation_and_training_lists(_neg_walks, 0)
write_to_file_in_new_line('EDSM_Learner_Traces', '__________Negative Traces_________')
for walk in Training_CM_neg_walks:
      walk_str = ''
      for label in walk:
            walk_str+=label
            walk_str+=', '
      write_to_file_in_new_line('EDSM_Learner_Traces', walk_str)
# 4- build PTA
_apta = Tree()
_apta.build_labeled_tree(ref_graph, Training_CM_pos_walks, Training_CM_neg_walks)
 # draw the PTA
graph_to_dot(_apta.G, "apta.dot")
dot_to_png("apta.dot", "apta.png")
# Explore the PTA
Exploration_map = explor_whatis_whatisnot_next(_apta, ref_graph.get_alphabet())

# run EDSM learner
_edsm = Learner(_apta)
_edsm.setup('EDSM_Learner_tracker.txt', 'EDSM_PAT_Learner_tracker.txt')
_edsm.exploration_map = Exploration_map

save_Exploration_map_to_file(Exploration_map, 'EDSM_Learner_Exploration_map.txt')

# print('-------PTA--------')
# coffeMachine_edsm.pta.G.print_graph()
_edsm.run_EDSM_with_pattern_learner([])

graph_to_dot(_edsm.pta.G, "edsm.dot")
dot_to_png("edsm.dot", "edsm.png")

# evaluate the learned automata
write_to_file_in_new_line('EDSM_Learner_Traces', '__________EVALUATION______________')
write_to_file_in_new_line('EDSM_Learner_Traces', '__________Positive Traces_________')
for walk in Evaluation_CM_pos_walks:
      walk_str = ''
      for label in walk:
            walk_str += label
            walk_str += ', '
      write_to_file_in_new_line('EDSM_Learner_Traces', walk_str)
write_to_file_in_new_line('EDSM_Learner_Traces', '__________Negative Traces_________')
for walk in Evaluation_CM_neg_walks:
      walk_str = ''
      for label in walk:
            walk_str += label
            walk_str += ', '
      write_to_file_in_new_line('EDSM_Learner_Traces', walk_str)

e = Evaluation(_edsm, Evaluation_CM_pos_walks, Evaluation_CM_neg_walks)
true_positive, true_negative, false_positive, false_negative, precision, recall, specificity, F_measure, Accuracy, BCR = e.evaluate()
print(f'true_positive = {true_positive}\n'
      f'true_negative = {true_negative}\n'
      f'false_positive = {false_positive}\n'
      f'false_negative = {false_negative}\n'
      # f'precision = {precision}\n'
      # f'recall = {recall}\n'
      # f'specificity = {specificity}\n'
      # f'F_measure = {F_measure}\n'
      # f'Accuracy = {Accuracy}\n'
      f'BCR = {BCR}\n'
      f'number of states = {len(_edsm.pta.G.get_all_states())}\n')