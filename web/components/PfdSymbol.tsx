import type { PfdBounds, PfdSymbolId } from "@/lib/pfdSymbols";

/**
 * Single reusable PFD glyph. Pass a library id + bounds; stroke comes from `className`
 * (status / focus / hover). Line-symbol language: white fill, consistent outline.
 */
export function PfdSymbol({
  id,
  bounds: o,
  className,
}: {
  id: PfdSymbolId;
  bounds: PfdBounds;
  className: string;
}) {
  const cx = o.x + o.w / 2;
  const cy = o.y + o.h / 2;
  const fill = "#ffffff";

  if (id === "valve") {
    // Control valve: two triangles (bowtie) + stem + handwheel.
    const inset = Math.max(1.5, Math.min(o.w, o.h) * 0.1);
    const half = Math.max(3.5, Math.min(o.w, o.h) * 0.36);
    const wheelR = Math.max(2.2, Math.min(o.w, o.h) * 0.18);
    const stemTop = o.y + Math.max(1, o.h * 0.06);
    return (
      <g className="pfd-symbol" data-pfd={id}>
        <path
          className={className}
          fill={fill}
          d={`M ${o.x + inset} ${cy - half} L ${cx} ${cy} L ${o.x + inset} ${cy + half} Z M ${o.x + o.w - inset} ${cy - half} L ${cx} ${cy} L ${o.x + o.w - inset} ${cy + half} Z`}
        />
        <path d={`M ${cx} ${cy} V ${stemTop + wheelR}`} className="eq-line" />
        <circle cx={cx} cy={stemTop + wheelR} r={wheelR} className={className} fill={fill} />
      </g>
    );
  }

  if (id === "pump") {
    // Classic centrifugal (reference): open circle, left inlet arrow into center,
    // discharge arrow leaving at top-right tangent, trapezoid base under the circle.
    const baseH = Math.max(5, o.h * 0.2);
    const r = Math.min(o.w * 0.36, (o.h - baseH) * 0.48);
    const ccx = o.x + o.w * 0.42;
    const ccy = o.y + r + 1;
    const baseTop = ccy + r * 0.72;
    const baseBot = Math.min(o.y + o.h, baseTop + baseH);
    const baseHalfTop = r * 0.55;
    const baseHalfBot = r * 0.95;
    const inX0 = o.x;
    const inX1 = ccx - r * 0.15;
    // Discharge leaves from the top tangent and runs right.
    const outX0 = ccx;
    const outX1 = o.x + o.w;
    const outY = ccy - r;
    const ah = Math.max(3.5, r * 0.22); // arrowhead size
    return (
      <g className="pfd-symbol" data-pfd={id}>
        <circle cx={ccx} cy={ccy} r={r} className={className} style={{ fill: "none" }} />
        {/* trapezoid base */}
        <path
          d={`M ${ccx - baseHalfTop} ${baseTop} L ${ccx + baseHalfTop} ${baseTop} L ${ccx + baseHalfBot} ${baseBot} L ${ccx - baseHalfBot} ${baseBot} Z`}
          className={className}
          style={{ fill: "none" }}
        />
        {/* inlet → into center */}
        <path d={`M ${inX0} ${ccy} H ${inX1}`} className={className} style={{ fill: "none" }} />
        <path
          d={`M ${inX1} ${ccy} L ${inX1 - ah} ${ccy - ah * 0.55} M ${inX1} ${ccy} L ${inX1 - ah} ${ccy + ah * 0.55}`}
          className={className}
          style={{ fill: "none" }}
        />
        {/* discharge from top tangent → right */}
        <path d={`M ${outX0} ${outY} H ${outX1}`} className={className} style={{ fill: "none" }} />
        <path
          d={`M ${outX1} ${outY} L ${outX1 - ah} ${outY - ah * 0.55} M ${outX1} ${outY} L ${outX1 - ah} ${outY + ah * 0.55}`}
          className={className}
          style={{ fill: "none" }}
        />
      </g>
    );
  }

  if (id === "compressor") {
    // Plain PFD taper: trapezoid (wide left → narrow right), no rings/vanes.
    const inset = Math.max(2, o.h * 0.12);
    const dTrap = [
      `M ${o.x} ${o.y}`,
      `L ${o.x + o.w} ${o.y + inset}`,
      `L ${o.x + o.w} ${o.y + o.h - inset}`,
      `L ${o.x} ${o.y + o.h}`,
      "Z",
    ].join(" ");
    return (
      <g className="pfd-symbol" data-pfd={id}>
        <path d={dTrap} className={className} style={{ fill: "none" }} />
      </g>
    );
  }

  if (id === "exchanger") {
    // Shell-and-tube: horizontal oval shell with crossing tube-side path.
    const ry = o.h / 2;
    return (
      <g className="pfd-symbol" data-pfd={id}>
        <rect x={o.x} y={o.y} width={o.w} height={o.h} rx={ry} className={className} fill={fill} />
        <path
          d={`M ${o.x + ry * 0.6} ${o.y + o.h * 0.28} H ${o.x + o.w - ry * 0.6} M ${o.x + ry * 0.6} ${o.y + o.h * 0.5} H ${o.x + o.w - ry * 0.6} M ${o.x + ry * 0.6} ${o.y + o.h * 0.72} H ${o.x + o.w - ry * 0.6}`}
          className="eq-line"
        />
        <path
          d={`M ${o.x + o.w * 0.28} ${o.y + 2} L ${o.x + o.w * 0.72} ${o.y + o.h - 2} M ${o.x + o.w * 0.72} ${o.y + 2} L ${o.x + o.w * 0.28} ${o.y + o.h - 2}`}
          className="eq-line"
        />
      </g>
    );
  }

  if (id === "vessel") {
    // Vertical process vessel with elliptical heads.
    const dish = Math.min(o.w * 0.48, 10);
    const d = [
      `M ${o.x} ${o.y + dish}`,
      `Q ${o.x} ${o.y} ${cx} ${o.y}`,
      `Q ${o.x + o.w} ${o.y} ${o.x + o.w} ${o.y + dish}`,
      `L ${o.x + o.w} ${o.y + o.h - dish}`,
      `Q ${o.x + o.w} ${o.y + o.h} ${cx} ${o.y + o.h}`,
      `Q ${o.x} ${o.y + o.h} ${o.x} ${o.y + o.h - dish}`,
      "Z",
    ].join(" ");
    return (
      <g className="pfd-symbol" data-pfd={id}>
        <path d={d} className={className} fill={fill} />
      </g>
    );
  }

  if (id === "tank") {
    // Fixed cone-roof tank: cylinder + triangular roof.
    const roof = Math.max(8, o.h * 0.22);
    const wallH = Math.max(12, o.h - roof);
    return (
      <g className="pfd-symbol" data-pfd={id}>
        <path
          d={`M ${o.x} ${o.y + roof} L ${cx} ${o.y} L ${o.x + o.w} ${o.y + roof} Z`}
          className={className}
          fill={fill}
        />
        <rect x={o.x} y={o.y + roof} width={o.w} height={wallH} className={className} fill={fill} />
      </g>
    );
  }

  if (id === "reactor") {
    // Reaction vessel with mixer stem (PFD agitator cue).
    const dish = Math.min(o.w * 0.45, 9);
    const d = [
      `M ${o.x} ${o.y + dish}`,
      `Q ${o.x} ${o.y} ${cx} ${o.y}`,
      `Q ${o.x + o.w} ${o.y} ${o.x + o.w} ${o.y + dish}`,
      `L ${o.x + o.w} ${o.y + o.h - dish}`,
      `Q ${o.x + o.w} ${o.y + o.h} ${cx} ${o.y + o.h}`,
      `Q ${o.x} ${o.y + o.h} ${o.x} ${o.y + o.h - dish}`,
      "Z",
    ].join(" ");
    const stemBot = o.y + o.h - dish - 6;
    return (
      <g className="pfd-symbol" data-pfd={id}>
        <path d={d} className={className} fill={fill} />
        <path d={`M ${cx} ${o.y + dish + 4} V ${stemBot}`} className="eq-line" />
        <path d={`M ${cx - o.w * 0.28} ${stemBot} H ${cx + o.w * 0.28}`} className="eq-line" />
      </g>
    );
  }

  if (id === "column") {
    // Trayed column: tall rectangle with tray lines + dish top/bottom.
    const dish = Math.min(o.w * 0.45, 7);
    const d = [
      `M ${o.x} ${o.y + dish}`,
      `Q ${o.x} ${o.y} ${cx} ${o.y}`,
      `Q ${o.x + o.w} ${o.y} ${o.x + o.w} ${o.y + dish}`,
      `L ${o.x + o.w} ${o.y + o.h - dish}`,
      `Q ${o.x + o.w} ${o.y + o.h} ${cx} ${o.y + o.h}`,
      `Q ${o.x} ${o.y + o.h} ${o.x} ${o.y + o.h - dish}`,
      "Z",
    ].join(" ");
    const trays = [0.3, 0.45, 0.6, 0.75]
      .map((t) => `M ${o.x + 2} ${o.y + o.h * t} H ${o.x + o.w - 2}`)
      .join(" ");
    return (
      <g className="pfd-symbol" data-pfd={id}>
        <path d={d} className={className} fill={fill} />
        <path d={trays} className="eq-line" />
      </g>
    );
  }

  // Generic equipment package.
  return (
    <g className="pfd-symbol" data-pfd="generic">
      <rect x={o.x} y={o.y} width={o.w} height={o.h} rx={2} className={className} fill={fill} />
    </g>
  );
}
