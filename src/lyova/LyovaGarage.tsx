import React from "react";
import dialogJson from "../data/lyova-garage-dialog.json";
import { buildShots } from "./data";
import { LyovaScene } from "./Lyova";
import { GARAGE_OPENING, GARAGE_PLAN, GARAGE_TAIL } from "./plan-garage";

const FPS = 30;
const SHOTS = buildShots(GARAGE_PLAN, dialogJson, GARAGE_OPENING, GARAGE_TAIL);
export const LYOVA_GARAGE_FRAMES = Math.ceil(SHOTS[SHOTS.length - 1].to * FPS);

// Сцена «Гараж» по сценарию v2: рассказчик, Макс, мама; голоса из «Трёх котов», музыка тихо фоном.
export const LyovaGarage: React.FC = () => (
  <LyovaScene shots={SHOTS} dialog={dialogJson} audio="lyova/garage.wav" lead={GARAGE_OPENING.sec} music="lyova/music-comical.mp3" />
);
