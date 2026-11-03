import React from "react";
import { NATA_FPS, NataPlan, NataReel } from "./kit";
import plan from "./v2-plan.json";

// «Вторая» (30.10.2026): монолог про ИИ-агентов и конфликты, голубые плашки. План и проверка: scripts/plans/v2.py.
const PLAN = plan as unknown as NataPlan;
export const V2_FRAMES = Math.round(PLAN.end * NATA_FPS);

export const Vtoraya: React.FC<{ readonly draft?: boolean }> = () => <NataReel plan={PLAN} />;
