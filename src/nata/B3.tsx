import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./b3-plan.json";

// Партия 28.10 №3. План и проверка чек-листа: scripts/plans/b3.py.
const PLAN = plan as unknown as NataPlan;
export const B3_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const B3: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
