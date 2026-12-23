# cubecore

Pure-Python engine for CubeLab: cube state, geometry-derived move tables, legality validation,
rendering, and solvers.

## Example

```python
from cubecore import Cube, net, solve_cross, solve_f2l

cube = Cube().apply("R U F'")
cross_solved = cube.apply(" ".join(solve_cross(cube)))  # optimal D cross
f2l_solved = cross_solved.apply(" ".join(solve_f2l(cross_solved)))  # four F2L pairs

print(net(f2l_solved.stickers))
```

## Conventions

- A state is a 54-character string in `URFDLB` face order (Kociemba convention).
- `Cube` is immutable; `apply` and `apply_move` return a new instance.
- Move permutations are generated from 3D sticker geometry in `moves.py`, never hard-coded.
- `validate` rejects unreachable states (color counts, corner twist, edge flip, parity, mirrored
  pieces).
- `solve_f2l(cube)` requires the D cross to be solved; `solve_f2l_pair(cube, slot)` solves one
  F2L pair. Both preserve the cross and other F2L slots.

## Modules

| Module          | Responsibility                                              |
| --------------- | ----------------------------------------------------------- |
| `facelets.py`   | Sticker positions/normals, slot indexing, solved state      |
| `moves.py`      | Move definitions, permutation tables, notation parsing      |
| `cube.py`       | Immutable `Cube` state and move application                 |
| `validation.py` | Reachability checks for arbitrary sticker strings           |
| `cross.py`      | Optimal D-cross solver (BFS distance table, face turns)     |
| `f2l.py`        | F2L case recognition, algorithms, pair/all-slot solvers     |
| `render.py`     | Terminal net renderer                                       |
| `__main__.py`   | `python -m cubecore "<algorithm>"` prints the resulting net |

## Test

```bash
uv run pytest packages/cubecore/tests -q
```
