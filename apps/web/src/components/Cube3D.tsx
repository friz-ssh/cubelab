"use client";

import { useRef, useState, type PointerEvent as ReactPointerEvent } from "react";

import {
  FACE_ORDER,
  faceStickers,
  stickerColor,
  type FaceLetter,
} from "@/lib/cubeDisplay";

import styles from "./workbench.module.css";

interface Cube3DProps {
  stickers: string;
}

interface Rotation {
  x: number;
  y: number;
}

interface DragState {
  pointerId: number;
  startX: number;
  startY: number;
  rotationX: number;
  rotationY: number;
}

const DEFAULT_ROTATION: Rotation = { x: -22, y: -32 };

const FACE_CLASS: Record<FaceLetter, string> = {
  U: styles.faceU ?? "",
  R: styles.faceR ?? "",
  F: styles.faceF ?? "",
  D: styles.faceD ?? "",
  L: styles.faceL ?? "",
  B: styles.faceB ?? "",
};

export function Cube3D({ stickers }: Cube3DProps) {
  const [rotation, setRotation] = useState<Rotation>(DEFAULT_ROTATION);
  const dragRef = useRef<DragState | null>(null);

  function handlePointerDown(event: ReactPointerEvent<HTMLDivElement>) {
    event.currentTarget.setPointerCapture(event.pointerId);
    dragRef.current = {
      pointerId: event.pointerId,
      startX: event.clientX,
      startY: event.clientY,
      rotationX: rotation.x,
      rotationY: rotation.y,
    };
  }

  function handlePointerMove(event: ReactPointerEvent<HTMLDivElement>) {
    const drag = dragRef.current;
    if (!drag || drag.pointerId !== event.pointerId) {
      return;
    }
    const nextX = Math.max(
      -80,
      Math.min(80, drag.rotationX - (event.clientY - drag.startY) * 0.45),
    );
    const nextY = drag.rotationY + (event.clientX - drag.startX) * 0.45;
    setRotation({ x: nextX, y: nextY });
  }

  function endDrag(event: ReactPointerEvent<HTMLDivElement>) {
    if (dragRef.current?.pointerId !== event.pointerId) {
      return;
    }
    dragRef.current = null;
    if (event.currentTarget.hasPointerCapture(event.pointerId)) {
      event.currentTarget.releasePointerCapture(event.pointerId);
    }
  }

  return (
    <div className={styles.cubeStage}>
      <div
        className={styles.cubeViewport}
        role="img"
        aria-label="Interactive 3D cube preview. Drag to rotate."
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={endDrag}
        onPointerCancel={endDrag}
      >
        <div
          className={styles.cube}
          style={{
            transform: `rotateX(${rotation.x}deg) rotateY(${rotation.y}deg)`,
          }}
          aria-hidden="true"
        >
          {FACE_ORDER.map((face) => (
            <div key={face} className={`${styles.face} ${FACE_CLASS[face]}`}>
              {faceStickers(stickers, face).map((color, index) => (
                <span
                  key={index}
                  className={styles.sticker}
                  style={{ backgroundColor: stickerColor(color) }}
                />
              ))}
            </div>
          ))}
        </div>
      </div>
      <div className={styles.cubeToolbar}>
        <span className={styles.cubeHint}>Drag the cube to inspect all faces.</span>
        <button
          type="button"
          className={styles.viewButton}
          onClick={() => setRotation(DEFAULT_ROTATION)}
        >
          Reset view
        </button>
      </div>
    </div>
  );
}
