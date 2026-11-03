import { Caption } from "@remotion/captions";

export type PhraseWord = {
  readonly text: string;
  readonly fromMs: number;
  readonly toMs: number;
};

// Фраза на экране: маленькая верхняя строка и крупная нижняя, как "one of the biggest / Productivity hack".
export type Phrase = {
  readonly small: readonly PhraseWord[];
  readonly big: readonly PhraseWord[];
  readonly startMs: number;
  readonly endMs: number;
};

const SENTENCE_END = /[.?!…]$/;
const SOFT_BREAK = /[,;:—]$/;
const MAX_GAP_MS = 500;
const TAIL_MS = 400;

// Режет речь на фразы: после конца предложения, после запятой (если уже набралось 3 слова),
// после паузы или когда набралось maxWords слов.
export const buildPhrases = (
  captions: readonly Caption[],
  maxWords = 6,
): readonly Phrase[] => {
  const groups: PhraseWord[][] = [];
  let current: PhraseWord[] = [];

  for (const caption of captions) {
    const text = caption.text.trim();
    if (!text) {
      continue;
    }

    const word: PhraseWord = { text, fromMs: caption.startMs, toMs: caption.endMs };
    const previous = current[current.length - 1];
    const startNew =
      previous !== undefined &&
      (current.length >= maxWords ||
        SENTENCE_END.test(previous.text) ||
        (SOFT_BREAK.test(previous.text) && current.length >= 3) ||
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
    const smallCount = words.length <= 2 ? 0 : Math.floor(words.length / 2);
    const startMs = words[0].fromMs;
    const lastEnd = words[words.length - 1].toMs + TAIL_MS;
    const next = groups[index + 1];
    const endMs = next ? Math.min(lastEnd, next[0].fromMs + 150) : lastEnd;
    return {
      small: words.slice(0, smallCount),
      big: words.slice(smallCount),
      startMs,
      endMs: Math.max(endMs, startMs + 400),
    };
  });
};
