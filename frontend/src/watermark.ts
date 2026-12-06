import type { Rect } from './ends';

/** Watermark look; the same as the server-drawn picture (thumbnail.py WATERMARK_*). */
export const WATERMARK_ANGLE = -30;
export const WATERMARK_OPACITY = 0.1;
export const WATERMARK_COLOR = '#6c757d';

export interface WatermarkTile {
  x: number;
  y: number;
  fontSize: number;
}

/**
 * Centres of the watermark texts covering `bounds` (same tiling as thumbnail.watermark_tiles). The grid runs along
 * the text direction: texts about 1.4 (bold) text widths apart along a line, lines 3 font sizes apart, every other
 * line shifted by half a step, so rotated texts never run into each other. No text, no tiles.
 */
export function watermarkTiles(bounds: Rect, text: string): WatermarkTile[] {
  if (!text) return [];
  const { x, y, width, height } = bounds;
  const fontSize = Math.min(96, Math.max(24, Math.min(width, height) / 12));
  const along = Math.max(text.length * fontSize * 0.75 * 1.4, fontSize * 4);
  const across = fontSize * 3;
  const angle = (WATERMARK_ANGLE * Math.PI) / 180;
  const [ux, uy] = [Math.cos(angle), Math.sin(angle)];
  const [vx, vy] = [-uy, ux];
  const [mx, my] = [x + width / 2, y + height / 2];
  const reach = Math.hypot(width, height) / 2 + along;
  const nAlong = Math.ceil(reach / along);
  const nAcross = Math.ceil(reach / across);
  const round = (v: number) => Math.round(v * 100) / 100;
  const tiles: WatermarkTile[] = [];
  for (let j = -nAcross; j <= nAcross; j += 1) {
    const shift = j % 2 ? along / 2 : 0;
    for (let i = -nAlong; i <= nAlong; i += 1) {
      const d = i * along + shift;
      const cx = mx + d * ux + j * across * vx;
      const cy = my + d * uy + j * across * vy;
      if (cx >= x - along / 2 && cx <= x + width + along / 2 && cy >= y - across && cy <= y + height + across) {
        tiles.push({ x: round(cx), y: round(cy), fontSize });
      }
    }
  }
  return tiles;
}
