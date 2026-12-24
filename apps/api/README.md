# CubeLab API

HTTP service for CubeLab, built with FastAPI. All cube logic lives in `cubecore`; this package only
validates requests, calls the engine, and shapes responses.

## Run

From the repository root:

```bash
uv run api
```

The server listens on <http://127.0.0.1:8000>. Interactive docs are available at
<http://127.0.0.1:8000/docs>.

CORS is enabled for `http://localhost:3000` and `http://127.0.0.1:3000` so the Next.js client can
call the API during development.

## Endpoints

| Method | Path        | Description                                      |
| ------ | ----------- | ------------------------------------------------ |
| GET    | `/health`   | Liveness and version                             |
| POST   | `/validate` | Check that 54 stickers form a legal cube state   |
| POST   | `/apply`    | Apply an algorithm and return per-move frames    |
| POST   | `/solve`    | Solve all CFOP stages and return per-move frames   |
| GET    | `/scramble` | Generate a random scramble and its cube state    |

### `POST /validate`

```json
{ "stickers": "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB" }
```

Returns `{"valid": true}` or `422` with a human-readable `detail`.

### `POST /apply`

```json
{ "stickers": "UUU...", "algorithm": "R U R' U'" }
```

Returns normalized `moves`, `frames` (the state after each move), and `final_stickers`.
`len(frames) == len(moves)`.

### `POST /solve`

```json
{ "stickers": "UUU...", "method": "cfop" }
```

Returns one stage per CFOP stage: `cross`, `f2l`, `oll`, then `pll`.

```json
{
  "method": "cfop",
  "stages": [
    {
      "name": "cross",
      "moves": ["R'", "U"],
      "frames": ["UUU...", "UUU..."],
      "final_stickers": "UUU..."
    },
    {
      "name": "f2l",
      "moves": ["U", "R", "U'", "R'"],
      "frames": ["UUU...", "UUU...", "UUU...", "UUU..."],
      "final_stickers": "UUU..."
    },
    {
      "name": "oll",
      "moves": ["F", "R", "U", "R'", "U'", "F'"],
      "frames": ["UUU...", "UUU...", "UUU...", "UUU...", "UUU...", "UUU..."],
      "final_stickers": "UUU..."
    },
    {
      "name": "pll",
      "moves": ["R", "U", "R'"],
      "frames": ["UUU...", "UUU...", "UUU..."],
      "final_stickers": "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"
    }
  ],
  "final_stickers": "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB",
  "solved": true
}
```

`frames[i]` is the state after `moves[i]`. Each stage preserves the work of earlier stages: F2L
preserves the cross, OLL preserves the cross and F2L, and PLL finishes the cube (including AUF).
`solved` is therefore true for every legal cube after a successful solve.

### `GET /scramble?length=20`

Returns `{"algorithm": "R U F' ...", "stickers": "UUU..."}`. `length` must be between 1 and 30.

## Versioning

The API is not URL-versioned yet: it is consumed only by the web app in this repository, which
deploys in lockstep. Add a `/v1` prefix (or a version header) only when an external consumer needs a
stable contract. Additive changes such as a new stage or a new optional field are safe; breaking
changes get a deprecation period and a new version.
