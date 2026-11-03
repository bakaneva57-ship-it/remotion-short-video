import React from "react";
import { FlowScene, MemeStage, TitleStage } from "./Scene3D";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { FontGate } from "./Fonts";
import { Bar, Card, FacesCtx, EMOJI, Icon, Pill, RED, Sel, Words, prog, useT, Ev, Props } from "./Overlay";

const Row: React.FC<{ ic: string; text: string; at: number; bad?: boolean }> = ({ ic, text, at, bad }) => {
  const { s } = useT();
  const p = prog(s, at, at + 0.25);
  return (
    <div
      style={{
        display: p > 0 ? "flex" : "none",
        alignItems: "center",
        gap: 18,
        marginTop: 10,
        padding: "12px 22px",
        borderRadius: 20,
        background: bad ? "rgba(255,90,79,.2)" : "rgba(20,18,16,.1)",
        opacity: p,
        transform: `translateX(${(1 - p) * 40}px)`,
      }}
    >
      <span style={{ fontFamily: EMOJI, fontSize: 34 }}>{ic}</span>
      <span style={{ fontSize: 34, fontWeight: 700 }}>{text}</span>
    </div>
  );
};

const Arrow: React.FC<{ at: number }> = ({ at }) => {
  const { s } = useT();
  return <div style={{ fontSize: 30, color: "#9b9488", margin: "4px 0 0 40px", opacity: prog(s, at, at + 0.2) }}>↓</div>;
};

export const Overlay2: React.FC<Props> = ({ ev, faces = [] }) => {
  const n = ev.nuance, c = ev.copy, f = ev.flow, v = ev.first, b = ev.bad, x = ev.fix;
  return (
    <FacesCtx.Provider value={faces}>
    <FontGate>
    <AbsoluteFill>
      <Card at={n.t.a} end={n.end} top={100}>
        <Icon>🧠</Icon>
        <div style={{ fontSize: 66, fontWeight: 800, lineHeight: 1 }}>Нюанс №1</div>
        <Row ic="🎞️" text="нет скиллов монтажа" at={n.t.skills} />
        <Row ic="❓" text="как делать правильно" at={n.t.how} />
        <Row ic="✨" text="какие эффекты" at={n.t.fx} />
      </Card>
      <Card at={n.t.hard} end={n.end} top={610}>
        <div style={{ fontSize: 44, fontWeight: 700 }}>
          круто <Sel at={n.t.hard + 0.1}>навряд ли</Sel> получится
        </div>
      </Card>

      <Card at={c.t.calm} end={c.end} top={110}>
        <div style={{ fontSize: 40, fontWeight: 700 }}>
          Не расстраивайтесь <span style={{ fontFamily: EMOJI }}>🙂</span>
        </div>
      </Card>
      <Card at={c.t.sol} end={c.end} top={290}>
        <Icon>🙏</Icon>
        <div style={{ fontSize: 40, fontWeight: 700 }}>решение —</div>
        <div style={{ fontSize: 76, fontWeight: 800 }}>
          <Sel at={c.t.holy}>святой копипаст</Sel>
        </div>
      </Card>

      <FlowScene t={f.t} end={f.end} />
      <TitleStage t0={0} t1={2.5} icon="⚠️" title="Нюанс №1" sub="про скиллы монтажа" />
      <MemeStage t0={n.t.hard - 0.1} t1={9.45} file="34_expect.mp4" caption="Круто — навряд ли" w={720} ry={-8} accent="#E5352B" />
      <MemeStage t0={c.t.sol - 0.1} t1={c.end} file="37_bible.mp4" caption="Святой копипаст" w={520} ry={10} accent="#EC7AB2" />
      <MemeStage t0={b.t.off - 0.2} t1={b.end} file="f_monkey.mp4" caption="Не впопад" w={520} ry={-8} accent="#E5352B" />

      <Card at={v.t.a} end={v.end} top={120}>
        <Icon>🎬</Icon>
        <Words size={52} items={[["Первая", v.t.a], ["версия", v.t.b]]} />
      </Card>

      <Card at={b.t.a} end={b.end} top={110}>
        <Icon>👎</Icon>
        <Row ic="😐" text="не очень круто" at={b.t.a} bad />
        <Row ic="📋" text="шаблонно" at={b.t.tpl} bad />
        <Row ic="🌀" text="странно" at={b.t.odd} bad />
        <Row ic="🙈" text="не впопад" at={b.t.off} bad />
      </Card>

      <Card at={x.t.a} end={x.end} top={130}>
        <Icon>🛠️</Icon>
        <div style={{ fontSize: 56, fontWeight: 800 }}>
          Как я <Sel at={x.t.fix}>исправила</Sel>
        </div>
      </Card>
    </AbsoluteFill>
    </FontGate>
    </FacesCtx.Provider>
  );
};
