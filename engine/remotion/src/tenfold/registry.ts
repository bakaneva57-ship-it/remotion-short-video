// Создаётся сам (scripts/plans/tenfold_lib.py → registry): планы партии tf-*.json → композиции Tenfold-<код>. Руками не править.
import type { TenfoldPlan } from "./TenfoldTalk";
import tf_feed from "./tf-feed.json";
import tf_results from "./tf-results.json";
import tf_skills from "./tf-skills.json";
import tf_trends from "./tf-trends.json";
export const TENFOLD_BATCH: { id: string; plan: TenfoldPlan }[] = [
  { id: "Tenfold-tf-feed", plan: tf_feed as unknown as TenfoldPlan },
  { id: "Tenfold-tf-results", plan: tf_results as unknown as TenfoldPlan },
  { id: "Tenfold-tf-skills", plan: tf_skills as unknown as TenfoldPlan },
  { id: "Tenfold-tf-trends", plan: tf_trends as unknown as TenfoldPlan },
];
