import { describe, expect, it } from 'vitest';
import { computeSpotlight, type CanvasEdge, type CanvasNode } from './graph';

const obj = (id: string, extra: Partial<CanvasNode> = {}) =>
  ({ id, type: 'object', position: { x: 0, y: 0 }, data: { key: id }, ...extra }) as unknown as CanvasNode;
const group = (id: string, extra: Partial<CanvasNode> = {}) =>
  ({ id, type: 'group', position: { x: 0, y: 0 }, data: {}, ...extra }) as unknown as CanvasNode;
const edge = (id: string, source: string, target: string) => ({ id, source, target }) as CanvasEdge;

describe('computeSpotlight', () => {
  const edges = [edge('e1', 'a', 'b'), edge('e2', 'b', 'c'), edge('e3', 'c', 'd')];

  it('is off without a selection', () => {
    expect(computeSpotlight([obj('a'), obj('b')], edges)).toBeNull();
  });

  it('lights the selected node, its direct neighbours and their lines', () => {
    const s = computeSpotlight([obj('a'), obj('b', { selected: true }), obj('c'), obj('d')], edges)!;
    expect([...s.nodes].sort()).toEqual(['a', 'b', 'c']);
    expect([...s.edges].sort()).toEqual(['e1', 'e2']);
  });

  it('lights the members of a selected group and their neighbours, and groups holding lit nodes', () => {
    const nodes = [
      group('g1', { selected: true }), obj('b', { parentId: 'g1' }),
      group('g2'), obj('a', { parentId: 'g2' }), obj('c'), obj('d'),
    ];
    const s = computeSpotlight(nodes, edges)!;
    expect([...s.nodes].sort()).toEqual(['a', 'b', 'c', 'g1', 'g2']);
    expect(s.nodes.has('d')).toBe(false);
  });

  it('lights a selected connection and its two ends', () => {
    const flowEdge = (id: string, source: string, target: string, flowId: number) =>
      ({ id, source, target, data: { kind: 'flow', flow: { id: flowId } } }) as unknown as CanvasEdge;
    const list = [...edges, flowEdge('f7', 'a', 'd', 7)];
    const s = computeSpotlight([obj('a'), obj('b'), obj('c'), obj('d', { parentId: 'g' }), group('g')], list, 7)!;
    expect([...s.nodes].sort()).toEqual(['a', 'd', 'g']);
    expect([...s.edges]).toEqual(['f7']);
    expect(computeSpotlight([obj('a')], list, 99)).toBeNull();
  });
});
