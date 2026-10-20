import { Caption } from "@remotion/captions";

export type CaptionWord = {
  readonly text: string;
  readonly fromMs: number;
  readonly toMs: number;
};

export type CaptionGroup = {
  readonly words: readonly CaptionWord[];
  readonly startMs: number;
  readonly endMs: number;
};

const SENTENCE_END = /[.?!…]$/;
const MAX_GAP_MS = 600;
const TAIL_MS = 150;

// Режет слова на короткие группы (до maxWords слов): новая группа начинается
// после конца предложения, после заметной паузы или когда набралось maxWords слов.
export const buildGroups = (
  captions: readonly Caption[],
  maxWords = 3,
): readonly CaptionGroup[] => {
  const groups: CaptionWord[][] = [];
  let current: CaptionWord[] = [];

  for (const caption of captions) {
    const text = caption.text.trim();
    if (!text) {
      continue;
    }

    const word: CaptionWord = { text, fromMs: caption.startMs, toMs: caption.endMs };
    const previous = current[current.length - 1];
    const startNew =
      previous !== undefined &&
      (current.length >= maxWords ||
        SENTENCE_END.test(previous.text) ||
        word.fromMs - previous.toMs > MAX_GAP_MS);

    if (startNew) {
      groups.push(current);
      current = [];
    }
    current.push(word);
  }
  if (current.length > 0) {
    groups.push(current);
  }

  return groups.map((words, index) => {
    const startMs = words[0].fromMs;
    const lastEnd = words[words.length - 1].toMs + TAIL_MS;
    const next = groups[index + 1];
    const endMs = next ? Math.min(lastEnd, next[0].fromMs) : lastEnd;
    return { words, startMs, endMs: Math.max(endMs, startMs + 200) };
  });
};
