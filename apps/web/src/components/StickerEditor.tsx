"use client";

import { useState } from "react";

import {
  COLOR_NAMES,
  FACE_LABELS,
  FACE_ORDER,
  colorName,
  faceStickers,
  stickerColor,
  type FaceLetter,
} from "@/lib/cubeDisplay";

import styles from "./workbench.module.css";

interface StickerEditorProps {
  stickers: string;
  onSetSticker: (index: number, color: FaceLetter) => void;
  disabled?: boolean;
}

export function StickerEditor({
  stickers,
  onSetSticker,
  disabled = false,
}: StickerEditorProps) {
  const [selectedColor, setSelectedColor] = useState<FaceLetter>("U");

  return (
    <section className={styles.panel} aria-label="Sticker editor">
      <div className={styles.panelHeader}>
        <div>
          <h2 className={styles.panelTitle}>Sticker editor</h2>
          <p className={styles.hint}>
            Pick a color, then click any sticker. Editing exits the current
            solution.
          </p>
        </div>
        <span className={styles.selectedBadge}>
          <span
            className={styles.swatch}
            style={{ backgroundColor: stickerColor(selectedColor) }}
            aria-hidden="true"
          />
          Painting {selectedColor} ({COLOR_NAMES[selectedColor]})
        </span>
      </div>

      <div
        className={styles.palette}
        role="group"
        aria-label="Sticker color palette"
      >
        {FACE_ORDER.map((face) => (
          <button
            key={face}
            type="button"
            className={`${styles.paletteButton} ${
              selectedColor === face ? styles.paletteActive : ""
            }`}
            onClick={() => setSelectedColor(face)}
            aria-pressed={selectedColor === face}
            title={COLOR_NAMES[face]}
            disabled={disabled}
          >
            <span
              className={styles.paletteSwatch}
              style={{ backgroundColor: stickerColor(face) }}
              aria-hidden="true"
            />
            <span className={styles.paletteName}>{face}</span>
          </button>
        ))}
      </div>

      <div className={styles.editorGrid}>
        {FACE_ORDER.map((face, faceIndex) => (
          <div key={face} className={styles.faceCard}>
            <div className={styles.faceCardHeader}>
              <span className={styles.faceLetter}>{face}</span>
              <span className={styles.faceName}>{FACE_LABELS[face]}</span>
            </div>
            <div
              className={styles.faceGrid}
              role="group"
              aria-label={`${FACE_LABELS[face]} face stickers`}
            >
              {faceStickers(stickers, face).map((color, cellIndex) => {
                const index = faceIndex * 9 + cellIndex;
                const row = Math.floor(cellIndex / 3) + 1;
                const column = (cellIndex % 3) + 1;
                return (
                  <button
                    key={cellIndex}
                    type="button"
                    className={styles.stickerButton}
                    style={{ backgroundColor: stickerColor(color) }}
                    onClick={() => onSetSticker(index, selectedColor)}
                    aria-label={`${face} face row ${row} column ${column}: currently ${colorName(
                      color,
                    )}; paint ${selectedColor}`}
                    disabled={disabled}
                  />
                );
              })}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
