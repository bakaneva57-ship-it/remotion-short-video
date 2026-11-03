import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./v3-plan.json";

// «Вторая» (30.10.2026), ролик v3: план и проверка scripts/plans/v3.py.
const PLAN = plan as unknown as NataPlan;
export const MONO3_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const Mono3: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
