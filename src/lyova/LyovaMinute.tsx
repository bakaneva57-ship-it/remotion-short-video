import React from "react";
import dialogJson from "../data/lyova-minute-dialog.json";
import { buildShots } from "./data";
import { LyovaScene } from "./Lyova";
import { MINUTE_PLAN, OPENING, TAIL } from "./plan-minute";

const FPS = 30;
const SHOTS = buildShots(MINUTE_PLAN, dialogJson, OPENING, TAIL);
export const LYOVA_MINUTE_FRAMES = Math.ceil(SHOTS[SHOTS.length - 1].to * FPS);

// Мультик на минуту: сцены A и C сводного сценария (Макс плачет, Гремлин, эвакуатор учит тормозить), музыка на фоне 5,5%.
export const LyovaMinute: React.FC = () => (
  <LyovaScene shots={SHOTS} dialog={dialogJson} audio="lyova/minute.wav" lead={OPENING.sec} music="lyova/music-kidding.mp3" />
);
