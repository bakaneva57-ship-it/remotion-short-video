import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./t2-plan.json";

// «Третья» (31.10.2026), ролик 2: план и проверка scripts/plans/t2.py.
const PLAN = plan as unknown as NataPlan;
export const T2_FRAMES = Math.max(30, Math.round(PLAN.end * NATA_FPS));

export const T2: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
