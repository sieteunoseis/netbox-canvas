import { describe, expect, it } from 'vitest';
import { markerNode, markersFromNodes, nextMarkerNumber, renumberMarkers, type CanvasNode } from './graph';

const box = { id: 'dcim.device:1', type: 'object', position: { x: 100, y: 200 }, data: { key: 'dcim.device:1' } } as unknown as CanvasNode;

describe('step markers', () => {
  it('stores free badges absolute and attached ones relative to their box', () => {
    const nodes = [box, markerNode({ n: 1, x: 5, y: 6, on: '' }, undefined), markerNode({ n: 2, x: 10, y: -20, on: 'dcim.device:1' }, 'dcim.device:1')];
    expect(markersFromNodes(nodes)).toEqual([
      { n: 1, x: 5, y: 6, on: '' },
      { n: 2, x: 10, y: -20, on: 'dcim.device:1' },
    ]);
  });

  it('closes gaps and moves a badge to another number', () => {
    const a = markerNode({ n: 1, x: 0, y: 0, on: '' }, undefined);
    const b = markerNode({ n: 3, x: 0, y: 0, on: '' }, undefined);
    const c = markerNode({ n: 7, x: 0, y: 0, on: '' }, undefined);
    const gapless = renumberMarkers([a, b, c]);
    expect(gapless.map((n) => (n.data as { n: number }).n)).toEqual([1, 2, 3]);
    const moved = renumberMarkers(gapless, { id: c.id, to: 1 });
    expect(moved.map((n) => (n.data as { n: number }).n)).toEqual([2, 3, 1]);
    expect(nextMarkerNumber(moved)).toBe(4);
  });

  it('leaves the nodes alone when nothing changes', () => {
    const nodes = [box, markerNode({ n: 1, x: 0, y: 0, on: '' }, undefined)];
    expect(renumberMarkers(nodes)).toBe(nodes);
  });
});
