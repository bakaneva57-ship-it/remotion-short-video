import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./v5-plan.json";

// «Вторая» (30.10.2026), ролик v5: план и проверка scripts/plans/v5.py.
const PLAN = plan as unknown as NataPlan;
export const MONO5_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const Mono5: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
