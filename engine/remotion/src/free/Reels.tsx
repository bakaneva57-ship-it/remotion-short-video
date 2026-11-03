import React from "react";
import { FreePlan, FreeReel, FREE_FPS } from "./FreeReel";
import f1 from "./f1-plan.json";
import s1 from "./s1-plan.json";
import h1 from "./h1-plan.json";
import k1 from "./k1-plan.json";
import l1 from "./l1-plan.json";

// Свободные эксперименты 31.10.2026. Планы: scripts/plans/free_*.py
export const F1_PLAN = f1 as unknown as FreePlan;
export const F1_FRAMES = Math.max(30, Math.round(F1_PLAN.end * FREE_FPS));
export const F1: React.FC = () => <FreeReel plan={F1_PLAN} />;

export const S1_PLAN = s1 as unknown as FreePlan;
export const S1_FRAMES = Math.max(30, Math.round(S1_PLAN.end * FREE_FPS));
export const S1: React.FC = () => <FreeReel plan={S1_PLAN} />;

export const H1_PLAN = h1 as unknown as FreePlan;
export const H1_FRAMES = Math.max(30, Math.round(H1_PLAN.end * FREE_FPS));
export const H1: React.FC = () => <FreeReel plan={H1_PLAN} />;

export const K1_PLAN = k1 as unknown as FreePlan;
export const K1_FRAMES = Math.max(30, Math.round(K1_PLAN.end * FREE_FPS));
export const K1: React.FC = () => <FreeReel plan={K1_PLAN} />;
export const L1_PLAN = l1 as unknown as FreePlan;
export const L1_FRAMES = Math.max(30, Math.round(L1_PLAN.end * FREE_FPS));
export const L1: React.FC = () => <FreeReel plan={L1_PLAN} />;
