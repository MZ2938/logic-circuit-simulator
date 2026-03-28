class Circuit:
    def __init__(self):
        self.nodes = {}

    def add_node(self, node_id, gate_type, inputs=None):
        """Add a node to the circuit with its initial inputs."""
        if inputs is None:
            inputs = [0] if gate_type in ["SWITCH", "LED", "NOT"] else [0, 0]
        self.nodes[node_id] = {
            "type":    gate_type,
            "inputs":  list(inputs),
            "outputs": []
        }

    def connect(self, src, dst, pos):
        """Connect src node output to dst node input at position pos."""
        if src in self.nodes and dst in self.nodes and pos in [0, 1]:
            self.nodes[src]["outputs"].append((dst, pos))

    def compute_node(self, node_id):
        """Return the output value of a node based on its gate type."""
        node = self.nodes[node_id]
        a = node["inputs"][0]
        b = node["inputs"][1] if len(node["inputs"]) > 1 else None

        match node["type"]:
            case "AND":    return int(a and b)
            case "OR":     return int(a or b)
            case "XOR":    return int(a ^ b)
            case "NAND":   return int(not (a and b))
            case "NOR":    return int(not (a or b))
            case "NOT":    return int(not a)
            case "SWITCH": return a
            case _:        return 0

    def propagate(self, start_id):
        """
        Propagate signal from start_id using BFS.
        Works correctly for combinational circuits.
        Note: sequential circuits with feedback loops (RS latches, flip-flops)
        are not fully supported — they require clock-driven event simulation.
        """
        queue = [start_id]
        visited = set()

        while queue:
            node_id = queue.pop(0)
            if node_id in visited:
                continue
            visited.add(node_id)

            output_val = self.compute_node(node_id)

            for dst, pos in self.nodes[node_id]["outputs"]:
                self.nodes[dst]["inputs"][pos] = output_val
                if dst not in visited:
                    queue.append(dst)
