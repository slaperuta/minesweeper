from typing import Dict, List, Optional, Tuple

from minesweeper import load_board_csv

Cell = Tuple[int, int]

def get_neighbors(r: int, c: int, rows: int, cols: int) -> List[Cell]:
    out = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                out.append((nr, nc))
    return out


def solve_minesweeper_consistency(
    grid: List[List[Optional[int]]],
    fixed_mines: Optional[set[Cell]] = None,
) -> dict:
    """
    Checks if `grid` is consistent and finds all valid mine assignments.
    - grid[r][c] in 0..8 means a revealed clue.
    - grid[r][c] is None means an unknown cell.
    - fixed_mines: optional set of (r, c) cells known to be mines.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    fixed_mines = set(fixed_mines or ())

    # Collect clues: (clue_value, unknown_neighbor_cells, fixed_mine_neighbor_count)
    clues: List[Tuple[int, List[Cell], int]] = []
    unknown_set = set()

    for r in range(rows):
        for c in range(cols):
            val = grid[r][c]
            if isinstance(val, int):
                if (r, c) in fixed_mines:
                    return {"consistent": False, "solutions": [], "guaranteed_mines": [], "guaranteed_safe": []}
                nbrs = get_neighbors(r, c, rows, cols)
                fixed_cnt = sum(1 for n in nbrs if n in fixed_mines)
                unk_nbrs = [n for n in nbrs if grid[n[0]][n[1]] is None and n not in fixed_mines]
                clues.append((val, unk_nbrs, fixed_cnt))
                unknown_set.update(unk_nbrs)

    unknowns = sorted(unknown_set)
    assignment: Dict[Cell, int] = {}
    solutions: List[Dict[Cell, int]] = []

    def is_partial_valid() -> bool:
        for clue_val, unk_nbrs, fixed_cnt in clues:
            mines_so_far = fixed_cnt + sum(assignment[u] for u in unk_nbrs if u in assignment)
            remaining_unassigned = sum(1 for u in unk_nbrs if u not in assignment)

            # Too many mines already placed around this clue
            if mines_so_far > clue_val:
                return False
            # Even if all remaining unassigned neighbors become mines, clue is too high
            if mines_so_far + remaining_unassigned < clue_val:
                return False
        return True

    def backtrack(idx: int) -> None:
        if not is_partial_valid():
            return

        if idx == len(unknowns):
            solutions.append(dict(assignment))
            return

        cell = unknowns[idx]
        # Guess safe (0) first, then mine (1)
        for guess in (0, 1):
            assignment[cell] = guess
            backtrack(idx + 1)
            del assignment[cell]

    backtrack(0)

    if not solutions:
        return {
            "consistent": False,
            "solutions": [],
            "guaranteed_mines": [],
            "guaranteed_safe": [],
        }

    guaranteed_mines = [
        u for u in unknowns if all(sol[u] == 1 for sol in solutions)
    ]
    guaranteed_safe = [
        u for u in unknowns if all(sol[u] == 0 for sol in solutions)
    ]

    return {
        "consistent": True,
        "solutions": solutions,
        "guaranteed_mines": guaranteed_mines,
        "guaranteed_safe": guaranteed_safe,
    }


# --- Example Usage ---
board = [
    [1, None, None],
    [1, 1,    None],
    [0, None, None],
]

and_gate = load_board_csv("gates/csv/consistency_test.csv")
board = [[0 for _ in range(and_gate.max_y + 1)] for _ in range(and_gate.max_x + 1)]
for c in and_gate.cells:
    val = c.val.id
    if val >= 9: val = None
    board[c.x][c.y] = val

result = solve_minesweeper_consistency(board)
print("Consistent:", result["consistent"])
print("Total valid mine layouts:", len(result["solutions"]))
print("Guaranteed mines:", result["guaranteed_mines"])
print("Guaranteed safe:", result["guaranteed_safe"])