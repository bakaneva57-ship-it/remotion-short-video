import React from "react";
import dialogJson from "../data/lyova-full-dialog.json";
import { buildShots } from "./data";
import { LyovaScene } from "./Lyova";
import { GARAGE_OPENING, GARAGE_PLAN } from "./plan-garage";
import { FULL_TAIL, PART2_PLAN } from "./plan-part2";

const FPS = 30;
// Полный мультик: «Гараж» (сцены 1-3, 9 реплик) + вторая часть (сцены 3-10, 38 реплик), одна озвучка и один диалог.
const SHOTS = buildShots([...GARAGE_PLAN, ...PART2_PLAN], dialogJson, GARAGE_OPENING, FULL_TAIL);
export const LYOVA_FULL_FRAMES = Math.ceil(SHOTS[SHOTS.length - 1].to * FPS);

export const LyovaFull: React.FC = () => (
  <LyovaScene shots={SHOTS} dialog={dialogJson} audio="lyova/full.wav" lead={GARAGE_OPENING.sec} music="lyova/music-comical.mp3" />
);
