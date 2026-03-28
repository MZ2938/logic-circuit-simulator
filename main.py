"""
Logic Circuit Simulator — Interactive Visualizer

Controls:
  Left click  (empty)  : place a component
  Left click  (node)   : start a connection
  Left click  (2nd)    : complete the connection
  Right click (SWITCH) : toggle switch on/off
  1-8                  : select component type
  Escape               : cancel current connection
  Delete               : clear the circuit
"""
import pygame
import sys
import math
from circuit import Circuit

# ── Constants ─────────────────────────────────────────────────────────────────
GATE_COLOR    = (0, 0, 255)
GATE_SIZE     = 60
CONN_RADIUS   = GATE_SIZE // 6
SNAP_RADIUS   = GATE_SIZE
BG_COLOR      = (50, 50, 50)

GATE_TYPES = {
    1: "SWITCH",
    2: "LED",
    3: "AND",
    4: "OR",
    5: "NOT",
    6: "XOR",
    7: "NAND",
    8: "NOR",
}


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class CircuitApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Logic Circuit Simulator")
        self.W, self.H = 600, 650
        self.win = pygame.display.set_mode((self.W, self.H), pygame.RESIZABLE)
        self.run = True

        self.circuit          = Circuit()
        self.node_positions   = {}   # {node_id: [x, y]}
        self.next_id          = 1
        self.pending          = []   # holds (pos, node_id) of first click
        self.pending_conn_pos = None # pixel position of the connection point
        self.current_gate     = 1   # key into GATE_TYPES

    # ── Connection geometry ──────────────────────────────────────────────────

    def get_connection_positions(self, pos, gate_type):
        """Return the pixel positions of all connection points for a node."""
        match gate_type:
            case "NOT":
                return {
                    "output":  (pos[0] + GATE_SIZE // 2, pos[1]),
                    "input_a": (pos[0] - GATE_SIZE // 2, pos[1]),
                }
            case "SWITCH":
                return {"output": tuple(pos)}
            case "LED":
                return {"input_a": tuple(pos)}
            case _:
                return {
                    "output":  (pos[0] + GATE_SIZE // 2, pos[1]),
                    "input_a": (pos[0] - GATE_SIZE // 2, pos[1] - GATE_SIZE // 4),
                    "input_b": (pos[0] - GATE_SIZE // 2, pos[1] + GATE_SIZE // 4),
                }

    def nearest_connection(self, mouse_pos, node_pos, gate_type):
        """Return the name of the connection point closest to mouse_pos."""
        conns = self.get_connection_positions(node_pos, gate_type)
        return min(conns, key=lambda k: dist(mouse_pos, conns[k]))

    # ── Node management ──────────────────────────────────────────────────────

    def add_node(self, pos):
        gate_type = GATE_TYPES[self.current_gate]
        self.circuit.add_node(self.next_id, gate_type)
        self.node_positions[self.next_id] = list(pos)
        self.next_id += 1

    def find_node_at(self, pos):
        """Return (node_pos, node_id) if a node is within SNAP_RADIUS, else None."""
        for node_id, node_pos in self.node_positions.items():
            if dist(node_pos, pos) < SNAP_RADIUS:
                return node_pos, node_id
        return None

    # ── Event handling ───────────────────────────────────────────────────────

    def handle_mouse_down(self, event):
        mouse = pygame.mouse.get_pos()
        clicked = self.find_node_at(mouse)

        if event.button == 1:
            if clicked:
                self.pending.append(clicked)
                if len(self.pending) == 1:
                    pos, node_id = clicked
                    gate_type = self.circuit.nodes[node_id]["type"]
                    conn_name = self.nearest_connection(mouse, pos, gate_type)
                    self.pending_conn_pos = self.get_connection_positions(pos, gate_type)[conn_name]
            else:
                self.add_node(mouse)

        elif event.button == 3 and clicked:
            pos, node_id = clicked
            if self.circuit.nodes[node_id]["type"] == "SWITCH":
                self.circuit.nodes[node_id]["inputs"][0] ^= 1
                self.circuit.propagate(node_id)

        if len(self.pending) == 2:
            self.connect_nodes()

    def handle_key_down(self, event):
        match event.key:
            case pygame.K_DELETE:
                self.__init__()
            case pygame.K_ESCAPE:
                self.pending.clear()
                self.pending_conn_pos = None

        if event.unicode.isdigit():
            key = int(event.unicode)
            if key in GATE_TYPES:
                self.current_gate = key

    def connect_nodes(self):
        """Connect two selected nodes based on nearest connection points."""
        pos1, id1 = self.pending[0]
        pos2, id2 = self.pending[1]
        mouse = pygame.mouse.get_pos()
        gate1 = self.circuit.nodes[id1]["type"]
        gate2 = self.circuit.nodes[id2]["type"]

        conn1 = self.nearest_connection(self.pending_conn_pos, pos1, gate1)
        conn2 = self.nearest_connection(mouse, pos2, gate2)

        if conn1 == "output" and conn2.startswith("input"):
            slot = 0 if conn2 == "input_a" else 1
            self.circuit.connect(id1, id2, slot)
            self.circuit.propagate(id1)

        elif conn2 == "output" and conn1.startswith("input"):
            slot = 0 if conn1 == "input_a" else 1
            self.circuit.connect(id2, id1, slot)
            self.circuit.propagate(id2)

        self.pending.clear()
        self.pending_conn_pos = None

    # ── Drawing ──────────────────────────────────────────────────────────────

    def draw_text(self, text, pos, size=20):
        font = pygame.font.Font(None, size)
        surface = font.render(text, True, pygame.Color("white"))
        self.win.blit(surface, surface.get_rect(center=pos))

    def draw(self):
        # Preview connection line
        if self.pending and self.pending_conn_pos:
            pygame.draw.aaline(self.win, "white", self.pending_conn_pos, pygame.mouse.get_pos())

        # HUD
        self.draw_text(f"Component: {GATE_TYPES[self.current_gate]}  [1-8]",
                       (self.W // 2, 20), size=30)

        # Wires
        for node_id, node_pos in self.node_positions.items():
            conns_src = self.get_connection_positions(node_pos, self.circuit.nodes[node_id]["type"])
            for dst_id, slot in self.circuit.nodes[node_id]["outputs"]:
                dst_pos   = self.node_positions[dst_id]
                conns_dst = self.get_connection_positions(dst_pos, self.circuit.nodes[dst_id]["type"])
                dst_conn  = "input_a" if slot == 0 else "input_b"
                active    = self.circuit.nodes[dst_id]["inputs"][slot] == 1
                color     = "red" if active else "black"
                pygame.draw.aaline(self.win, color, conns_src["output"], conns_dst[dst_conn])

        # Components
        for node_id, node_pos in self.node_positions.items():
            gate_type = self.circuit.nodes[node_id]["type"]
            active    = self.circuit.nodes[node_id]["inputs"][0] == 1

            if gate_type in ("SWITCH", "LED"):
                color = "red" if active else "black"
                pygame.draw.circle(self.win, color, node_pos, GATE_SIZE // 3)
                if gate_type == "SWITCH":
                    self.draw_text("ON" if active else "OFF", node_pos)
            else:
                rx = node_pos[0] - GATE_SIZE // 2
                ry = node_pos[1] - GATE_SIZE // 2
                pygame.draw.rect(self.win, GATE_COLOR, (rx, ry, GATE_SIZE, GATE_SIZE))
                self.draw_text(gate_type, node_pos)
                for cp in self.get_connection_positions(node_pos, gate_type).values():
                    pygame.draw.circle(self.win, "black", cp, CONN_RADIUS)

    # ── Main loop ─────────────────────────────────────────────────────────────

    def main(self):
        while self.run:
            self.win.fill(BG_COLOR)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_mouse_down(event)
                elif event.type == pygame.KEYDOWN:
                    self.handle_key_down(event)
            self.draw()
            pygame.display.update()


if __name__ == "__main__":
    CircuitApp().main()
