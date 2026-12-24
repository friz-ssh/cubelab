"use client";

import { useRef, useState } from "react";

import {
  API_URL,
  SOLVED_STICKERS,
  getScramble,
  solveStickers,
  validateStickers,
  type SolveResponse,
} from "@/lib/api";
import type { FaceLetter } from "@/lib/cubeDisplay";

import { Cube3D } from "./Cube3D";
import { StepPlayer } from "./StepPlayer";
import { StickerEditor } from "./StickerEditor";
import styles from "./workbench.module.css";

interface StageSummary {
  name: string;
  count: number;
}

interface Timeline {
  id: number;
  moves: string[];
  frames: string[];
  stageByMove: string[];
  stageSummaries: StageSummary[];
  finalStickers: string;
  solved: boolean;
}

function buildTimeline(response: SolveResponse, id: number): Timeline {
  const moves: string[] = [];
  const frames: string[] = [];
  const stageByMove: string[] = [];
  const stageSummaries: StageSummary[] = [];

  for (const stage of response.stages) {
    stageSummaries.push({ name: stage.name, count: stage.moves.length });
    stage.moves.forEach((move, index) => {
      moves.push(move);
      frames.push(stage.frames[index] ?? stage.final_stickers);
      stageByMove.push(stage.name);
    });
  }

  return {
    id,
    moves,
    frames,
    stageByMove,
    stageSummaries,
    finalStickers: response.final_stickers,
    solved: response.solved,
  };
}

function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : "Something went wrong";
}

type BusyAction = "scramble" | "solve" | "validate" | null;

export function Workbench() {
  const [stickers, setStickers] = useState(SOLVED_STICKERS);
  const [timeline, setTimeline] = useState<Timeline | null>(null);
  const [step, setStep] = useState(0);
  const [busy, setBusy] = useState<BusyAction>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [scrambleAlgorithm, setScrambleAlgorithm] = useState("");
  const timelineIdRef = useRef(0);

  const displayedStickers =
    timeline && step > 0
      ? (timeline.frames[step - 1] ?? timeline.finalStickers)
      : stickers;
  const isBusy = busy !== null;

  async function handleScramble() {
    setBusy("scramble");
    setError(null);
    setNotice(null);
    try {
      const result = await getScramble(20);
      setStickers(result.stickers);
      setScrambleAlgorithm(result.algorithm);
      setTimeline(null);
      setStep(0);
      setNotice("Scramble loaded. Press Solve to load the CFOP frames.");
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setBusy(null);
    }
  }

  async function handleSolve() {
    const input = displayedStickers;
    setBusy("solve");
    setError(null);
    setNotice(null);
    try {
      const response = await solveStickers(input);
      timelineIdRef.current += 1;
      setStickers(input);
      setTimeline(buildTimeline(response, timelineIdRef.current));
      setStep(0);
      setNotice(
        response.solved
          ? "Cube fully solved."
          : "Cross + F2L solved. OLL/PLL stages are not implemented yet.",
      );
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setBusy(null);
    }
  }

  async function handleValidate() {
    const input = displayedStickers;
    setBusy("validate");
    setError(null);
    setNotice(null);
    try {
      await validateStickers(input);
      setNotice("Cube state is legal.");
    } catch (caught) {
      setError(errorMessage(caught));
    } finally {
      setBusy(null);
    }
  }

  function handleReset() {
    setStickers(SOLVED_STICKERS);
    setTimeline(null);
    setStep(0);
    setScrambleAlgorithm("");
    setError(null);
    setNotice("Reset to solved.");
  }

  function handleSetSticker(index: number, color: FaceLetter) {
    const base = displayedStickers;
    const next = `${base.slice(0, index)}${color}${base.slice(index + 1)}`;
    setStickers(next);
    setTimeline(null);
    setStep(0);
    setScrambleAlgorithm("");
    setError(null);
    setNotice(null);
  }

  return (
    <main className={styles.shell}>
      <header className={styles.header}>
        <div>
          <p className={styles.eyebrow}>CubeLab</p>
          <h1 className={styles.title}>Web workbench</h1>
          <p className={styles.subtitle}>
            Edit 54 stickers, scramble, solve Cross + F2L, and step through the
            frames returned by the Python API. Cube logic stays in{" "}
            <code>packages/cubecore</code>.
          </p>
        </div>
        <code className={styles.apiBadge} title="Configured API URL">
          {API_URL}
        </code>
      </header>

      <section className={styles.actions} aria-label="Cube actions">
        <div className={styles.buttonRow}>
          <button
            type="button"
            className={styles.button}
            onClick={handleScramble}
            disabled={isBusy}
          >
            {busy === "scramble" ? "Scrambling…" : "Scramble"}
          </button>
          <button
            type="button"
            className={`${styles.button} ${styles.primaryButton}`}
            onClick={handleSolve}
            disabled={isBusy}
          >
            {busy === "solve" ? "Solving…" : "Solve"}
          </button>
          <button
            type="button"
            className={styles.button}
            onClick={handleValidate}
            disabled={isBusy}
          >
            {busy === "validate" ? "Checking…" : "Validate"}
          </button>
          <button
            type="button"
            className={styles.button}
            onClick={handleReset}
            disabled={isBusy}
          >
            Reset solved
          </button>
        </div>

        {scrambleAlgorithm ? (
          <p className={styles.scrambleBox}>
            Scramble: <code>{scrambleAlgorithm}</code>
          </p>
        ) : null}
        {error ? (
          <p className={styles.errorBanner} role="alert">
            {error}
          </p>
        ) : null}
        {notice ? (
          <p className={styles.noticeBanner} role="status">
            {notice}
          </p>
        ) : null}
      </section>

      <div className={styles.layout}>
        <div className={styles.leftColumn}>
          <section className={styles.panel} aria-label="3D cube preview">
            <div className={styles.panelHeader}>
              <div>
                <h2 className={styles.panelTitle}>3D preview</h2>
                <p className={styles.hint}>
                  Colors update as you step through solution frames.
                </p>
              </div>
              {timeline ? (
                <span className={styles.stageBadge}>
                  {step === 0 ? "Start" : `Step ${step}`}
                </span>
              ) : null}
            </div>
            <Cube3D stickers={displayedStickers} />
          </section>

          <StepPlayer
            key={timeline?.id ?? 0}
            moves={timeline?.moves ?? []}
            stageByMove={timeline?.stageByMove ?? []}
            step={step}
            onStepChange={setStep}
            disabled={isBusy}
          />

          {timeline ? (
            <section
              className={`${styles.panel} ${styles.solutionSummary}`}
              aria-label="Current solution"
            >
              <div>
                <h2 className={styles.panelTitle}>Current solution</h2>
                <p className={styles.hint}>
                  {timeline.solved
                    ? "Cube fully solved."
                    : "Cross + F2L solved (OLL/PLL pending)."}
                </p>
              </div>
              <div className={styles.stageList}>
                {timeline.stageSummaries.map((stage) => (
                  <span key={stage.name} className={styles.stageChip}>
                    {stage.name}: {stage.count}{" "}
                    {stage.count === 1 ? "move" : "moves"}
                  </span>
                ))}
              </div>
            </section>
          ) : null}
        </div>

        <div className={styles.rightColumn}>
          <StickerEditor
            stickers={displayedStickers}
            onSetSticker={handleSetSticker}
            disabled={isBusy}
          />
        </div>
      </div>

      <footer className={styles.footer}>
        All cube logic (moves, validation, cross, F2L) runs in{" "}
        <code>packages/cubecore</code> via <code>apps/api</code>.
      </footer>
    </main>
  );
}
