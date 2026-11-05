// Проба копипаста «как Тенфолд Марк» на клипе пользователя (Пусан, 5.11.2026). План: scripts/plans/tenfold_test.py.
import React from "react";
import plan from "./tenfold-test.json";
import { TenfoldTalk, tenfoldFrames, type TenfoldPlan } from "./TenfoldTalk";

export const TENFOLD_TEST_FRAMES = tenfoldFrames(plan as unknown as TenfoldPlan);
export const TenfoldTest: React.FC = () => <TenfoldTalk plan={plan as unknown as TenfoldPlan} />;
