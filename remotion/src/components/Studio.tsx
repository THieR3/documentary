// "Studio" set: a podcast-style room drawn in layers, so that a presenter filmed separately (green screen or
// AI-matted) can be composited between the back wall and the table.
//   back wall (slats, shelf, bokeh)  ->  wall screen (live vector map)  ->  neon sign  ->  presenter  ->  table + mic + mug
// Everything is vector/CSS: no external asset, renders the same in every environment.
import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import type { GeoVisual, Visual } from "../types";
import { useStyle } from "../Documentary";
import { headingFont, monoFont } from "../fonts";
import { GeoCard } from "./Explainer";
import { VisualLayer } from "./Visual";

export type StudioProps = {
  neon?: string; // main neon word(s)
  neonSub?: string; // small neon line under it
  screen?: GeoVisual; // what the wall screen shows (vector map); default: slow world map
  presenter?: Visual; // matted presenter footage (transparent background) - drawn between wall and table
  placeholder?: boolean; // grey silhouette where the presenter will sit (for previews)
  durationFrames: number;
};

const NEON = "#ff2b45";
const NEON_CORE = "#ffd9de";
const WARM = "#ffb469";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// neon tubes flicker now and then (deterministic per frame)
const flicker = (frame: number, seed: string) => {
  const r = random(`${seed}-${Math.floor(frame / 2)}`);
  if (r > 0.985) return 0.25;
  if (r > 0.97) return 0.7;
  return 1;
};

const neonText = (o: number): React.CSSProperties => ({
  color: NEON_CORE,
  textShadow: [
    `0 0 4px ${NEON_CORE}`,
    `0 0 10px ${NEON}`,
    `0 0 22px ${NEON}`,
    `0 0 46px ${NEON}`,
    `0 0 90px rgba(255,43,69,${0.55 * o})`,
  ].join(","),
  opacity: 0.35 + 0.65 * o,
});

const BackWall: React.FC<{ w: number; h: number }> = ({ w, h }) => {
  const frame = useCurrentFrame();
  const slats = 46;
  return (
    <AbsoluteFill>
      {/* wall base */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 70% 60% at 50% 38%, #26201e 0%, #161314 55%, #0b0a0b 100%)" }} />
      {/* vertical wood slats */}
      <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="slat" x1="0" x2="1">
            <stop offset="0" stopColor="#2b221e" />
            <stop offset="0.45" stopColor="#3a2d26" />
            <stop offset="1" stopColor="#1e1816" />
          </linearGradient>
          <linearGradient id="wallFade" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#000" stopOpacity="0.75" />
            <stop offset="0.35" stopColor="#000" stopOpacity="0.1" />
            <stop offset="1" stopColor="#000" stopOpacity="0.6" />
          </linearGradient>
          <radialGradient id="neonSpill" cx="0.72" cy="0.3" r="0.45">
            <stop offset="0" stopColor={NEON} stopOpacity="0.32" />
            <stop offset="1" stopColor={NEON} stopOpacity="0" />
          </radialGradient>
          <radialGradient id="screenSpill" cx="0.25" cy="0.33" r="0.35">
            <stop offset="0" stopColor="#6d7c95" stopOpacity="0.18" />
            <stop offset="1" stopColor="#6d7c95" stopOpacity="0" />
          </radialGradient>
        </defs>
        {Array.from({ length: slats }).map((_, i) => {
          const sw = w / slats;
          return <rect key={i} x={i * sw + 3} y={0} width={sw - 7} height={h} fill="url(#slat)" opacity={0.55 + 0.15 * random(`slat${i}`)} />;
        })}
        <rect width={w} height={h} fill="url(#wallFade)" />
        <rect width={w} height={h} fill="url(#neonSpill)" />
        <rect width={w} height={h} fill="url(#screenSpill)" />
        {/* LED strip along the ceiling */}
        <rect x={0} y={58} width={w} height={4} fill={NEON} opacity={0.9} />
        <rect x={0} y={40} width={w} height={40} fill={NEON} opacity={0.12} filter="blur(14px)" />
        {/* shelf on the right, under the neon sign */}
        <rect x={1290} y={560} width={520} height={14} rx={2} fill="#3b2f29" />
        <rect x={1290} y={574} width={520} height={10} fill="#000" opacity={0.45} />
        {/* books */}
        {[0, 1, 2, 3, 4, 5, 6].map((i) => (
          <rect key={i} x={1320 + i * 26} y={448 + (i % 3) * 8} width={22} height={112 - (i % 3) * 8} rx={2}
            fill={["#5b1c22", "#2e3440", "#6b5b4a", "#22252b", "#7a2630", "#3f4a3c", "#55473c"][i]} />
        ))}
        <rect x={1505} y={538} width={120} height={22} rx={3} fill="#2c2f36" />
        <rect x={1515} y={518} width={100} height={20} rx={3} fill="#4a3b31" />
        {/* small plant */}
        <path d="M1700 560 l-18 -46 l40 0 l-18 46 z" fill="#2a2420" />
        {[-40, -18, 6, 28, 46].map((a, i) => (
          <ellipse key={i} cx={1702 + a * 0.7} cy={500 - (i % 2) * 18} rx={10} ry={34} fill="#24402c" opacity={0.9}
            transform={`rotate(${a} ${1702 + a * 0.7} ${500 - (i % 2) * 18})`} />
        ))}
      </svg>
      {/* warm bokeh practicals */}
      {Array.from({ length: 9 }).map((_, i) => {
        const x = 0.05 + 0.9 * random(`bx${i}`);
        const y = 0.12 + 0.55 * random(`by${i}`);
        const s = 18 + 40 * random(`bs${i}`);
        const pulse = 0.55 + 0.25 * Math.sin(frame / 40 + i);
        return (
          <div key={i} style={{ position: "absolute", left: x * w, top: y * h, width: s, height: s, borderRadius: "50%",
            background: i % 3 === 0 ? NEON : WARM, opacity: 0.12 * pulse, filter: "blur(8px)" }} />
        );
      })}
    </AbsoluteFill>
  );
};

const WallScreen: React.FC<{ screen?: GeoVisual; durationFrames: number }> = ({ screen, durationFrames }) => {
  const { width: w, height: h } = useVideoConfig();
  const sw = 640;
  const sh = 360;
  const scale = sw / w;
  const v: GeoVisual = screen ?? {
    type: "geo",
    camera: [{ at: 0, center: [10, 30], zoom: 1.05 }],
    regions: [{ countries: ["France"] }],
  };
  return (
    <div style={{ position: "absolute", left: 150, top: 170, width: sw + 24, height: sh + 24, padding: 12, borderRadius: 10,
      background: "#08080a", boxShadow: "0 0 0 2px #2a2a2e, 0 30px 60px rgba(0,0,0,0.6), 0 0 80px rgba(120,140,170,0.15)" }}>
      <div style={{ width: sw, height: sh, overflow: "hidden", position: "relative", borderRadius: 3 }}>
        <div style={{ width: w, height: h, transform: `scale(${scale})`, transformOrigin: "0 0" }}>
          <GeoCard v={v} durationFrames={durationFrames} />
        </div>
        {/* glass reflection */}
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(115deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0) 38%)" }} />
      </div>
    </div>
  );
};

const NeonSign: React.FC<{ text: string; sub?: string }> = ({ text, sub }) => {
  const frame = useCurrentFrame();
  const o1 = flicker(frame, "n1");
  const o2 = flicker(frame + 37, "n2");
  const s = useStyle();
  return (
    <div style={{ position: "absolute", left: 1150, top: 150, width: 720, textAlign: "center" }}>
      {/* globe outline in neon tube */}
      <svg width={120} height={120} viewBox="-60 -60 120 120" style={{ overflow: "visible", opacity: 0.35 + 0.65 * o2,
        filter: `drop-shadow(0 0 4px ${NEON_CORE}) drop-shadow(0 0 12px ${NEON}) drop-shadow(0 0 30px ${NEON})` }}>
        <g fill="none" stroke={NEON_CORE} strokeWidth={4} strokeLinecap="round">
          <circle r={46} />
          <ellipse rx={20} ry={46} />
          <path d="M-46 0 H46 M-40 -22 H40 M-40 22 H40" />
        </g>
      </svg>
      <div style={{ fontFamily: headingFont({ ...s, headingFont: "Oswald" }), fontWeight: 500, fontSize: 104, letterSpacing: 6,
        lineHeight: 1.05, textTransform: "uppercase", marginTop: 8, ...neonText(o1) }}>
        {text}
      </div>
      {sub ? (
        <div style={{ fontFamily: monoFont(), fontWeight: 600, fontSize: 30, letterSpacing: 10, marginTop: 10, textTransform: "uppercase",
          ...neonText(o2) }}>
          {sub}
        </div>
      ) : null}
    </div>
  );
};

const OnAir: React.FC = () => {
  const frame = useCurrentFrame();
  const o = flicker(frame + 91, "air");
  return (
    <div style={{ position: "absolute", left: 960 - 105, top: 96, width: 210, height: 58, borderRadius: 10, display: "flex",
      alignItems: "center", justifyContent: "center", gap: 14, border: `3px solid ${NEON_CORE}`,
      boxShadow: `0 0 8px ${NEON}, 0 0 24px ${NEON}, inset 0 0 14px rgba(255,43,69,0.6)`, background: "rgba(80,0,10,0.35)", opacity: 0.4 + 0.6 * o }}>
      <div style={{ width: 16, height: 16, borderRadius: "50%", background: NEON_CORE, boxShadow: `0 0 10px ${NEON}, 0 0 20px ${NEON}` }} />
      <div style={{ fontFamily: monoFont(), fontWeight: 800, fontSize: 30, letterSpacing: 6, ...neonText(1) }}>ON AIR</div>
    </div>
  );
};

const PresenterPlaceholder: React.FC = () => (
  <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
    <defs>
      <linearGradient id="ph" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#5a5a60" />
        <stop offset="1" stopColor="#2c2c31" />
      </linearGradient>
    </defs>
    <ellipse cx={960} cy={470} rx={98} ry={122} fill="url(#ph)" />
    <path d="M700 1000 C 700 760, 800 640, 960 630 C 1120 640, 1220 760, 1220 1000 Z" fill="url(#ph)" />
    <text x={960} y={760} textAnchor="middle" fill="#9a9aa2" fontFamily="JetBrains Mono" fontSize={26} letterSpacing={4}>PRÉSENTATEUR</text>
  </svg>
);

const Table: React.FC<{ w: number; h: number }> = ({ w, h }) => (
  <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
    <defs>
      <linearGradient id="top" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#3b2a21" />
        <stop offset="0.25" stopColor="#2a1e18" />
        <stop offset="1" stopColor="#120d0b" />
      </linearGradient>
      <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stopColor="#fff" stopOpacity="0" />
        <stop offset="0.5" stopColor="#ffd2b0" stopOpacity="0.16" />
        <stop offset="1" stopColor="#fff" stopOpacity="0" />
      </linearGradient>
      <linearGradient id="micBody" x1="0" x2="1">
        <stop offset="0" stopColor="#1a1a1c" />
        <stop offset="0.45" stopColor="#4a4a50" />
        <stop offset="1" stopColor="#111113" />
      </linearGradient>
      <linearGradient id="mug" x1="0" x2="1">
        <stop offset="0" stopColor="#1c1c1f" />
        <stop offset="0.4" stopColor="#3d3d43" />
        <stop offset="1" stopColor="#141416" />
      </linearGradient>
    </defs>
    {/* table top in perspective */}
    <path d={`M140 850 L1780 850 L${w + 260} ${h} L-260 ${h} Z`} fill="url(#top)" />
    <path d={`M140 850 L1780 850 L1800 862 L120 862 Z`} fill="#4c372b" />
    <path d={`M140 850 L1780 850`} stroke="#8a6248" strokeWidth={2} opacity={0.7} />
    {Array.from({ length: 14 }).map((_, i) => {
      const y = 868 + i * 15;
      const k = (y - 850) / (h - 850);
      return <path key={i} d={`M${140 - k * 400} ${y} Q 960 ${y + (i % 2 ? 4 : -3)} ${1780 + k * 400} ${y}`} stroke="#000" strokeOpacity={0.16 + 0.06 * (i % 3)} strokeWidth={1.4} fill="none" />;
    })}
    <path d={`M400 900 L1520 900 L1700 ${h} L220 ${h} Z`} fill="url(#sheen)" />
    {/* red under-glow from the ceiling strip reflected on the varnish */}
    <rect x={140} y={852} width={1640} height={6} fill={NEON} opacity={0.18} filter="blur(4px)" />

    {/* mug */}
    <g transform="translate(470 790)">
      <ellipse cx={0} cy={92} rx={70} ry={12} fill="#000" opacity={0.5} />
      <rect x={-48} y={0} width={96} height={92} rx={8} fill="url(#mug)" />
      <ellipse cx={0} cy={2} rx={48} ry={9} fill="#0b0b0c" />
      <path d="M48 20 C 80 20, 80 70, 48 70" fill="none" stroke="#2f2f34" strokeWidth={12} />
      <text x={0} y={58} textAnchor="middle" fill={NEON} fontFamily="Oswald" fontSize={24} letterSpacing={2}>●</text>
    </g>

    {/* notebook */}
    <g transform="translate(610 890) skewX(-28)">
      <rect x={0} y={0} width={230} height={70} rx={4} fill="#1b1b1e" />
      <rect x={8} y={8} width={214} height={54} rx={2} fill="#26262a" />
      <rect x={4} y={0} width={10} height={70} fill={NEON} opacity={0.8} />
    </g>

    {/* broadcast microphone on a boom arm coming from the right, head angled toward the presenter */}
    <g>
      <path d="M1920 430 L1640 520 L1440 560" fill="none" stroke="#18181a" strokeWidth={16} strokeLinecap="round" />
      <path d="M1920 430 L1640 520 L1440 560" fill="none" stroke="#45454b" strokeWidth={3} strokeLinecap="round" opacity={0.6} />
      <circle cx={1640} cy={520} r={13} fill="#26262a" />
      {/* shock mount + mic body, pointing down-left */}
      <g transform="translate(1400 600) rotate(32)">
        <rect x={-14} y={-60} width={28} height={40} rx={6} fill="#1d1d20" />
        <rect x={-46} y={-30} width={92} height={150} rx={40} fill="url(#micBody)" />
        {/* foam windscreen */}
        <rect x={-50} y={80} width={100} height={70} rx={34} fill="#0c0c0e" />
        {Array.from({ length: 6 }).map((_, i) => (
          <circle key={i} cx={-30 + i * 12} cy={112 + (i % 2) * 8} r={3} fill="#1a1a1d" />
        ))}
        <rect x={-46} y={40} width={92} height={6} fill="#5a5a60" opacity={0.5} />
        <circle cx={0} cy={10} r={5} fill={NEON} />
      </g>
    </g>
    {/* front lip of the table, catching the key light */}
    <path d={`M-260 ${h - 8} L${w + 260} ${h - 8}`} stroke="#5c4232" strokeWidth={10} opacity={0.6} />
  </svg>
);

export const StudioCard: React.FC<StudioProps> = ({ neon = "Géopolitique", neonSub = "vue du ciel", screen, presenter, placeholder, durationFrames }) => {
  const frame = useCurrentFrame();
  const { width: w, height: h } = useVideoConfig();
  // slow push-in with parallax: background moves less than the foreground
  const p = interpolate(frame, [0, Math.max(1, durationFrames)], [0, 1], clamp);
  const bgScale = 1.02 + 0.015 * p;
  const fgScale = 1.0 + 0.035 * p;
  const sway = Math.sin(frame / 90) * 6;
  return (
    <AbsoluteFill style={{ background: "#0b0a0b", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${bgScale}) translateX(${sway * 0.4}px)`, filter: "blur(2.2px)" }}>
        <BackWall w={w} h={h} />
        <WallScreen screen={screen} durationFrames={durationFrames} />
      </AbsoluteFill>
      {/* neon slightly less blurred: it is the brightest thing in the room */}
      <AbsoluteFill style={{ transform: `scale(${bgScale}) translateX(${sway * 0.4}px)`, filter: "blur(0.8px)" }}>
        <NeonSign text={neon} sub={neonSub} />
        <OnAir />
      </AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${(bgScale + fgScale) / 2}) translateX(${sway * 0.7}px)` }}>
        {presenter ? <VisualLayer visual={presenter} durationFrames={durationFrames} /> : placeholder !== false ? <PresenterPlaceholder /> : null}
      </AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${fgScale}) translateX(${sway}px)`, transformOrigin: "50% 100%" }}>
        <Table w={w} h={h} />
      </AbsoluteFill>
      {/* room tone: vignette + warm key light from the left */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 60% 70% at 35% 45%, rgba(255,180,120,0.06) 0%, rgba(0,0,0,0) 60%)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 85% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};
