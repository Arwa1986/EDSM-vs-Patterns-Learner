import unittest
import os
from Form_Converters.GraphObj_DotFile_converter import dot_to_Graph, graph_to_dot
from Graph import Graph
from State import State
from Transition import Transition

class TestGraphConverters(unittest.TestCase):

    def setUp(self):
        # Create a sample DOT file for testing
        self.dot_file_path = "test_graph.dot"
        with open(self.dot_file_path, "w") as f:
            f.write("""
            digraph G {
                rankdir=LR;
                node [shape=circle, style=filled, fillcolor=white];
                A [fillcolor=lightblue, shape=doublecircle];
                B [fillcolor=yellow];
                C [fillcolor=red];
                A -> B [label="a/b"];
                B -> C [label="c/d"];
            }
            """)

    def tearDown(self):
        # Clean up the test DOT file
        if os.path.exists(self.dot_file_path):
            os.remove(self.dot_file_path)
        if os.path.exists("output.dot"):
            os.remove("output.dot")

    def test_dot_to_Graph(self):
        # Test the dot_to_Graph function
        graph = dot_to_Graph(self.dot_file_path)

        # Verify the graph structure
        self.assertIsInstance(graph, Graph)
        self.assertEqual(len(graph.get_all_states()), 3)
        self.assertEqual(len(graph.get_all_transitions()), 2)

        # Verify state labels
        state_labels = [state.label for state in graph.get_all_states()]
        self.assertCountEqual(state_labels, ["A", "B", "C"])

        # Verify transition labels
        transition_labels = [transition.label for transition in graph.get_all_transitions()]
        self.assertCountEqual(transition_labels, ["a/b", "c/d"])

        # Verify initial state and alphabets
        self.assertEqual(graph.get_initial_state().label, "A")
        self.assertCountEqual(graph.get_input_alphabet(), ["a", "c"])
        self.assertCountEqual(graph.get_output_alphabet(), ["b", "d"])
        self.assertCountEqual(graph.get_alphabet(), ["a/b", "c/d"])

    def test_graph_to_dot(self):
        # Create a Graph object
        graph = Graph()

        # Add states
        state_a = State(label="A", isInitial=True)
        state_b = State(label="B")
        state_b.color = 'yellow'
        state_c = State(label="C")
        state_c.color = 'red'
        graph.add_state(state_a)
        graph.add_state(state_b)
        graph.add_state(state_c)

        # Add transitions
        graph.add_transition(state_a, state_b, "a/b")
        graph.add_transition(state_b, state_c, "c/d")

        # Convert the graph to DOT format and save it
        dot_output = graph_to_dot(graph, filename="output.dot")

        # Verify the DOT file content
        self.assertIn('"A" [fillcolor=lightblue];', dot_output)
        self.assertIn('"B" [fillcolor=yellow];', dot_output)
        self.assertIn('"C" [fillcolor=red];', dot_output)
        self.assertIn('"A" -> "B" [label="a/b"];', dot_output)
        self.assertIn('"B" -> "C" [label="c/d"];', dot_output)

if __name__ == "__main__":
    unittest.main()