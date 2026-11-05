// «Лайфхак Opus 5.5» в стиле «как Тенфолд Марк» (5.11.2026). План: scripts/plans/tenfold_opus.py.
import React from "react";
import plan from "./opus-lifehack.json";
import { TenfoldTalk, tenfoldFrames, type TenfoldPlan } from "./TenfoldTalk";

export const OPUS_FRAMES = tenfoldFrames(plan as unknown as TenfoldPlan);
export const OpusLifehack: React.FC = () => <TenfoldTalk plan={plan as unknown as TenfoldPlan} />;
