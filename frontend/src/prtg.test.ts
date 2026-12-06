import { describe, expect, it } from 'vitest';
import { exportable, prtgLabel, prtgPoller, splitStatus } from './prtg';

function el(...classes: string[]): HTMLElement {
  const set = new Set(classes);
  return { classList: { contains: (c: string) => set.has(c) } } as unknown as HTMLElement;
}

describe('prtg overlay', () => {
  it('keeps PRTG dots and resize handles out of exports', () => {
    expect(exportable(el('nsc-prtg-dot', 'nsc-no-export'))).toBe(false);
    expect(exportable(el('react-flow__resize-control'))).toBe(false);
    expect(exportable(el('nsc-node'))).toBe(true);
    expect(exportable({} as HTMLElement)).toBe(true); // text nodes have no classList
  });

  it('labels states', () => {
    expect(prtgLabel('down')).toBe('Down');
    expect(prtgLabel('something')).toBe('Unknown');
  });

  it('separates an error answer from a status map', () => {
    expect(splitStatus({ error: 'PRTG is not configured' })).toEqual({ entries: {}, error: 'PRTG is not configured' });
    const entries = { 'dcim.device:1': { status: 'up', url: 'u' } };
    expect(splitStatus(entries)).toEqual({ entries, error: '' });
  });
});

describe('prtg poller', () => {
  it('ignores an answer that arrives after the overlay was switched off', async () => {
    let resolve: (v: Record<string, unknown>) => void = () => {};
    const applied: unknown[] = [];
    const poller = prtgPoller(() => new Promise((r) => { resolve = r; }), (e) => applied.push(e), () => {});
    const pending = poller.load();
    poller.cancel();
    resolve({ 'dcim.device:1': { status: 'up', url: 'u' } });
    await pending;
    expect(applied).toEqual([]);
  });

  it('clears the dots and reports once when the request fails', async () => {
    const applied: unknown[] = [];
    const reports: string[] = [];
    const poller = prtgPoller(() => Promise.reject(new Error('offline')), (e) => applied.push(e), (m) => reports.push(m));
    await poller.load();
    await poller.load();
    expect(applied).toEqual([{}, {}]);
    expect(reports).toEqual(['offline']);
  });
});
