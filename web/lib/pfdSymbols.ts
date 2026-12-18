/**
 * Reusable PFD (process flow diagram) equipment symbol library.
 * Stable ids map from equipment_class; one glyph is shared everywhere on the diagram.
 * Geometry follows common PFD legend language (see piping-world.com PFD guide).
 */

export const PFD_SYMBOL_IDS = [
  "valve",
  "pump",
  "compressor",
  "exchanger",
  "vessel",
  "tank",
  "reactor",
  "column",
  "generic",
] as const;

export type PfdSymbolId = (typeof PFD_SYMBOL_IDS)[number];

export type PfdBounds = { x: number; y: number; w: number; h: number };

/** Map equipment_class → library id. Alias strings must stay process-agnostic (pack vocab guard). */
export function pfdSymbolFromClass(cls: string | null | undefined): PfdSymbolId {
  const c = (cls ?? "").toLowerCase();
  if (c.includes("valve")) return "valve";
  if (c.includes("exchanger") || c.includes("heater") || c.includes("boiler") || c.includes("reboiler")) {
    return "exchanger";
  }
  if (c.includes("compressor") || c.includes("blower") || c.includes("fan")) return "compressor";
  if (c.includes("reactor")) return "reactor";
  if (c.includes("tank") || c.includes("drum")) return "tank";
  if (c.includes("pump")) return "pump";
  if (c.includes("column") || c.includes("tower")) return "column";
  if (c.includes("vessel") || c.includes("scrubber")) return "vessel";
  return "generic";
}

/**
 * Place a symbol inside a layout cell, leaving room for tag (above) and type caption (below).
 * Bounds are the hit/pipe attachment box for that glyph.
 */
export function pfdSymbolBounds(cell: {
  x: number;
  y: number;
  w: number;
  h: number;
  cx: number;
  cy: number;
  shape: PfdSymbolId;
}): PfdBounds {
  const { x, y, w, h, cx, cy, shape } = cell;
  if (shape === "exchanger") {
    return { x: x + 2, y: y + 16, w: w - 4, h: Math.max(16, h - 32) };
  }
  if (shape === "reactor") {
    const rw = 32;
    return { x: cx - rw / 2, y: y + 13, w: rw, h: Math.max(24, h - 26) };
  }
  if (shape === "column") {
    const rw = 28;
    return { x: cx - rw / 2, y: y + 12, w: rw, h: Math.max(28, h - 24) };
  }
  if (shape === "compressor") {
    // Horizontal taper body for the plain trapezoid glyph.
    const th = Math.min(28, Math.max(16, h * 0.42));
    return { x: x + 10, y: cy - th / 2, w: Math.max(36, w - 20), h: th };
  }
  if (shape === "tank") {
    const rw = 42;
    return { x: cx - rw / 2, y: y + 13, w: rw, h: Math.max(24, h - 26) };
  }
  if (shape === "pump") {
    // Room for inlet/discharge arrows and the trapezoid base under the circle.
    const pw = Math.min(70, w - 8);
    const ph = Math.min(52, h - 18);
    return { x: cx - pw / 2, y: cy - ph / 2 + 2, w: pw, h: ph };
  }
  if (shape === "vessel") {
    const rw = 34;
    return { x: cx - rw / 2, y: y + 13, w: rw, h: Math.max(24, h - 26) };
  }
  if (shape === "generic") {
    return { x: x + 6, y: y + 13, w: Math.max(24, w - 12), h: Math.max(18, h - 26) };
  }
  // valve uses the full small cell
  return { x, y, w, h };
}

export function pfdRotatingBody(o: PfdBounds, shape: PfdSymbolId): { cx: number; cy: number; r: number } {
  // Pump glyph: circle sits in the upper portion; base occupies the bottom ~20%.
  if (shape === "pump") {
    const baseH = Math.max(5, o.h * 0.2);
    const r = Math.min(o.w * 0.36, (o.h - baseH) * 0.48);
    return { cx: o.x + o.w * 0.42, cy: o.y + r + 1, r };
  }
  const r = o.h / 2;
  return { cx: o.x + r, cy: o.y + r, r };
}
