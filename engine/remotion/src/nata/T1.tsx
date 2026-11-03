import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./t1-plan.json";

// «Третья» (31.10.2026), ролик 1: план и проверка scripts/plans/t1.py.
const PLAN = plan as unknown as NataPlan;
export const T1_FRAMES = Math.max(30, Math.round(PLAN.end * NATA_FPS));

export const T1: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
