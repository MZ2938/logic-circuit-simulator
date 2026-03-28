# Logic Circuit Simulator — Interactive Visualizer

> Built during a NSI (Computer Science) class project in 11th grade.  

---

<div align="center">
  <img src="circuit.gif" alt="Demo" width="700"/>
</div>

*Place logic gates, connect them, toggle switches and watch the signal propagate in real time.*

---

## What it does

This simulator lets you build digital circuits visually. You place logic gates on a canvas, connect them with wires, and toggle switches to send signals through the circuit. Every connected component updates instantly.

---

## Supported gates

| Key | Component | Behavior |
|-----|-----------|----------|
| `1` | SWITCH | Toggle on/off with right click |
| `2` | LED | Lights up red when input is 1 |
| `3` | AND | Output is 1 only if both inputs are 1 |
| `4` | OR | Output is 1 if at least one input is 1 |
| `5` | NOT | Inverts the input |
| `6` | XOR | Output is 1 if inputs are different |
| `7` | NAND | Opposite of AND |
| `8` | NOR | Opposite of OR |

---

## How propagation works

When a switch is toggled, the signal travels forward through the circuit using **Breadth-First Search (BFS)**. Each gate is computed only after all its inputs have been updated — which guarantees correct results for combinational circuits.

---

## Code structure

```
├── main.py       # Pygame interface and drawing
├── circuit.py # Circuit logic only (no Pygame dependency)
└── README.md
```

`circuit.py` has zero Pygame code — the logic can be tested independently.

**`circuit.py`**

| Function | What it does |
|---|---|
| `add_node(node_id, gate_type)` | Adds a gate to the circuit |
| `connect(src, dst, slot)` | Creates a wire between two gates |
| `compute_node(node_id)` | Returns the gate output given current inputs |
| `propagate(start_id)` | Sends the signal forward using BFS |

**`main.py`**

| Function | What it does |
|---|---|
| `get_connection_positions(pos, gate_type)` | Returns pixel coordinates of input/output pins |
| `nearest_connection(mouse, node_pos, gate_type)` | Snaps a click to the closest pin |
| `connect_nodes()` | Handles the two-click connection logic |
| `draw()` | Renders all gates and wires each frame |

---

## Controls

| Key / Action | Effect |
|---|---|
| `Left click` (empty area) | Place a component |
| `Left click` (node) | Start a connection |
| `Left click` (2nd node) | Complete the connection |
| `Right click` (SWITCH) | Toggle on/off |
| `1` – `8` | Select component type |
| `Escape` | Cancel current connection |
| `Delete` | Clear everything |

---

## Known limitation

The BFS propagation works correctly for combinational circuits. Sequential circuits with feedback loops (RS latches, flip-flops) are not fully supported — they require a clock signal and a more complex simulation model.

---

## How to run

```bash
pip install pygame
python main.py
```

Requires Python ≥ 3.10.