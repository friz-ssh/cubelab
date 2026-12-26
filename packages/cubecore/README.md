# cubecore

Pure-Python engine for CubeLab: cube state, geometry-derived move tables, legality validation,
rendering, and solvers.

## Example

```python
from cubecore import Cube, net, solve_cross, solve_f2l, solve_oll, solve_pll

cube = Cube().apply("R U F'")
current = cube.apply(" ".join(solve_cross(cube)))  # optimal D cross
current = current.apply(" ".join(solve_f2l(current)))  # four F2L pairs
current = current.apply(" ".join(solve_oll(current)))  # orient last layer
current = current.apply(" ".join(solve_pll(current)))  # finish, including AUF

print(net(current.stickers))
```

## Conventions

- A state is a 54-character string in `URFDLB` face order (Kociemba convention).
- `Cube` is immutable; `apply` and `apply_move` return a new instance.
- Move permutations are generated from 3D sticker geometry in `moves.py`, never hard-coded.
- `validate` rejects unreachable states (color counts, corner twist, edge flip, parity, mirrored
  pieces).
- `solve_f2l(cube)` requires the D cross to be solved; `solve_f2l_pair(cube, slot)` solves one
  F2L pair. Both preserve the cross and other F2L slots.
- `solve_oll(cube)` and `recognize_oll(cube)` require the cross and F2L solved; recognition ignores
  U rotation and distinguishes 57 OLL cases plus solved. The solver orients the U layer while
  preserving the cross and F2L.
- `solve_pll(cube)` and `recognize_pll(cube)` require the cross, F2L, and OLL solved; recognition
  ignores AUF turns and distinguishes 21 PLL cases plus solved. The solver finishes the cube,
  including any final AUF turn.
- OLL/PLL case labels (`OLL-00` ... `OLL-57`, `PLL-00` ... `PLL-21`) are CubeLab identifiers, not
  standard OLL numbers or PLL letter names.

## Modules

| Module          | Responsibility                                              |
| --------------- | ----------------------------------------------------------- |
| `facelets.py`   | Sticker positions/normals, slot indexing, solved state      |
| `moves.py`      | Move definitions, permutation tables, notation parsing      |
| `cube.py`       | Immutable `Cube` state and move application                 |
| `validation.py` | Reachability checks for arbitrary sticker strings           |
| `scramble.py`   | Random face-turn scramble generator                         |
| `cross.py`      | Optimal D-cross solver (BFS distance table, face turns)     |
| `f2l.py`        | F2L case recognition, algorithms, pair/all-slot solvers     |
| `_last_layer.py` | Shared U-layer geometry and last-layer preconditions       |
| `oll.py`        | OLL orientation cases, generated algorithms, solver         |
| `pll.py`        | PLL permutation cases, generated algorithms, solver         |
| `render.py`     | Terminal net renderer                                       |
| `__main__.py`   | `python -m cubecore "<algorithm>"` prints the resulting net |

## Test

```bash
uv run pytest packages/cubecore/tests -q
```
