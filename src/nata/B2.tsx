import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./b2-plan.json";

// Партия 28.10 №2. План и проверка чек-листа: scripts/plans/b2.py.
const PLAN = plan as unknown as NataPlan;
export const B2_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const B2: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
