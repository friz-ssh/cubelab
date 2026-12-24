// Presentation-only cube display metadata. All cube logic lives in the Python API.
export const FACE_ORDER = ["U", "R", "F", "D", "L", "B"] as const;

export type FaceLetter = (typeof FACE_ORDER)[number];

export const FACE_LABELS: Record<FaceLetter, string> = {
  U: "Up",
  R: "Right",
  F: "Front",
  D: "Down",
  L: "Left",
  B: "Back",
};

export const STICKER_COLORS: Record<FaceLetter, string> = {
  U: "#f8fafc",
  R: "#dc2626",
  F: "#16a34a",
  D: "#facc15",
  L: "#ea580c",
  B: "#2563eb",
};

export const COLOR_NAMES: Record<FaceLetter, string> = {
  U: "white",
  R: "red",
  F: "green",
  D: "yellow",
  L: "orange",
  B: "blue",
};

export function isFaceLetter(value: string): value is FaceLetter {
  return (FACE_ORDER as readonly string[]).includes(value);
}

export function stickerColor(value: string): string {
  return isFaceLetter(value) ? STICKER_COLORS[value] : "#64748b";
}

export function colorName(value: string): string {
  return isFaceLetter(value) ? COLOR_NAMES[value] : `unknown (${value || "blank"})`;
}

export function faceStickers(stickers: string, face: FaceLetter): string[] {
  const start = FACE_ORDER.indexOf(face) * 9;
  return Array.from({ length: 9 }, (_, index) => stickers[start + index] ?? "");
}
