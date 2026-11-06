// Создаётся сам (scripts/plans/tenfold_lib.py → registry): планы партии tf-*.json → композиции Tenfold-<код>. Руками не править.
import type { TenfoldPlan } from "./TenfoldTalk";
import tf_skills from "./tf-skills.json";
export const TENFOLD_BATCH: { id: string; plan: TenfoldPlan }[] = [
  { id: "Tenfold-tf-skills", plan: tf_skills as unknown as TenfoldPlan },
];
