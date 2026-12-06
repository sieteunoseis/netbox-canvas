import { describe, expect, it } from 'vitest';
import { watermarkTiles } from './watermark';

describe('watermark', () => {
  it('has no tiles without text', () => {
    expect(watermarkTiles({ x: 0, y: 0, width: 1000, height: 600 }, '')).toEqual([]);
  });

  it('covers the whole drawing', () => {
    const tiles = watermarkTiles({ x: 0, y: 0, width: 1000, height: 600 }, 'CONFIDENTIAL');
    const xs = tiles.map((t) => t.x);
    const ys = tiles.map((t) => t.y);
    expect(Math.min(...xs)).toBeLessThanOrEqual(0);
    expect(Math.max(...xs)).toBeGreaterThanOrEqual(1000);
    expect(Math.min(...ys)).toBeLessThanOrEqual(0);
    expect(Math.max(...ys)).toBeGreaterThanOrEqual(600);
    expect(tiles.every((t) => t.fontSize >= 24)).toBe(true);
  });

  it('matches the server-drawn tiling (thumbnail.watermark_tiles)', () => {
    // Python: watermark_tiles(0, 0, 1000, 600, 'CONFIDENTIAL') -> first tile and count
    const tiles = watermarkTiles({ x: 0, y: 0, width: 1000, height: 600 }, 'CONFIDENTIAL');
    expect(tiles[0].x).toBeCloseTo(2.2, 1);
    expect(tiles[0].y).toBeCloseTo(67.79, 1);
    expect(tiles[0].fontSize).toBe(50);
    expect(tiles.length).toBe(13);
  });
});
