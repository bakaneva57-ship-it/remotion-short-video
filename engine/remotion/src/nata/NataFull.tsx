import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./full-plan.json";

// Целый ролик «как Ната» про Жана Филантропа. План собирается и проверяется по чек-листу скриптом
// scripts/plans/nata_full.py (время пересчитано на ролик без пауз public/nata/full-tight.mp4).
const PLAN = plan as unknown as NataPlan;
export const NATA_FULL_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const NataFull: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
