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
| POST   | `/solve`    | Solve the cross and F2L stages and return frames  |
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

Returns one stage per CFOP stage implemented today: `cross`, then `f2l`.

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
    }
  ],
  "final_stickers": "UUU...",
  "solved": false
}
```

`frames[i]` is the state after `moves[i]`. Each F2L algorithm preserves the cross and previously
solved slots. `solved` is true only when the entire cube is solved; OLL and PLL stages will be
appended to `stages` without changing the response shape.

### `GET /scramble?length=20`

Returns `{"algorithm": "R U F' ...", "stickers": "UUU..."}`. `length` must be between 1 and 30.

## Versioning

The API is not URL-versioned yet: it is consumed only by the web app in this repository, which
deploys in lockstep. Add a `/v1` prefix (or a version header) only when an external consumer needs a
stable contract. Additive changes such as a new stage or a new optional field are safe; breaking
changes get a deprecation period and a new version.
