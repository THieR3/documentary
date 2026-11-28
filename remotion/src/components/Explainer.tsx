// "Explainer" visuals: dark vector maps / globe, aircraft silhouettes, icon grids, framed footage.
// All times inside these visuals (at, dur) are in SECONDS from the start of the shot.
import React, { useMemo } from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { geoArea, geoCentroid, geoDistance, geoInterpolate, geoMercator, geoOrthographic, geoPath, type GeoProjection } from "d3-geo";
import { feature } from "topojson-client";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import world50 from "world-atlas/countries-50m.json";
import type { CameraKey, GeoVisual, IconGroup, LonLat, SilhouetteItem, Visual } from "../types";
import { useStyle } from "../Documentary";
import { headingFont, monoFont } from "../fonts";
import { Media } from "./Visual";

// ---------- palette ----------
export const EX = {
  bg: "#1b1b1c",
  bg2: "#232325",
  land: "#2e2e31",
  landStroke: "#1b1b1c",
  light: "#9a9a9e",
  text: "#ECECEC",
  dim: "rgba(236,236,236,0.55)",
  red: "#C8202F",
};

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.inOut(Easing.cubic);

// ---------- backdrop ----------
export const ExplainerBackdrop: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, ${EX.bg2} 0%, ${EX.bg} 70%, #141415 100%)` }} />
);

export const DateStamp: React.FC<{ text: string; inFrames?: number }> = ({ text, inFrames = 0 }) => {
  const frame = useCurrentFrame();
  const s = useStyle();
  const o = interpolate(frame - inFrames, [0, 10], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 64, top: 52, display: "flex", alignItems: "center", gap: 16, opacity: o, fontFamily: monoFont(), fontSize: 26, letterSpacing: 3, color: EX.text, textTransform: "uppercase" }}>
      <div style={{ width: 3, height: 30, background: s.accent }} />
      {text}
    </div>
  );
};

const Tag: React.FC<{ text: string; accent?: boolean; solid?: boolean; size?: number; style?: React.CSSProperties }> = ({ text, accent, solid, size = 22, style }) => {
  const s = useStyle();
  return (
    <div
      style={{
        fontFamily: monoFont(),
        fontWeight: 600,
        fontSize: size,
        letterSpacing: 2,
        textTransform: "uppercase",
        whiteSpace: "nowrap",
        color: EX.text,
        background: solid ? s.accent : "rgba(20,20,21,0.9)",
        border: solid ? "none" : `1.5px solid ${accent ? s.accent : EX.dim}`,
        borderLeft: solid ? "none" : `${accent ? 6 : 1.5}px solid ${accent ? s.accent : EX.dim}`,
        padding: "5px 12px",
        ...style,
      }}
    >
      {text}
    </div>
  );
};

// ---------- world data ----------
type CountryFeature = Feature<Geometry, { name: string }> & { id?: string | number };
let WORLD: CountryFeature[] | null = null;
const world = (): CountryFeature[] => {
  if (!WORLD) {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const w = world50 as any;
    WORLD = (feature(w, w.objects.countries) as unknown as FeatureCollection<Geometry, { name: string }>).features as CountryFeature[];
  }
  return WORLD;
};

const ALIASES: Record<string, string> = {
  usa: "united states of america",
  "united states": "united states of america",
  "etats-unis": "united states of america",
  "états-unis": "united states of america",
  us: "united states of america",
  uk: "united kingdom",
  "royaume-uni": "united kingdom",
  uae: "united arab emirates",
  "emirats arabes unis": "united arab emirates",
  "émirats arabes unis": "united arab emirates",
  "czech republic": "czechia",
  "south korea": "south korea",
  "bosnia and herzegovina": "bosnia and herz.",
  drc: "dem. rep. congo",
  russie: "russia",
  chine: "china",
  inde: "india",
  egypte: "egypt",
  égypte: "egypt",
  grece: "greece",
  grèce: "greece",
  croatie: "croatia",
  serbie: "serbia",
  indonesie: "indonesia",
  indonésie: "indonesia",
  allemagne: "germany",
  belgique: "belgium",
  suisse: "switzerland",
  finlande: "finland",
  espagne: "spain",
  italie: "italy",
  "pays-bas": "netherlands",
  norvege: "norway",
  norvège: "norway",
  danemark: "denmark",
  pologne: "poland",
  roumanie: "romania",
  tchequie: "czechia",
  tchéquie: "czechia",
  turquie: "turkey",
  japon: "japan",
  "coree du sud": "south korea",
  "corée du sud": "south korea",
  singapour: "singapore",
  maroc: "morocco",
  bresil: "brazil",
  brésil: "brazil",
  "arabie saoudite": "saudi arabia",
  taiwan: "taiwan",
  taïwan: "taiwan",
  ukraine: "ukraine",
  pakistan: "pakistan",
  qatar: "qatar",
  iran: "iran",
  irak: "iraq",
};
const norm = (n: string) => {
  const k = n.trim().toLowerCase();
  return ALIASES[k] ?? k;
};
// Drop far-away overseas parts (French Guiana, Réunion…) so that highlighting "France" colours mainland France only.
const mainlandOnly = (f: CountryFeature, maxRad = 0.9): CountryFeature => {
  if (f.geometry.type !== "MultiPolygon") return f;
  const polys = f.geometry.coordinates.map((c) => ({ type: "Polygon" as const, coordinates: c }));
  const biggest = polys.reduce((a, b) => (geoArea(b) > geoArea(a) ? b : a));
  const c0 = geoCentroid(biggest);
  const kept = polys.filter((p) => geoDistance(geoCentroid(p), c0) <= maxRad);
  return { ...f, geometry: { type: "MultiPolygon", coordinates: kept.map((p) => p.coordinates) } };
};
const findCountries = (names: string[], mainland = true): CountryFeature[] => {
  const wanted = new Set(names.map(norm));
  const found = world().filter((f) => wanted.has(f.properties.name.toLowerCase()) || wanted.has(String(f.id)));
  return mainland ? found.map((f) => mainlandOnly(f)) : found;
};

const resolveColor = (c: string | undefined, accent: string) => (!c || c === "accent" ? accent : c === "light" ? EX.light : c === "dark" ? "#3c3c40" : c);

// ---------- camera ----------
const cameraAt = (keys: CameraKey[] | undefined, t: number, fallback: CameraKey): { center: LonLat; zoom: number } => {
  const ks = (keys && keys.length ? keys : [fallback]).map((k) => ({ at: k.at ?? 0, center: k.center, zoom: k.zoom ?? 1 }));
  if (t <= ks[0].at) return ks[0];
  for (let i = 0; i < ks.length - 1; i++) {
    const a = ks[i];
    const b = ks[i + 1];
    if (t <= b.at) {
      // each move lasts min(gap, 2.2 s) and ends on the next key's time
      const moveLen = Math.min(b.at - a.at, 2.2);
      const p = ease(interpolate(t, [b.at - moveLen, b.at], [0, 1], clamp));
      const lon = a.center[0] + (((b.center[0] - a.center[0] + 540) % 360) - 180) * p;
      const lat = a.center[1] + (b.center[1] - a.center[1]) * p;
      const zoom = Math.exp(Math.log(a.zoom) + (Math.log(b.zoom) - Math.log(a.zoom)) * p);
      return { center: [lon, lat], zoom };
    }
  }
  return ks[ks.length - 1];
};

const makeProjection = (kind: "flat" | "globe", center: LonLat, zoom: number, w: number, h: number): GeoProjection => {
  if (kind === "globe") {
    return geoOrthographic()
      .rotate([-center[0], -center[1]])
      .scale(h * 0.36 * zoom)
      .translate([w / 2, h / 2])
      .clipAngle(90);
  }
  return geoMercator()
    .rotate([-center[0], 0])
    .center([0, center[1]])
    .scale((w / (2 * Math.PI)) * zoom)
    .translate([w / 2, h / 2]);
};

const PlaneGlyph: React.FC<{ size: number; color: string }> = ({ size, color }) => (
  <path
    transform={`scale(${size / 100}) translate(-50,-50)`}
    fill={color}
    d="M50 2 L56 30 L56 42 L96 62 L96 70 L56 60 L55 82 L68 92 L68 97 L50 92 L32 97 L32 92 L45 82 L44 60 L4 70 L4 62 L44 42 L44 30 Z"
  />
);
const ShipGlyph: React.FC<{ size: number; color: string }> = ({ size, color }) => (
  <path transform={`scale(${size / 100}) translate(-50,-50)`} fill={color} d="M50 0 L64 22 L64 90 L58 100 L42 100 L36 90 L36 22 Z" />
);

const TickBar: React.FC<{ ticks: { label: string; at?: number }[]; t: number; w: number; h: number }> = ({ ticks, t, w, h }) => {
  const s = useStyle();
  const x0 = w * 0.3;
  const x1 = w * 0.7;
  const y = h * 0.9;
  const n = ticks.length;
  const reached = ticks.filter((k) => (k.at ?? 0) <= t).length;
  const prog = n > 1 ? Math.max(0, reached - 1) / (n - 1) : 1;
  return (
    <>
      <div style={{ position: "absolute", left: x0, top: y, width: x1 - x0, height: 2, background: "rgba(255,255,255,0.18)" }}>
        <div style={{ width: `${prog * 100}%`, height: "100%", background: s.accent }} />
      </div>
      {ticks.map((k, i) => {
        const x = n > 1 ? x0 + ((x1 - x0) * i) / (n - 1) : (x0 + x1) / 2;
        const on = (k.at ?? 0) <= t;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: y, transform: "translate(-50%,-50%)", textAlign: "center" }}>
            <div style={{ width: 12, height: 12, borderRadius: 6, margin: "0 auto", background: on ? s.accent : "#555" }} />
            <div style={{ marginTop: 14, fontFamily: monoFont(), fontSize: 22, color: on ? EX.text : "#666" }}>{k.label}</div>
          </div>
        );
      })}
    </>
  );
};

// ---------- GEO (flat map or globe) ----------
export const GeoCard: React.FC<{ v: GeoVisual; durationFrames: number }> = ({ v }) => {
  const frame = useCurrentFrame();
  const { fps, width: w, height: h } = useVideoConfig();
  const s = useStyle();
  const t = frame / fps;
  const kind = v.projection ?? "flat";
  const cam = cameraAt(v.camera, t, { center: [10, 30], zoom: 1 });
  const proj = makeProjection(kind, cam.center, cam.zoom, w, h);
  const path = geoPath(proj);
  const countries = world();
  const regions = useMemo(
    () => (v.regions ?? []).map((r) => ({ ...r, feats: findCountries(r.countries, r.mainland !== false) })),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [JSON.stringify(v.regions ?? [])],
  );
  const viewCenter = cam.center;
  const visible = (p: LonLat) => kind === "flat" || geoDistance(p, viewCenter) < Math.PI / 2 - 0.05;

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <ExplainerBackdrop />
      <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <filter id="geoGlow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="14" />
          </filter>
        </defs>
        {kind === "globe" ? (
          <>
            <circle cx={w / 2} cy={h / 2} r={h * 0.36 * cam.zoom + 30} fill={s.accent} opacity={0.05} filter="url(#geoGlow)" />
            <path d={path({ type: "Sphere" }) ?? ""} fill="#202022" stroke="rgba(255,255,255,0.14)" strokeWidth={1.5} />
          </>
        ) : null}
        <g>
          {countries.map((f, i) => (
            <path key={i} d={path(f) ?? ""} fill={EX.land} stroke={EX.landStroke} strokeWidth={0.9} />
          ))}
        </g>
        {regions.map((r, ri) => {
          const at = (r.at ?? 0) * fps;
          const o = interpolate(frame - at, [0, 12], [0, 1], clamp);
          const col = resolveColor(r.color, s.accent);
          return (
            <g key={ri} opacity={o}>
              {r.feats.map((f, i) => (
                <path key={i} d={path(f) ?? ""} fill={col} stroke={EX.landStroke} strokeWidth={0.9} />
              ))}
            </g>
          );
        })}
        {(v.routes ?? []).map((rt, i) => {
          const at = (rt.at ?? 0) * fps;
          const dur = Math.max(1, (rt.dur ?? 2) * fps);
          const p = Easing.inOut(Easing.quad)(interpolate(frame - at, [0, dur], [0, 1], clamp));
          if (frame < at) return null;
          const interp = geoInterpolate(rt.from, rt.to);
          const N = 60;
          const pts: LonLat[] = [];
          for (let k = 0; k <= N * p; k++) pts.push(interp(k / N) as LonLat);
          pts.push(interp(p) as LonLat);
          const d = path({ type: "LineString", coordinates: pts }) ?? "";
          const head = proj(interp(p)) ?? [0, 0];
          const prev = proj(interp(Math.max(0, p - 0.01))) ?? head;
          const ang = (Math.atan2(head[1] - prev[1], head[0] - prev[0]) * 180) / Math.PI + 90;
          const col = rt.color ? resolveColor(rt.color, s.accent) : "rgba(255,255,255,0.75)";
          return (
            <g key={i}>
              <path d={d} fill="none" stroke={col} strokeWidth={2.5} strokeDasharray="8 8" />
              {rt.icon !== "none" && visible(interp(p) as LonLat) ? (
                <g transform={`translate(${head[0]},${head[1]}) rotate(${ang})`}>
                  {rt.icon === "ship" ? <ShipGlyph size={34} color={EX.text} /> : <PlaneGlyph size={40} color={EX.text} />}
                </g>
              ) : null}
            </g>
          );
        })}
      </svg>
      {(v.labels ?? []).map((l, i) => {
        if (!visible(l.pos)) return null;
        const xy = proj(l.pos);
        if (!xy) return null;
        const at = (l.at ?? 0) * fps;
        const p = spring({ frame: frame - at, fps, config: { damping: 200 }, durationInFrames: 14 });
        if (frame < at) return null;
        const pulse = ((frame - at) % 50) / 50;
        return (
          <div key={i} style={{ position: "absolute", left: xy[0], top: xy[1], opacity: p }}>
            {l.pulse ? (
              <div style={{ position: "absolute", left: -40, top: -40, width: 80, height: 80, borderRadius: 40, border: `2px solid ${s.accent}`, opacity: 1 - pulse, transform: `scale(${0.3 + pulse})` }} />
            ) : null}
            <div style={{ position: "absolute", left: -5, top: -5, width: 10, height: 10, borderRadius: 5, background: l.accent ? s.accent : EX.text }} />
            <div style={{ position: "absolute", left: 0, top: -54, transform: "translateX(-50%)" }}>
              <Tag text={l.text} accent={l.accent} />
            </div>
          </div>
        );
      })}
      {v.ticks && v.ticks.length ? <TickBar ticks={v.ticks} t={t} w={w} h={h} /> : null}
      {v.legend && v.legend.length ? (
        <div style={{ position: "absolute", right: 64, bottom: 60, display: "flex", flexDirection: "column", gap: 12 }}>
          {v.legend.map((lg, i) => (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 14, fontFamily: monoFont(), fontSize: 22, letterSpacing: 2, color: EX.text, textTransform: "uppercase" }}>
              <div style={{ width: 22, height: 22, background: resolveColor(lg.color, s.accent) }} />
              {lg.text}
            </div>
          ))}
        </div>
      ) : null}
      {v.date ? <DateStamp text={v.date} /> : null}
    </AbsoluteFill>
  );
};

// ---------- SILHOUETTES ----------
// Top views, nose up. Right half outline in a unit box: x = 0..0.5 of span, y = 0 (nose) .. 1 (tail).
const DELTA_CANARD: [number, number][] = [
  [0, 0], [0.03, 0.08], [0.055, 0.22], [0.06, 0.3], [0.17, 0.4], [0.18, 0.43], [0.07, 0.43], [0.075, 0.5],
  [0.5, 0.88], [0.5, 0.93], [0.1, 0.95], [0.075, 1], [0, 1],
];
const DELTA: [number, number][] = [[0, 0], [0.035, 0.1], [0.06, 0.3], [0.07, 0.42], [0.5, 0.88], [0.5, 0.93], [0.1, 0.95], [0.075, 1], [0, 1]];
const CONVENTIONAL: [number, number][] = [
  [0, 0], [0.035, 0.1], [0.06, 0.25], [0.08, 0.4], [0.5, 0.64], [0.5, 0.7], [0.1, 0.74], [0.1, 0.8],
  [0.32, 0.93], [0.32, 0.98], [0.08, 0.98], [0.06, 1], [0, 1],
];
const STEALTH: [number, number][] = [
  [0, 0], [0.04, 0.12], [0.1, 0.3], [0.12, 0.42], [0.5, 0.62], [0.5, 0.7], [0.12, 0.76], [0.12, 0.8],
  [0.34, 0.9], [0.34, 0.97], [0.08, 0.97], [0.06, 1], [0, 1],
];
const RAFALE: [number, number][] = [
  [0, 0], [0.03, 0.08], [0.055, 0.22], [0.065, 0.36], [0.2, 0.45], [0.2, 0.48], [0.08, 0.48],
  [0.5, 0.88], [0.5, 0.93], [0.1, 0.95], [0.075, 1], [0, 1],
];
type Model = { shape: [number, number][]; length: number; span: number; name: string };
export const MODELS: Record<string, Model> = {
  rafale: { shape: RAFALE, length: 15.27, span: 10.9, name: "Rafale" },
  eurofighter: { shape: DELTA_CANARD, length: 15.96, span: 10.95, name: "Eurofighter" },
  typhoon: { shape: DELTA_CANARD, length: 15.96, span: 10.95, name: "Typhoon" },
  gripen: { shape: DELTA_CANARD, length: 15.2, span: 8.6, name: "Gripen E" },
  j10: { shape: DELTA_CANARD, length: 16.9, span: 9.75, name: "J-10C" },
  j20: { shape: DELTA_CANARD, length: 20.4, span: 13.5, name: "J-20" },
  mirage2000: { shape: DELTA, length: 14.36, span: 9.13, name: "Mirage 2000" },
  f35: { shape: STEALTH, length: 15.7, span: 10.7, name: "F-35A" },
  f22: { shape: STEALTH, length: 18.9, span: 13.56, name: "F-22" },
  f16: { shape: CONVENTIONAL, length: 15.06, span: 9.96, name: "F-16" },
  f15: { shape: CONVENTIONAL, length: 19.43, span: 13.05, name: "F-15" },
  su35: { shape: CONVENTIONAL, length: 21.9, span: 15.3, name: "Su-35" },
  mig21: { shape: DELTA, length: 14.5, span: 7.15, name: "MiG-21" },
};

const silhouettePath = (m: Model, pxPerM: number): string => {
  const L = m.length * pxPerM;
  const S = m.span * pxPerM;
  const right = m.shape.map(([x, y]) => [x * S, y * L]);
  const left = [...m.shape].reverse().map(([x, y]) => [-x * S, y * L]);
  return "M" + [...right, ...left].map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" L") + " Z";
};

export const SilhouettesCard: React.FC<{ items: SilhouetteItem[]; title?: string; date?: string }> = ({ items, title, date }) => {
  const frame = useCurrentFrame();
  const { fps, width: w, height: h } = useVideoConfig();
  const s = useStyle();
  const models = items.map((it) => MODELS[it.model.toLowerCase().replace(/[^a-z0-9]/g, "")] ?? MODELS.rafale);
  const maxLen = Math.max(...models.map((m) => m.length));
  const pxPerM = (h * 0.5) / maxLen;
  const n = items.length;
  return (
    <AbsoluteFill>
      <ExplainerBackdrop />
      {title ? (
        <div style={{ position: "absolute", top: 120, width: "100%", textAlign: "center", fontFamily: monoFont(), fontSize: 30, letterSpacing: 6, color: EX.dim, textTransform: "uppercase" }}>{title}</div>
      ) : null}
      {items.map((it, i) => {
        const m = models[i];
        const at = (it.at ?? i * 0.4) * fps;
        const p = spring({ frame: frame - at, fps, config: { damping: 200 }, durationInFrames: 18 });
        const cx = (w * (i + 0.5)) / n;
        const top = h * 0.24;
        const L = m.length * pxPerM;
        const S = m.span * pxPerM;
        const col = it.color ? resolveColor(it.color, s.accent) : "#E4E4E4";
        return (
          <div key={i} style={{ position: "absolute", left: cx, top, opacity: p, transform: `translateY(${(1 - p) * 30}px)` }}>
            <svg width={S + 4} height={L + 4} style={{ position: "absolute", left: -S / 2 - 2, top: 0, overflow: "visible" }}>
              <path d={silhouettePath(m, pxPerM)} transform={`translate(${S / 2 + 2},2)`} fill={col} />
            </svg>
            {/* length ruler */}
            <div style={{ position: "absolute", left: S / 2 + 30, top: 0, width: 1.5, height: L, background: EX.dim }} />
            <div style={{ position: "absolute", left: S / 2 + 22, top: 0, width: 17, height: 1.5, background: EX.dim }} />
            <div style={{ position: "absolute", left: S / 2 + 22, top: L, width: 17, height: 1.5, background: EX.dim }} />
            <div style={{ position: "absolute", left: S / 2 + 44, top: L / 2 - 14, fontFamily: monoFont(), fontSize: 22, color: EX.dim, whiteSpace: "nowrap" }}>
              {m.length.toFixed(1).replace(".", ",")} M
            </div>
            {it.year ? (
              <div style={{ position: "absolute", left: -S / 2 - 20, top: -6, transform: "translateX(-100%)", fontFamily: monoFont(), fontWeight: 600, fontSize: 26, color: s.accent }}>{it.year}</div>
            ) : null}
            <div style={{ position: "absolute", top: L + 40, left: 0, transform: "translateX(-50%)", display: "flex", flexDirection: "column", alignItems: "center", gap: 12 }}>
              <Tag text={it.label ?? m.name} solid size={26} />
              {it.sub ? <div style={{ fontFamily: monoFont(), fontSize: 22, color: EX.dim, letterSpacing: 2, textTransform: "uppercase", whiteSpace: "nowrap" }}>{it.sub}</div> : null}
            </div>
          </div>
        );
      })}
      {date ? <DateStamp text={date} /> : null}
    </AbsoluteFill>
  );
};

// ---------- ICON GRID ----------
const IconShape: React.FC<{ icon: "plane" | "square" | "person"; size: number; color: string }> = ({ icon, size, color }) => {
  if (icon === "square") return <rect x={-size * 0.4} y={-size * 0.4} width={size * 0.8} height={size * 0.8} fill={color} />;
  if (icon === "person")
    return (
      <g fill={color}>
        <circle cx={0} cy={-size * 0.28} r={size * 0.16} />
        <rect x={-size * 0.2} y={-size * 0.08} width={size * 0.4} height={size * 0.5} rx={size * 0.12} />
      </g>
    );
  return <PlaneGlyph size={size * 0.95} color={color} />;
};

export const IconGridCard: React.FC<{ groups: IconGroup[]; per?: number; icon?: "plane" | "square" | "person"; title?: string; unit?: string; fillSec?: number; date?: string; durationFrames: number }> = ({
  groups,
  per = 1,
  icon = "plane",
  title,
  unit,
  fillSec = 2.5,
  date,
}) => {
  const frame = useCurrentFrame();
  const { fps, width: w, height: h } = useVideoConfig();
  const s = useStyle();
  const counts = groups.map((g) => Math.max(0, Math.round(g.value / per)));
  const n = Math.max(1, counts.reduce((a, b) => a + b, 0));
  const total = groups.reduce((a, g) => a + g.value, 0);
  // grid geometry: fit n cells in a 84% x 52% box
  const boxW = w * 0.84;
  const boxH = h * 0.52;
  let cols = Math.max(1, Math.ceil(Math.sqrt((n * boxW) / boxH)));
  let cell = Math.min(boxW / cols, boxH / Math.ceil(n / cols));
  cols = Math.max(1, Math.floor(boxW / cell));
  cell = Math.min(boxW / cols, boxH / Math.ceil(n / cols), 90);
  const gx = (w - cols * cell) / 2;
  const gy = h * 0.38;
  const shown = interpolate(frame, [8, 8 + fillSec * fps], [0, n], { ...clamp, easing: Easing.out(Easing.quad) });
  const counter = Math.round((shown / n) * total);
  const colorOf: string[] = [];
  groups.forEach((g, gi) => {
    for (let k = 0; k < counts[gi]; k++) colorOf.push(resolveColor(g.color ?? (gi === 0 ? "accent" : "#E4E4E4"), s.accent));
  });
  return (
    <AbsoluteFill>
      <ExplainerBackdrop />
      <div style={{ position: "absolute", left: gx, top: h * 0.14, display: "flex", alignItems: "baseline", gap: 22 }}>
        <div style={{ fontFamily: headingFont(s), fontWeight: 800, fontSize: 110, color: EX.text }}>{counter.toLocaleString("fr-FR")}</div>
        {title ? <div style={{ fontFamily: monoFont(), fontSize: 28, letterSpacing: 4, color: EX.dim, textTransform: "uppercase" }}>{title}</div> : null}
      </div>
      <div style={{ position: "absolute", left: gx, top: h * 0.3, display: "flex", gap: 40 }}>
        {groups.map((g, gi) => (
          <div key={gi} style={{ display: "flex", alignItems: "center", gap: 12, fontFamily: monoFont(), fontSize: 22, letterSpacing: 2, color: EX.text, textTransform: "uppercase" }}>
            <div style={{ width: 18, height: 18, background: resolveColor(g.color ?? (gi === 0 ? "accent" : "#E4E4E4"), s.accent) }} />
            {g.value.toLocaleString("fr-FR")} {g.label}
          </div>
        ))}
        {per > 1 ? <div style={{ fontFamily: monoFont(), fontSize: 22, color: EX.dim }}>1 ICÔNE = {per} {unit ?? ""}</div> : null}
      </div>
      <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: n }).map((_, k) => {
          const vis = interpolate(shown - k, [0, 1], [0, 1], clamp);
          if (vis <= 0) return null;
          const r = Math.floor(k / cols);
          const c = k % cols;
          return (
            <g key={k} transform={`translate(${gx + (c + 0.5) * cell},${gy + (r + 0.5) * cell}) scale(${0.6 + 0.4 * vis})`} opacity={vis}>
              <IconShape icon={icon} size={cell * 0.78} color={colorOf[k]} />
            </g>
          );
        })}
      </svg>
      {date ? <DateStamp text={date} /> : null}
    </AbsoluteFill>
  );
};

// ---------- FRAMED FOOTAGE ----------
export const FrameCard: React.FC<{ inner: Visual; aspect?: number; caption?: string; date?: string; durationFrames: number }> = ({ inner, aspect = 16 / 9, caption, date, durationFrames }) => {
  const frame = useCurrentFrame();
  const { width: w, height: h } = useVideoConfig();
  const maxW = w * 0.72;
  const maxH = h * 0.74;
  let bw = maxW;
  let bh = bw / aspect;
  if (bh > maxH) {
    bh = maxH;
    bw = bh * aspect;
  }
  const z = interpolate(frame, [0, durationFrames], [1, 1.035], clamp);
  const o = interpolate(frame, [0, 8], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <ExplainerBackdrop />
      <div
        style={{
          position: "absolute",
          left: (w - bw) / 2,
          top: (h - bh) / 2 - (caption ? 20 : 0),
          width: bw,
          height: bh,
          overflow: "hidden",
          transform: `scale(${z})`,
          opacity: o,
          boxShadow: "0 30px 80px rgba(0,0,0,0.65)",
          outline: "1.5px solid rgba(255,255,255,0.12)",
        }}
      >
        {inner.type === "video" ? (
          <Media kind="video" src={inner.src} trimBeforeFrames={inner.trimBeforeFrames} playbackRate={inner.playbackRate} motion="static" grade={inner.grade} fit="cover" durationFrames={durationFrames} />
        ) : inner.type === "image" ? (
          <Media kind="image" src={inner.src} motion={inner.motion ?? "zoom-in"} grade={inner.grade} fit="cover" durationFrames={durationFrames} />
        ) : null}
      </div>
      {caption ? (
        <div style={{ position: "absolute", left: (w - bw * z) / 2, top: (h + bh * z) / 2 - 20 + 26, fontFamily: monoFont(), fontSize: 24, letterSpacing: 3, color: EX.dim, textTransform: "uppercase" }}>
          {caption}
        </div>
      ) : null}
      {date ? <DateStamp text={date} /> : null}
    </AbsoluteFill>
  );
};

