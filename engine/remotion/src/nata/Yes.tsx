import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./yes-plan.json";

// «Yes» (30.10.2026): монолог про блокировку Claude Code. План и проверка чек-листа: scripts/plans/yes.py.
const PLAN = plan as unknown as NataPlan;
export const YES_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const Yes: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
