from typing import Dict, List, Optional, Tuple, Set
from collections import deque

Cell = Tuple[int, int]
ClueRecord = Tuple[Cell, int, int, List[Cell]]

def get_neighbors(r: int, c: int, rows: int, cols: int) -> List[Cell]:
    nbrs: List[Cell] = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                nbrs.append((nr, nc))
    return nbrs

def _build_constraint_graph(
    grid: List[List[Optional[int]]],
    fixed_mines: Set[Cell],
) -> Tuple[
    Optional[Tuple[Cell, str]],
    List[ClueRecord],
    List[Cell],
    Dict[Cell, List[int]],
]:
    """
    Builds:
      - clues: list of clue records indexed by clue_id
      - unknowns: sorted list of unknown cells that appear in at least one clue
      - adj_clues: maps each unknown cell -> list of clue_ids touching it
    """
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    clues: List[ClueRecord] = []
    unknown_set: Set[Cell] = set()
    adj_clues: Dict[Cell, List[int]] = {}

    for r in range(rows):
        for c in range(cols):
            val = grid[r][c]
            if isinstance(val, int):
                if (r, c) in fixed_mines:
                    return (
                        ((r, c), f"Clue cell {(r, c)} is marked as a fixed mine."),
                        [],
                        [],
                        {},
                    )

                nbrs = get_neighbors(r, c, rows, cols)
                fixed_cnt = sum(1 for n in nbrs if n in fixed_mines)
                unk_nbrs = [
                    n for n in nbrs if grid[n[0]][n[1]] is None and n not in fixed_mines
                ]

                # Immediate check on static clues
                if fixed_cnt > val:
                    return (
                        (
                            (r, c),
                            f"Clue {(r, c)} requires {val} mines, but {fixed_cnt} fixed mines are already adjacent.",
                        ),
                        [],
                        [],
                        {},
                    )
                if fixed_cnt + len(unk_nbrs) < val:
                    return (
                        (
                            (r, c),
                            f"Clue {(r, c)} requires {val} mines, but only {fixed_cnt + len(unk_nbrs)} max mines are possible.",
                        ),
                        [],
                        [],
                        {},
                    )

                clue_id = len(clues)
                clues.append(((r, c), val, fixed_cnt, unk_nbrs))
                for u in unk_nbrs:
                    unknown_set.add(u)
                    adj_clues.setdefault(u, []).append(clue_id)

    unknowns = sorted(unknown_set)
    return None, clues, unknowns, adj_clues


def _connected_components(
    unknowns: List[Cell],
    clues: List[ClueRecord],
    adj_clues: Dict[Cell, List[int]],
) -> List[List[Cell]]:
    """
    Groups unknown cells into connected components where two unknowns are connected
    if they share at least one clue constraint.
    """
    visited: Set[Cell] = set()
    components: List[List[Cell]] = []

    for start in unknowns:
        if start in visited:
            continue
        comp: List[Cell] = []
        queue: deque[Cell] = deque([start])
        visited.add(start)

        while queue:
            u = queue.popleft()
            comp.append(u)
            for cid in adj_clues.get(u, ()):
                _, _, _, unk_nbrs = clues[cid]
                for nxt in unk_nbrs:
                    if nxt not in visited:
                        visited.add(nxt)
                        queue.append(nxt)

        components.append(sorted(comp))

    return components


def _check_and_propagate(
    initial_clue_ids: List[int],
    clues: List[ClueRecord],
    adj_clues: Dict[Cell, List[int]],
    assignment: Dict[Cell, int],
) -> Tuple[Optional[Tuple[Cell, str]], List[Cell]]:
    forced_added: List[Cell] = []
    pending: deque[int] = deque(initial_clue_ids)
    in_queue: Set[int] = set(initial_clue_ids)

    while pending:
        cid = pending.popleft()
        in_queue.discard(cid)

        clue_cell, clue_val, fixed_cnt, unk_nbrs = clues[cid]
        mines_so_far = fixed_cnt
        unassigned: List[Cell] = []

        for u in unk_nbrs:
            val = assignment.get(u)
            if val is None:
                unassigned.append(u)
            else:
                mines_so_far += val

        rem = len(unassigned)
        if mines_so_far > clue_val:
            return (
                (clue_cell, f"Clue {clue_cell} requires {clue_val}, found {mines_so_far}."),
                forced_added,
            )
        if mines_so_far + rem < clue_val:
            return (
                (clue_cell, f"Clue {clue_cell} requires {clue_val}, max possible {mines_so_far + rem}."),
                forced_added,
            )

        forced_val: Optional[int] = None
        if rem > 0 and mines_so_far == clue_val:
            forced_val = 0
        elif rem > 0 and mines_so_far + rem == clue_val:
            forced_val = 1

        if forced_val is not None:
            for u in unassigned:
                if u not in assignment:
                    assignment[u] = forced_val
                    forced_added.append(u)
                    for adj_cid in adj_clues.get(u, ()):
                        if adj_cid not in in_queue:
                            pending.append(adj_cid)
                            in_queue.add(adj_cid)

    return None, forced_added


def _solve_component_iterative(
    comp_vars: List[Cell],
    clues: List[ClueRecord],
    adj_clues: Dict[Cell, List[int]],
    max_solutions: Optional[int] = None,
) -> Tuple[List[Dict[Cell, int]], List[Tuple[Cell, str]]]:
    """
    Iteratively solves a single connected component using incremental clue checks
    and forced-cell propagation.
    """
    n = len(comp_vars)
    comp_clue_ids = sorted({cid for u in comp_vars for cid in adj_clues.get(u, ())})

    assignment: Dict[Cell, int] = {}
    solutions: List[Dict[Cell, int]] = []
    conflicts: List[Tuple[Cell, str]] = []

    # Stack frame: (idx, step, forced_cells_pushed_in_this_frame)
    # step == 0 -> propagate & validate, then try guess 0 (safe)
    # step == 1 -> try guess 1 (mine)
    # step == 2 -> undo forced cells & guess, then pop
    stack: List[Tuple[int, int, List[Cell]]] = [(0, 0, [])]

    while stack:
        idx, step, forced_here = stack[-1]

        if step == 0:
            # Find already-assigned clues in this component to validate
            relevant_clues = (
                comp_clue_ids if idx == 0 else adj_clues.get(comp_vars[idx - 1], [])
            )
            violation, newly_forced = _check_and_propagate(
                relevant_clues, clues, adj_clues, assignment
            )
            if violation is not None:
                conflicts.append(violation)
                for fu in newly_forced:
                    assignment.pop(fu, None)
                stack.pop()
                continue

            # Advance past any variables that were already forced
            next_idx = idx
            while next_idx < n and comp_vars[next_idx] in assignment:
                next_idx += 1

            if next_idx == n:
                # Re-verify all clues in this component on a complete assignment
                final_violation, extra_forced = _check_and_propagate(
                    comp_clue_ids, clues, adj_clues, assignment
                )
                for fu in extra_forced:
                    assignment.pop(fu, None)
                if final_violation is not None:
                    conflicts.append(final_violation)
                else:
                    solutions.append(dict(assignment))
                    if max_solutions is not None and len(solutions) >= max_solutions:
                        # Clean up remaining forced cells and exit
                        for fu in newly_forced:
                            assignment.pop(fu, None)
                        return solutions, conflicts

                for fu in newly_forced:
                    assignment.pop(fu, None)
                stack.pop()
                continue

            # Replace current frame with next_idx at step 1 (ready to try guess 1)
            stack[-1] = (next_idx, 1, newly_forced)
            assignment[comp_vars[next_idx]] = 0
            stack.append((next_idx + 1, 0, []))

        elif step == 1:
            # Undo guess 0 (keep `forced_here` intact), then try guess 1
            assignment.pop(comp_vars[idx], None)
            stack[-1] = (idx, 2, forced_here)
            assignment[comp_vars[idx]] = 1
            stack.append((idx + 1, 0, []))

        else:
            # Undo guess 1 and all forced cells added at this frame
            assignment.pop(comp_vars[idx], None)
            for fu in forced_here:
                assignment.pop(fu, None)
            stack.pop()

    return solutions, conflicts

def solve_minesweeper_consistency(
    grid: List[List[Optional[int]]],
    fixed_mines: Optional[Set[Cell]] = None,
    max_solutions_per_component: Optional[int] = None,
    print_conflicts: bool = False,
) -> dict:
    """
    Graph-based iterative consistency solver for Minesweeper gadgets/boards.
    """
    fixed_mines_set: Set[Cell] = set(fixed_mines or ())
    static_err, clues, unknowns, adj_clues = _build_constraint_graph(
        grid, fixed_mines_set
    )

    if static_err is not None:
        conflict_cell, reason = static_err
        if print_conflicts:
            print(f"[Inconsistent] {reason}")
        return {
            "consistent": False,
            "conflict_cell": conflict_cell,
            "conflict_reason": reason,
            "conflicts": [{"cell": conflict_cell, "reason": reason}],
            "solutions": [],
            "guaranteed_mines": [],
            "guaranteed_safe": [],
        }

    components = _connected_components(unknowns, clues, adj_clues)
    comp_solutions_list: List[List[Dict[Cell, int]]] = []
    all_conflicts: List[Tuple[Cell, str]] = []

    for comp in components:
        sols, confs = _solve_component_iterative(
            comp,
            clues,
            adj_clues,
            max_solutions=max_solutions_per_component,
        )
        all_conflicts.extend(confs)
        if not sols:
            first_cell, first_reason = (
                all_conflicts[0]
                if all_conflicts
                else (None, "Component has no valid mine assignment.")
            )
            if print_conflicts:
                print(f"[Inconsistent] {first_reason}")
            return {
                "consistent": False,
                "conflict_cell": first_cell,
                "conflict_reason": first_reason,
                "conflicts": [
                    {"cell": c_cell, "reason": c_reason}
                    for c_cell, c_reason in all_conflicts
                ],
                "solutions": [],
                "guaranteed_mines": [],
                "guaranteed_safe": [],
            }
        comp_solutions_list.append(sols)

    # Compute guaranteed mines & safe cells per component without exploding
    # into a massive Cartesian product across components
    guaranteed_mines: List[Cell] = []
    guaranteed_safe: List[Cell] = []

    for comp, comp_sols in zip(components, comp_solutions_list):
        for u in comp:
            if all(sol[u] == 1 for sol in comp_sols):
                guaranteed_mines.append(u)
            elif all(sol[u] == 0 for sol in comp_sols):
                guaranteed_safe.append(u)

    # Combine component solutions into full assignments (only if reasonably bounded)
    combined_solutions: List[Dict[Cell, int]] = []
    total_product = 1
    for sols in comp_solutions_list:
        total_product *= len(sols)

    if total_product <= 50_000:
        acc: List[Dict[Cell, int]] = [{}]
        for sols in comp_solutions_list:
            acc = [{**base, **part} for base in acc for part in sols]
        combined_solutions = acc

    return {
        "consistent": True,
        "conflict_cell": None,
        "conflict_reason": None,
        "conflicts": [],
        "solutions": combined_solutions,
        "guaranteed_mines": sorted(guaranteed_mines),
        "guaranteed_safe": sorted(guaranteed_safe),
    }


def solve_minesweeper_consistency_iterative(
    grid: List[List[Optional[int]]],
    fixed_mines: Optional[Set[Cell]] = None,
) -> dict:
    """
    Checks if `grid` is consistent and finds all valid mine assignments iteratively.
    - grid[r][c] in 0..8 means a revealed clue.
    - grid[r][c] is None means an unknown cell.
    - fixed_mines: optional set of (r, c) cells known to be mines.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    fixed_mines_set: Set[Cell] = set(fixed_mines or ())

    # Collect clues: (clue_value, unknown_neighbor_cells, fixed_mine_neighbor_count)
    clues: List[Tuple[int, List[Cell], int]] = []
    unknown_set: Set[Cell] = set()

    for r in range(rows):
        for c in range(cols):
            val = grid[r][c]
            if isinstance(val, int):
                if (r, c) in fixed_mines_set:
                    return {
                        "consistent": False,
                        "solutions": [],
                        "guaranteed_mines": [],
                        "guaranteed_safe": [],
                    }
                nbrs = get_neighbors(r, c, rows, cols)
                fixed_cnt = sum(1 for n in nbrs if n in fixed_mines_set)
                unk_nbrs = [
                    n for n in nbrs if grid[n[0]][n[1]] is None and n not in fixed_mines_set
                ]
                clues.append((val, unk_nbrs, fixed_cnt))
                unknown_set.update(unk_nbrs)

    unknowns = sorted(unknown_set)
    n_unknowns = len(unknowns)
    assignment: Dict[Cell, int] = {}
    solutions: List[Dict[Cell, int]] = []

    def is_partial_valid() -> bool:
        for clue_val, unk_nbrs, fixed_cnt in clues:
            mines_so_far = fixed_cnt + sum(
                assignment[u] for u in unk_nbrs if u in assignment
            )
            remaining_unassigned = sum(1 for u in unk_nbrs if u not in assignment)

            # Too many mines already placed around this clue
            if mines_so_far > clue_val:
                return False
            # Even if all remaining unassigned neighbors become mines, clue is too high
            if mines_so_far + remaining_unassigned < clue_val:
                return False
        return True

    # Stack frames: (idx, next_guess_index)
    # next_guess_index == 0 -> try guess 0 (safe)
    # next_guess_index == 1 -> try guess 1 (mine)
    # next_guess_index == 2 -> finished both guesses for unknowns[idx]; backtrack
    stack: List[Tuple[int, int]] = [(0, 0)]

    while stack:
        idx, step = stack[-1]

        if step == 0:
            if not is_partial_valid():
                stack.pop()
                continue

            if idx == n_unknowns:
                solutions.append(dict(assignment))
                stack.pop()
                continue

            # Advance this frame to try guess 1 after guess 0 returns
            stack[-1] = (idx, 1)
            assignment[unknowns[idx]] = 0
            stack.append((idx + 1, 0))

        elif step == 1:
            # Advance this frame to clean up after guess 1 returns
            stack[-1] = (idx, 2)
            assignment[unknowns[idx]] = 1
            stack.append((idx + 1, 0))

        else:
            assignment.pop(unknowns[idx], None)
            stack.pop()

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

def get_neighbors_legacy(r: int, c: int, rows: int, cols: int) -> List[Cell]:
    out = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                out.append((nr, nc))
    return out

def solve_minesweeper_consistency_iterative_legacy(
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
                nbrs = get_neighbors_legacy(r, c, rows, cols)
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

def print_consistency_results(consistency_dict):
    print("Consistent:", consistency_dict["consistent"])
    print("Total valid mine layouts:", len(consistency_dict["solutions"]))
    print("Guaranteed mines:", consistency_dict["guaranteed_mines"])
    print("Guaranteed safe:", consistency_dict["guaranteed_safe"])