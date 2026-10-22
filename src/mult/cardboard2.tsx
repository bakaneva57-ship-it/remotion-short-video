import React from "react";
import { Img, interpolate, staticFile } from "remotion";
import { REEL_FONT } from "../reel80/font";
import { NOISE, Paper, Tape, useCard, Wrap } from "./cardboard";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type Win = { readonly at: number; readonly until: number };
const F = { fontFamily: REEL_FONT } as const;

// «5 часов»: картонные часы с вращающимися стрелками
export const ClockCard: React.FC<Win & { readonly label: string }> = ({ at, until, label }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  return (
    <Wrap scale={c.scale} rot={-4} top={360}>
      <Paper color="#d9ad72" style={{ padding: "26px 44px 30px", ...F, textAlign: "center" }}>
        <div style={{ position: "relative", width: 250, height: 250, margin: "0 auto", borderRadius: "50%", background: "#f3e6cc", boxShadow: "inset 0 8px 0 rgba(0,0,0,0.15), 0 5px 0 #8a5f33" }}>
          <div style={{ position: "absolute", left: 122, top: 40, width: 8, height: 90, background: "#3b2410", borderRadius: 4, transformOrigin: "50% 100%", transform: `rotate(${c.t * 720}deg)` }} />
          <div style={{ position: "absolute", left: 120, top: 70, width: 12, height: 60, background: "#e03b2e", borderRadius: 6, transformOrigin: "50% 100%", transform: `rotate(${c.t * 60}deg)` }} />
          <div style={{ position: "absolute", left: 114, top: 114, width: 24, height: 24, borderRadius: "50%", background: "#3b2410" }} />
        </div>
        <div style={{ marginTop: 14, fontSize: 80, fontWeight: 900, color: "#b3261c" }}>{label}</div>
      </Paper>
    </Wrap>
  );
};

// Сканирование ноутбука: лупа ездит по экрану, бегут строки
export const ScanCard: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  const x = Math.sin(c.t * 4) * 120;
  return (
    <Wrap scale={c.scale} rot={3} top={360}>
      <Paper color="#6f7f94" depth="#3b4756" style={{ width: 620, padding: "26px 26px 34px", ...F }}>
        <div style={{ background: "#1c2430", borderRadius: 10, padding: "22px 26px", height: 200, position: "relative", overflow: "hidden" }}>
          {[0, 1, 2, 3, 4].map((i) => (
            <div key={i} style={{ height: 16, margin: "12px 0", width: `${40 + ((i * 37) % 50)}%`, background: i === 2 ? "#e03b2e" : "#7fc4ff", borderRadius: 8, opacity: 0.8 }} />
          ))}
          <div style={{ position: "absolute", left: 240 + x, top: 40, width: 120, height: 120, borderRadius: "50%", border: "14px solid #ffd23f", background: "rgba(255,255,255,0.12)" }} />
        </div>
        <div style={{ marginTop: 18, textAlign: "center", fontSize: 56, fontWeight: 900, color: "#fff4e0" }}>СКАНИРУЮ ДИСК…</div>
      </Paper>
    </Wrap>
  );
};

// Группы файлов: четыре картонные папки с весом
export const FolderGroups: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  const items = [
    { n: "СТАРЫЕ РЕНДЕРЫ", g: "12 ГБ", col: "#f2b134" },
    { n: "ДУБЛИКАТЫ", g: "3 ГБ", col: "#7fb069" },
    { n: "УСТАНОВЩИКИ", g: "6 ГБ", col: "#6aa6e0" },
    { n: "ФОТО 18+", g: "19 ГБ", col: "#e0616b" },
  ];
  return (
    <Wrap scale={c.scale} rot={-2} top={380}>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 22, width: 780, ...F }}>
        {items.map((it, i) => {
          const pop = interpolate(c.t, [0.15 + i * 0.12, 0.35 + i * 0.12], [0, 1], clamp);
          return (
            <div key={it.n} style={{ transform: `scale(${pop}) rotate(${i % 2 ? 3 : -3}deg)` }}>
              <Paper color={it.col} depth="rgba(0,0,0,0.35)" style={{ padding: "18px 14px", textAlign: "center" }}>
                <div style={{ fontSize: 38, fontWeight: 900, color: "#2b1b0a" }}>{it.n}</div>
                <div style={{ fontSize: 66, fontWeight: 900, color: "#fff4e0", textShadow: "0 5px 0 rgba(0,0,0,0.25)" }}>{it.g}</div>
              </Paper>
            </div>
          );
        })}
      </div>
    </Wrap>
  );
};

// Выбор группы: список с галочками
export const PickList: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  const rows = ["СТАРЫЕ РЕНДЕРЫ", "ДУБЛИКАТЫ", "УСТАНОВЩИКИ", "ФОТО 18+"];
  return (
    <Wrap scale={c.scale} rot={-3} top={370}>
      <Tape left="60px" rot={-5} />
      <Paper color="#f3e6cc" depth="#b9a37c" style={{ width: 720, padding: "30px 40px 34px", ...F }}>
        <div style={{ fontSize: 52, fontWeight: 900, color: "#3b2410", textAlign: "center" }}>КАКУЮ УДАЛИТЬ?</div>
        {rows.map((r, i) => (
          <div key={r} style={{ display: "flex", alignItems: "center", gap: 20, marginTop: 14, fontSize: 44, fontWeight: 800, color: "#3b2410" }}>
            <div style={{ width: 48, height: 48, border: "5px solid #3b2410", borderRadius: 8, textAlign: "center", lineHeight: "40px", color: "#e03b2e", fontSize: 50 }}>{c.t > 0.5 + i * 0.25 ? "✓" : ""}</div>
            {r}
          </div>
        ))}
      </Paper>
    </Wrap>
  );
};

// Закрытая папка «18+» (сильно размытый скрин + плашка): сами снимки не показываем
export const AdultFolder: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  return (
    <Wrap scale={c.scale} rot={2} top={380}>
      <Paper color="#e0616b" depth="#8f2a34" style={{ width: 640, padding: 22 }}>
        <div style={{ position: "relative", height: 330, borderRadius: 10, overflow: "hidden" }}>
          <Img src={staticFile("mult/res/oldfiles.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(26px) saturate(0.7) brightness(0.8)", transform: "scale(1.3)" }} />
          <div style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center", ...F, fontSize: 150, fontWeight: 900, color: "#fff4e0", textShadow: "0 8px 0 rgba(0,0,0,0.35)" }}>18+</div>
        </div>
      </Paper>
    </Wrap>
  );
};

// Тайная папка: папка залетает в «сейф» с замком
export const SecretFolder: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  const slide = interpolate(c.t, [0.2, 0.9], [-260, 0], clamp);
  const lock = c.t > 1.0;
  return (
    <Wrap scale={c.scale} rot={-3} top={390}>
      <div style={{ position: "relative", width: 620, height: 470, ...F }}>
        <div style={{ position: "absolute", left: 40, top: 160, width: 540, height: 300, borderRadius: 24, background: "#4b5563", boxShadow: "0 8px 0 #1f2937, 0 26px 30px rgba(0,0,0,0.45)" }}>
          <div style={{ position: "absolute", inset: 0, borderRadius: 24, backgroundImage: NOISE, mixBlendMode: "multiply", opacity: 0.5 }} />
          <div style={{ position: "absolute", left: 0, right: 0, top: 30, textAlign: "center", fontSize: 60, fontWeight: 900, color: "#ffd23f" }}>ТАЙНАЯ ПАПКА</div>
          <div style={{ position: "absolute", left: 245, top: 130, width: 50, height: 60, borderRadius: 10, background: "#ffd23f", boxShadow: "0 5px 0 #a8780a", display: lock ? "block" : "none" }} />
        </div>
        <div style={{ position: "absolute", left: 130, top: 20 + (1 - Math.max(0, 1 + slide / 260)) * 0, width: 360, height: 220, transform: `translateY(${slide + 120}px)`, borderRadius: 18, background: "linear-gradient(180deg,#ffd25a,#f2a91d)", boxShadow: "0 8px 0 #8a5f33", opacity: lock ? 0 : 1 }}>
          <div style={{ textAlign: "center", paddingTop: 70, fontSize: 80, fontWeight: 900, color: "#5a3500" }}>18+</div>
        </div>
      </div>
    </Wrap>
  );
};

// Реальное сообщение Клода из нашего случая (скрин) в картонной рамке
export const MessageCard: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  return (
    <Wrap scale={c.scale} rot={-3} top={390}>
      <Tape left="40px" rot={-6} />
      <Paper color="#d9ad72" style={{ padding: 22 }}>
        <Img src={staticFile("mult/res/msg.jpg")} style={{ width: 640, display: "block", borderRadius: 8 }} />
      </Paper>
    </Wrap>
  );
};

// Цифры «БЫЛО → СТАЛО»
export const BeforeAfter: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  const grow = interpolate(c.t, [0.35, 1.1], [13, 41], clamp);
  return (
    <Wrap scale={c.scale} rot={2} top={380}>
      <Paper color="#d9ad72" style={{ width: 760, padding: "28px 36px 32px", ...F }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 46, fontWeight: 900, color: "#3b2410" }}>
          <span>БЫЛО: 13 ГБ</span>
          <span style={{ color: "#1f7a3a" }}>СТАЛО: {Math.round(grow)} ГБ</span>
        </div>
        <div style={{ marginTop: 18, height: 74, borderRadius: 12, background: "#f3e6cc", boxShadow: "inset 0 5px 0 rgba(0,0,0,0.18)", overflow: "hidden" }}>
          <div style={{ width: `${(grow / 100) * 100}%`, height: "100%", background: "#2ecc71", boxShadow: "inset 0 -8px 0 rgba(0,0,0,0.2)" }} />
        </div>
        <div style={{ marginTop: 12, textAlign: "center", fontSize: 54, fontWeight: 900, color: "#1f7a3a" }}>+28 ГБ СВОБОДНО</div>
      </Paper>
    </Wrap>
  );
};

// Звезда «ГЕНИЙ!»
export const GeniusBadge: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  return (
    <Wrap scale={c.scale} rot={Math.sin(c.t * 8) * 6} top={360}>
      <Paper color="#ffd23f" depth="#a8780a" radius={40} style={{ padding: "4px 60px", ...F }}>
        <div style={{ fontSize: 170, fontWeight: 900, color: "#e03b2e", textShadow: "0 8px 0 rgba(0,0,0,0.2)" }}>ГЕНИЙ!</div>
      </Paper>
    </Wrap>
  );
};

// Призыв: гайд в описании + «сохрани»
export const CtaCard: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  const bounce = Math.abs(Math.sin(c.t * 6)) * 14;
  return (
    <Wrap scale={c.scale} rot={-2} top={370}>
      <Paper color="#e04a36" depth="#8e2418" radius={22} style={{ padding: "22px 50px 26px", ...F, textAlign: "center" }}>
        <div style={{ fontSize: 104, fontWeight: 900, color: "#fff4e0", textShadow: "0 8px 0 rgba(0,0,0,0.25)" }}>ГАЙД В ОПИСАНИИ</div>
        <div style={{ fontSize: 80, fontWeight: 900, color: "#ffd23f", transform: `translateY(${bounce}px)` }}>↓ СОХРАНИ ↓</div>
      </Paper>
    </Wrap>
  );
};

// «!!!» злой
export const AngryCard: React.FC<Win> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  return (
    <Wrap scale={c.scale} rot={Math.sin(c.t * 40) * 5} top={340}>
      <Paper color="#e03b2e" depth="#7a1f14" radius={28} style={{ padding: "0 70px", ...F }}>
        <div style={{ fontSize: 250, fontWeight: 900, color: "#fff4e0", textShadow: "0 8px 0 rgba(0,0,0,0.25)" }}>!!!</div>
      </Paper>
    </Wrap>
  );
};
