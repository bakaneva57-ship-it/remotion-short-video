import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./b1-plan.json";

// Партия 28.10 №1: «навайбкодила мультик брату через Claude Code». План и проверка чек-листа: scripts/plans/b1.py.
const PLAN = plan as unknown as NataPlan;
export const B1_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const B1: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
