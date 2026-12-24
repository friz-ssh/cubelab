import { FACE_ORDER } from "./cubeDisplay";

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export const SOLVED_STICKERS = FACE_ORDER.map((face) => face.repeat(9)).join("");

export interface ValidateResponse {
  valid: boolean;
}

export interface ScrambleResponse {
  algorithm: string;
  stickers: string;
}

export interface SolveStage {
  name: string;
  moves: string[];
  frames: string[];
  final_stickers: string;
}

export interface SolveResponse {
  method: string;
  stages: SolveStage[];
  final_stickers: string;
  solved: boolean;
}

function formatDetail(detail: unknown): string {
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item: unknown) => {
        if (typeof item === "object" && item !== null) {
          const record = item as { msg?: unknown };
          if (typeof record.msg === "string") {
            return record.msg;
          }
        }
        return JSON.stringify(item);
      })
      .join("; ");
  }
  if (detail !== undefined) {
    return JSON.stringify(detail);
  }
  return "";
}

async function parseError(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown };
    const detail = formatDetail(body.detail);
    if (detail) {
      return detail;
    }
  } catch {
    // Fall back to the HTTP status below when the body is not JSON.
  }
  return `${response.status} ${response.statusText}`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers);
  if (init?.body !== undefined && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...init,
      headers,
      cache: "no-store",
    });
  } catch {
    throw new Error(
      `Cannot reach the CubeLab API at ${API_URL}. Is \`uv run api\` running?`,
    );
  }

  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return (await response.json()) as T;
}

export function getScramble(length = 20): Promise<ScrambleResponse> {
  return request<ScrambleResponse>(`/scramble?length=${length}`);
}

export function validateStickers(stickers: string): Promise<ValidateResponse> {
  return request<ValidateResponse>("/validate", {
    method: "POST",
    body: JSON.stringify({ stickers }),
  });
}

export function solveStickers(stickers: string): Promise<SolveResponse> {
  return request<SolveResponse>("/solve", {
    method: "POST",
    body: JSON.stringify({ stickers, method: "cfop" }),
  });
}
