// Shape of build/props.json, produced by scripts/build_props.py from timeline.json.
// All times here are already in FRAMES (global or segment-relative as noted).

export type Motion =
  | "static"
  | "zoom-in"
  | "zoom-out"
  | "pan-left"
  | "pan-right"
  | "pan-up"
  | "pan-down"
  | "drift";

export type Grade = "none" | "cinematic" | "warm" | "cold" | "bw" | "archive";

export type Fit = "cover" | "contain" | "blur-fill";

export type Transition = "cut" | "fade" | "dip" | "whip";

export type Visual =
  | {
      type: "video";
      src: string; // relative to the project's media/ dir
      trimBeforeFrames: number; // where to start in the source
      playbackRate?: number;
      motion?: Motion;
      grade?: Grade;
      fit?: Fit;
      letterbox?: boolean;
    }
  | { type: "image"; src: string; motion?: Motion; grade?: Grade; fit?: Fit }
  | { type: "color"; color?: string }
  | { type: "title"; title: string; subtitle?: string; bg?: Visual }
  | { type: "chapter"; number: number; title: string; bg?: Visual }
  | { type: "quote"; text: string; author?: string; bg?: Visual }
  | { type: "map"; src: string; pins: MapPin[]; bg?: undefined }
  | { type: "timeline"; events: TimelineEvent[]; active?: number; bg?: Visual }
  // ---- "explainer" style (dark vector graphics). Times (at, dur) are in SECONDS from the start of the shot. ----
  | GeoVisual
  | { type: "silhouettes"; items: SilhouetteItem[]; title?: string; date?: string }
  | { type: "iconGrid"; groups: IconGroup[]; per?: number; icon?: "plane" | "square" | "person"; title?: string; unit?: string; fillSec?: number; date?: string }
  | { type: "frame"; inner: Visual; aspect?: number; caption?: string; date?: string }
  // podcast-style studio set; presenter (matted footage) is composited between the wall and the table
  | { type: "studio"; neon?: string; neonSub?: string; screen?: GeoVisual; presenter?: Visual; placeholder?: boolean };

export type LonLat = [number, number];
export type CameraKey = { at?: number; center: LonLat; zoom?: number };
export type GeoRegion = { countries: string[]; color?: string; at?: number; mainland?: boolean };
export type GeoLabel = { pos: LonLat; text: string; at?: number; accent?: boolean; pulse?: boolean };
export type GeoRoute = { from: LonLat; to: LonLat; at?: number; dur?: number; icon?: "plane" | "ship" | "none"; color?: string };
export type GeoTick = { label: string; at?: number };
export type GeoVisual = {
  type: "geo";
  projection?: "flat" | "globe";
  camera?: CameraKey[];
  regions?: GeoRegion[];
  labels?: GeoLabel[];
  routes?: GeoRoute[];
  ticks?: GeoTick[];
  date?: string;
  legend?: { color: string; text: string }[];
};
export type SilhouetteItem = { model: string; label?: string; sub?: string; year?: string; at?: number; color?: string };
export type IconGroup = { value: number; label: string; color?: string };

export type MapPin = { x: number; y: number; label: string; atFrames?: number };
export type TimelineEvent = { year: string; label: string };

export type Overlay = { fromFrames: number; durationFrames: number } & (
  | { type: "lowerThird"; title: string; subtitle?: string }
  | { type: "credit"; text: string }
  | { type: "stat"; value: number; prefix?: string; suffix?: string; label: string; decimals?: number; position?: "center" | "left" | "right" }
  | { type: "kinetic"; lines: string[] }
  | { type: "highlight"; box: [number, number, number, number]; label?: string; shape?: "rect" | "circle" }
  | { type: "quote"; text: string; author?: string }
  | { type: "date"; text: string }
);

export type Segment = {
  id: string;
  startFrame: number;
  durationFrames: number;
  transition: Transition;
  transitionFrames: number;
  visual: Visual;
  overlays: Overlay[];
};

export type CaptionWord = { text: string; start: number; end: number }; // global frames

export type Style = {
  accent: string;
  text: string;
  headingFont: "PlayfairDisplay" | "Oswald" | "Inter";
  bodyFont: "Inter";
  grain: number; // 0..1
  vignette: number; // 0..1
  theme?: "documentary" | "explainer";
};

export type DocProps = {
  fps: number;
  width: number;
  height: number;
  totalFrames: number;
  title: string;
  style: Style;
  segments: Segment[];
  captions: { enabled: boolean; words: CaptionWord[] };
  chapterMarks: { frame: number; title: string }[];
};
