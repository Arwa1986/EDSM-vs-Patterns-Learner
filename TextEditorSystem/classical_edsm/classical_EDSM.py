from Apps.RandomWalksGenerator import generate_Training_positive_walks_sink_state_is_rejected, \
    find_what_input_lead_to_sink_state, generate_prefixed_closed_negative_walks_sink_state_is_rejected
from Form_Converters.GraphObj_DotFile_converter import dot_to_Graph, graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Utilities.APTA import Tree
from Utilities.Learner import Learner

ref_graph = dot_to_Graph(f'TextEditor.dot')
print(f'dot to graph: finished')
map_from_any_state_to_sink_state = find_what_input_lead_to_sink_state(ref_graph)

pos_traces = generate_Training_positive_walks_sink_state_is_rejected(10, 6, ref_graph, map_from_any_state_to_sink_state)
print('Positive traces generated:')
for t in pos_traces:
    print(t)

neg_walks = generate_prefixed_closed_negative_walks_sink_state_is_rejected(10, 6, ref_graph, map_from_any_state_to_sink_state)
print('Negative traces generated:')
for t in neg_walks:
    print(t)


_apta = Tree()
_apta.build_labeled_tree(ref_graph, pos_traces, neg_walks)

graph_to_dot(_apta.G, f"deterministic_APTA.dot")
dot_to_png(f"deterministic_APTA.dot", f"deterministic_APTA.png")

_classical_EDSM = Learner(_apta)
_classical_EDSM.setup('classical_edsm.txt', '')

_classical_EDSM.run_EDSM_learner()
graph_to_dot(_classical_EDSM.pta.G, f"deterministic_EDSM.dot")
dot_to_png(f"deterministic_EDSM.dot", f"deterministic_EDSM.png")