# cubecore

Pure-Python engine for CubeLab: cube state, geometry-derived move tables, legality validation,
rendering, and solvers.

## Example

```python
from cubecore import Cube, net, solve_cross

cube = Cube().apply("R U F'")
moves = solve_cross(cube)  # optimal D-layer cross, not a full solve
cross_solved = cube.apply(" ".join(moves))

print(" ".join(moves))
print(net(cross_solved.stickers))
```

## Conventions

- A state is a 54-character string in `URFDLB` face order (Kociemba convention).
- `Cube` is immutable; `apply` and `apply_move` return a new instance.
- Move permutations are generated from 3D sticker geometry in `moves.py`, never hard-coded.
- `validate` rejects unreachable states (color counts, corner twist, edge flip, parity, mirrored
  pieces).

## Modules

| Module          | Responsibility                                              |
| --------------- | ----------------------------------------------------------- |
| `facelets.py`   | Sticker positions/normals, slot indexing, solved state      |
| `moves.py`      | Move definitions, permutation tables, notation parsing      |
| `cube.py`       | Immutable `Cube` state and move application                 |
| `validation.py` | Reachability checks for arbitrary sticker strings           |
| `cross.py`      | Optimal D-cross solver (BFS distance table, face turns)     |
| `render.py`     | Terminal net renderer                                       |
| `__main__.py`   | `python -m cubecore "<algorithm>"` prints the resulting net |

## Test

```bash
uv run pytest packages/cubecore/tests -q
```
