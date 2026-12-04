import { describe, expect, it } from 'vitest';
import paths from '../../netbox_service_canvas/mdi_paths.py?raw';
import * as icons from './shapeIcons';

describe('shape icons', () => {
  it('can all be drawn in the server-side canvas image (mdi_paths.py)', () => {
    const offered = Object.values(icons)
      .filter(Array.isArray)
      .flatMap((list) => (list as Array<[string, string]>).map(([name]) => name))
      .filter((name) => name.startsWith('mdi-'));
    expect(offered.length).toBeGreaterThan(40);
    expect(offered.filter((name) => !paths.includes(`'${name}':`))).toEqual([]);
  });
});
