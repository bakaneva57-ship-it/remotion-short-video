import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./t3-plan.json";

// «Третья» (31.10.2026), ролик 3: план и проверка scripts/plans/t3.py.
const PLAN = plan as unknown as NataPlan;
export const T3_FRAMES = Math.max(30, Math.round(PLAN.end * NATA_FPS));

export const T3: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
