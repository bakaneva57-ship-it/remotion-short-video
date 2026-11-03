import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./v4-plan.json";

// «Вторая» (30.10.2026), ролик v4: план и проверка scripts/plans/v4.py.
const PLAN = plan as unknown as NataPlan;
export const MONO4_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const Mono4: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
