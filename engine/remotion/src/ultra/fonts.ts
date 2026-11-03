import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadUnbounded } from "@remotion/google-fonts/Unbounded";

const montserrat = loadMontserrat("normal", {
  weights: ["800", "900"],
  subsets: ["cyrillic", "latin"],
});
const unbounded = loadUnbounded("normal", {
  weights: ["700", "900"],
  subsets: ["cyrillic", "latin"],
});

export const BIG_FONT = montserrat.fontFamily;
export const SMALL_FONT = unbounded.fontFamily;
