# Transformation Project

## Circuit SAT → Minesweeper

### Quick Guide

(From project directory)
Run with `src/python circuit.py <input_path> <optional: output_root>`

Input file should be a list of gates forming a circuit, using AND, OR, and XOR.

Variables can be named anything. You cannot use the same variable name on the leftside more than once.

Finish with `1 = <var_name>` to designate your output wire.

Any variables never used on the left side are assumed to be inputs.

Example:
```
C = A AND B
D = A OR B
E = C XOR D
1 = E
```

Will print consistency of original circuit in terminal, then transform.

You will receive a `.mswpr` file, a `.png` depicting the minesweeper board, and a `json` of the consistency results.

Will print to terminal whether or not the minesweeper board was found to be consistent.
