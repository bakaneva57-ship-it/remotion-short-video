import React from "react";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

// Минимум текста: одно ключевое слово или короткая фраза и маленькая подпись.
export const KeywordCard: React.FC<{
  readonly word: string;
  readonly hint?: string;
}> = ({ word, hint }) => {
  const bar = useAppear(3);
  const hintAppear = useAppear(9);

  return (
    <CardShell>
      <div style={{ fontSize: 104, lineHeight: 1.05, letterSpacing: "-0.01em" }}>
        {word}
      </div>
      <div
        style={{
          width: 140 * bar,
          height: 10,
          borderRadius: 5,
          backgroundColor: COLORS.accent,
          marginTop: 28,
        }}
      />
      {hint ? (
        <div
          style={{
            fontSize: 44,
            color: COLORS.muted,
            marginTop: 22,
            opacity: hintAppear,
          }}
        >
          {hint}
        </div>
      ) : null}
    </CardShell>
  );
};
