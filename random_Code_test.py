from Form_Converters.GraphObj_DotFile_converter import graph_to_dot
from Form_Converters.dot_to_png import dot_to_png
from Utilities.APTA import APTA

apta = APTA()
apta.add_pos_trace(['a/1', 'a/2', 'b/1', 'b/1'])
apta.add_neg_trace(['a/1', 'a/1', 'b/1'])
apta.G.print_graph()

graph_to_dot(apta.G, filename="test_output.dot")
dot_to_png('test_output.dot', 'test_output.png')