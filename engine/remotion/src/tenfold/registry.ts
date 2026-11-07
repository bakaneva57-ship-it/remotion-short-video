// Создаётся сам (scripts/plans/tenfold_lib.py → registry): планы партии tf-*.json → композиции Tenfold-<код>. Руками не править.
import type { TenfoldPlan } from "./TenfoldTalk";
import tf_advice from "./tf-advice.json";
import tf_boardgames from "./tf-boardgames.json";
import tf_feed from "./tf-feed.json";
import tf_results from "./tf-results.json";
import tf_scripts from "./tf-scripts.json";
import tf_skills from "./tf-skills.json";
import tf_tokens from "./tf-tokens.json";
import tf_trends from "./tf-trends.json";
import tf_week from "./tf-week.json";
import tf_wife from "./tf-wife.json";
export const TENFOLD_BATCH: { id: string; plan: TenfoldPlan }[] = [
  { id: "Tenfold-tf-advice", plan: tf_advice as unknown as TenfoldPlan },
  { id: "Tenfold-tf-boardgames", plan: tf_boardgames as unknown as TenfoldPlan },
  { id: "Tenfold-tf-feed", plan: tf_feed as unknown as TenfoldPlan },
  { id: "Tenfold-tf-results", plan: tf_results as unknown as TenfoldPlan },
  { id: "Tenfold-tf-scripts", plan: tf_scripts as unknown as TenfoldPlan },
  { id: "Tenfold-tf-skills", plan: tf_skills as unknown as TenfoldPlan },
  { id: "Tenfold-tf-tokens", plan: tf_tokens as unknown as TenfoldPlan },
  { id: "Tenfold-tf-trends", plan: tf_trends as unknown as TenfoldPlan },
  { id: "Tenfold-tf-week", plan: tf_week as unknown as TenfoldPlan },
  { id: "Tenfold-tf-wife", plan: tf_wife as unknown as TenfoldPlan },
];
