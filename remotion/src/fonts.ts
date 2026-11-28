import { continueRender, delayRender } from "remotion";
import { localFonts } from "./fontfiles";
import type { Style } from "./types";

// Fonts are vendored in src/fontfiles (scripts/vendor-fonts.mjs) instead of fetched from Google Fonts at render time.
if (typeof document !== "undefined") {
  const handle = delayRender("Loading local fonts");
  Promise.all(
    localFonts.map((f) => {
      const face = new FontFace(f.family, `url(${f.url}) format("woff2")`, { weight: f.weight, style: "normal", unicodeRange: f.unicodeRange });
      (document.fonts as unknown as Set<FontFace>).add(face);
      return face.load();
    }),
  )
    .catch((e) => console.error("font load failed", e))
    .finally(() => continueRender(handle));
}

export const fontFamilies = {
  Inter: "Inter",
  PlayfairDisplay: "Playfair Display",
  Oswald: "Oswald",
};

export const headingFont = (s: Style) => fontFamilies[s.headingFont] ?? fontFamilies.PlayfairDisplay;
export const bodyFont = (_s: Style) => fontFamilies.Inter;
export const monoFont = () => "JetBrains Mono";
export const isExplainer = (s: Style) => s.theme === "explainer";
