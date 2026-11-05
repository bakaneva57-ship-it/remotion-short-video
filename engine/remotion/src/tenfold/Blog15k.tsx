// «Блог на 15 000, который заблокировали» в стиле «как Тенфолд Марк» (5.11.2026). План: scripts/plans/tenfold_blog.py.
import React from "react";
import plan from "./blog-15k.json";
import { TenfoldTalk, tenfoldFrames, type TenfoldPlan } from "./TenfoldTalk";

export const BLOG_FRAMES = tenfoldFrames(plan as unknown as TenfoldPlan);
export const Blog15k: React.FC = () => <TenfoldTalk plan={plan as unknown as TenfoldPlan} />;
