import { ViewportPortal } from '@xyflow/react';
import type { Rect } from '../ends';
import { WATERMARK_ANGLE, WATERMARK_COLOR, WATERMARK_OPACITY, watermarkTiles } from '../watermark';

/**
 * Text repeated diagonally over the drawing, in flow coordinates (so it moves, zooms and is part of the PNG, SVG and
 * PDF exports, which capture the viewport). Clipped to the drawing plus the export padding, so it covers what gets
 * exported without spilling over the whole editor. Clicks go through to the canvas.
 */
export function Watermark({ text, bounds }: { text: string; bounds: Rect }) {
  const tiles = watermarkTiles(bounds, text);
  if (!tiles.length) return null;
  // The export padding around the drawing (App.exportImage)
  const margin = 40;
  const box = { x: bounds.x - margin, y: bounds.y - margin, w: bounds.width + 2 * margin, h: bounds.height + 2 * margin };
  return (
    <ViewportPortal>
      <svg
        className="nsc-watermark"
        aria-hidden="true"
        width={box.w}
        height={box.h}
        viewBox={`${box.x} ${box.y} ${box.w} ${box.h}`}
        style={{ transform: `translate(${box.x}px, ${box.y}px)` }}
      >
        <g opacity={WATERMARK_OPACITY} fill={WATERMARK_COLOR} fontWeight={700}>
          {tiles.map((t) => (
            <text
              key={`${t.x},${t.y}`}
              x={t.x}
              y={t.y}
              fontSize={t.fontSize}
              textAnchor="middle"
              dominantBaseline="middle"
              transform={`rotate(${WATERMARK_ANGLE} ${t.x} ${t.y})`}
            >
              {text}
            </text>
          ))}
        </g>
      </svg>
    </ViewportPortal>
  );
}
