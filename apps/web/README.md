# CubeLab Web Workbench

Next.js (App Router, TypeScript) front end for CubeLab. It edits 54-sticker cube states, requests
scrambles and solutions from the FastAPI service, and plays back the returned frames in a 3D
preview.

All cube logic stays in `packages/cubecore`. This app only renders state and calls the API; it does
not contain move tables, validation rules, or solver logic.

## Run

Start the API from the repository root:

```bash
uv run api
```

Then start the web app from this directory:

```bash
npm install
npm run dev
```

Open <http://localhost:3000>. By default the client calls `http://127.0.0.1:8000`. Set
`NEXT_PUBLIC_API_URL` to point at a different API URL; because it is inlined into the client bundle,
set it at build time for production builds.

## Features

- 3D cube preview with drag rotation.
- 54-sticker facelet editor with a six-color palette.
- Random scramble, validate, reset, and CFOP solve actions.
- Step player with play/pause, scrubbing, and per-stage labels for every returned frame.
- Clear errors for unreachable API requests and invalid cube states.

`Solve` currently returns `cross` and `f2l` stages. OLL and PLL are not implemented yet, so a
non-solved scramble ends with Cross + F2L complete and the yellow layer still unfinished.

## Checks

```bash
npm run lint
npm run typecheck
npm run build
```

The API must be running to use the workbench, but not to build it.

## Structure

| Path                             | Responsibility                                                  |
| -------------------------------- | --------------------------------------------------------------- |
| `src/app/`                       | App Router layout, global styles, and the single workbench page |
| `src/components/Workbench.tsx`   | Page state, API actions, solve timeline, and layout             |
| `src/components/Cube3D.tsx`      | CSS 3D cube preview with pointer-drag rotation                  |
| `src/components/StickerEditor.tsx` | 54-sticker editor and color palette                           |
| `src/components/StepPlayer.tsx`  | Frame scrubber and playback controls                            |
| `src/lib/api.ts`                 | Typed API client and response shapes                            |
| `src/lib/cubeDisplay.ts`         | Display-only face order, labels, and color mapping              |
