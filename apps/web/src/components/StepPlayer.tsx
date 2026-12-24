"use client";

import { useEffect, useState } from "react";

import styles from "./workbench.module.css";

interface StepPlayerProps {
  moves: string[];
  stageByMove: string[];
  step: number;
  onStepChange: (step: number) => void;
  disabled?: boolean;
}

export function StepPlayer({
  moves,
  stageByMove,
  step,
  onStepChange,
  disabled = false,
}: StepPlayerProps) {
  const [playing, setPlaying] = useState(false);
  const [speedMs, setSpeedMs] = useState(500);
  const total = moves.length;
  const hasMoves = total > 0;

  useEffect(() => {
    if (!playing || disabled || step >= total) {
      return;
    }
    const timer = window.setTimeout(() => {
      const next = step + 1;
      onStepChange(next);
      if (next >= total) {
        setPlaying(false);
      }
    }, speedMs);
    return () => window.clearTimeout(timer);
  }, [playing, disabled, step, total, speedMs, onStepChange]);

  const currentStage = step > 0 ? stageByMove[step - 1] : undefined;
  const isAtEnd = step >= total;

  function handlePlay() {
    if (!hasMoves) {
      return;
    }
    if (!playing && isAtEnd) {
      onStepChange(0);
    }
    setPlaying((value) => !value);
  }

  return (
    <section className={styles.panel} aria-label="Solution player">
      <div className={styles.playerHeader}>
        <div>
          <h2 className={styles.panelTitle}>Step player</h2>
          <p className={styles.hint} aria-live="polite">
            {hasMoves
              ? step === 0
                ? "Start state. Press play or step forward."
                : `Move ${step} of ${total}: ${moves[step - 1] ?? ""}`
              : "Solve the cube to load frames here."}
          </p>
        </div>
        <div className={styles.playerStatus}>
          {currentStage ? (
            <span className={styles.stageBadge}>{currentStage}</span>
          ) : null}
          <span className={styles.stepLabel}>
            {step}/{total}
          </span>
        </div>
      </div>

      <input
        className={styles.range}
        type="range"
        min={0}
        max={total}
        value={Math.min(step, total)}
        onChange={(event) => onStepChange(Number(event.target.value))}
        disabled={!hasMoves || disabled}
        aria-label="Solution step"
      />

      <div className={styles.playerControls}>
        <div className={styles.buttonRow}>
          <button
            type="button"
            className={styles.controlButton}
            onClick={() => {
              setPlaying(false);
              onStepChange(0);
            }}
            disabled={!hasMoves || disabled || step === 0}
            aria-label="First frame"
          >
            ⏮
          </button>
          <button
            type="button"
            className={styles.controlButton}
            onClick={() => {
              setPlaying(false);
              onStepChange(step - 1);
            }}
            disabled={!hasMoves || disabled || step === 0}
            aria-label="Previous move"
          >
            ◀
          </button>
          <button
            type="button"
            className={styles.playButton}
            onClick={handlePlay}
            disabled={!hasMoves || disabled}
            aria-label={playing ? "Pause" : "Play"}
          >
            {playing ? "❚❚ Pause" : "▶ Play"}
          </button>
          <button
            type="button"
            className={styles.controlButton}
            onClick={() => {
              setPlaying(false);
              onStepChange(step + 1);
            }}
            disabled={!hasMoves || disabled || isAtEnd}
            aria-label="Next move"
          >
            ▶
          </button>
          <button
            type="button"
            className={styles.controlButton}
            onClick={() => {
              setPlaying(false);
              onStepChange(total);
            }}
            disabled={!hasMoves || disabled || isAtEnd}
            aria-label="Last frame"
          >
            ⏭
          </button>
        </div>

        <label className={styles.speedControl}>
          Speed
          <select
            value={speedMs}
            onChange={(event) => setSpeedMs(Number(event.target.value))}
            disabled={!hasMoves || disabled}
          >
            <option value={250}>Fast</option>
            <option value={500}>Normal</option>
            <option value={900}>Slow</option>
          </select>
        </label>
      </div>
    </section>
  );
}
