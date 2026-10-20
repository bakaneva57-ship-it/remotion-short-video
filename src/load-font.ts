import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";

const { fontFamily, waitUntilDone } = loadMontserrat("normal", {
  weights: ["900"],
  subsets: ["cyrillic", "latin"],
});

export const CaptionFont = fontFamily;

export const loadFont = async (): Promise<void> => {
  await waitUntilDone();
};
