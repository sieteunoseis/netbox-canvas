import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { afterEach, describe, expect, it } from 'vitest';
import { Icon } from './components/Icon';
import { nodeIcon } from './components/ObjectNode';
import { ShapeIconPicker } from './components/ShapeIconPicker';
import { customIconUploadUrl, getCustomIcon, listCustomIcons, setCustomIcons } from './customIcons';
import type { ObjectDescriptor } from './types';

const ICONS = [
  { slug: 'vocera', name: 'Vocera', url: '/media/netbox-canvas-icons/vocera.png' },
  { slug: 'spok', name: 'Spok', url: '/media/netbox-canvas-icons/spok.webp' },
];

const html = (el: Parameters<typeof renderToStaticMarkup>[0]) => renderToStaticMarkup(el);

describe('custom icons', () => {
  afterEach(() => setCustomIcons(undefined));

  it('registry: lookup by "custom-<slug>", sorted list, upload URL only when allowed', () => {
    setCustomIcons(ICONS, '/plugins/service-canvas/custom-icons/add/');
    expect(getCustomIcon('custom-vocera')?.url).toBe('/media/netbox-canvas-icons/vocera.png');
    expect(getCustomIcon('custom-nope')).toBeUndefined();
    expect(getCustomIcon('mdi-vocera')).toBeUndefined();
    expect(listCustomIcons().map((i) => i.name)).toEqual(['Spok', 'Vocera']);
    expect(customIconUploadUrl()).toBe('/plugins/service-canvas/custom-icons/add/');
    setCustomIcons(ICONS, null);
    expect(customIconUploadUrl()).toBeNull();
  });

  it('Icon renders a known custom icon as <img>, ignoring the color', () => {
    setCustomIcons(ICONS);
    const out = html(createElement(Icon, { name: 'custom-vocera', color: 'ff0000' }));
    expect(out).toContain('<img class="nsc-custom-icon" src="/media/netbox-canvas-icons/vocera.png" alt="Vocera"');
    expect(out).not.toContain('ff0000');
  });

  it('Icon falls back to the default icon for an unknown custom icon', () => {
    setCustomIcons(ICONS);
    const out = html(createElement(Icon, { name: 'custom-deleted' }));
    expect(out).not.toContain('<img');
    expect(out).toContain('mdi-shape-outline');
  });

  it('picker opens on the Custom tab for a custom icon and lists the uploads', () => {
    setCustomIcons(ICONS, '/add/');
    const out = html(createElement(ShapeIconPicker, { value: 'custom-spok', onChange: () => {} }));
    expect(out).toMatch(/btn btn-outline-secondary active"[^>]*>Custom</);
    expect(out).toContain('title="Spok (custom-spok)"');
    expect(out).toContain('title="Vocera (custom-vocera)"');
    expect(out).toContain('href="/add/"');
  });

  it('picker Custom tab without uploads says how to add them', () => {
    setCustomIcons([], null);
    const out = html(createElement(ShapeIconPicker, { value: 'custom-x', onChange: () => {} }));
    expect(out).toContain('No custom icons yet');
    expect(out).not.toContain('Upload icon');
  });
});

describe('canvas link icon', () => {
  const link = (extra: Partial<NonNullable<ObjectDescriptor['canvas_link']>> = {}) => ({
    key: 'netbox_service_canvas.canvas:2', type: 'canvas', id: 2, name: 'UC A SIDE', url: '/x',
    canvas_link: { detail_url: '/c/2/', node_count: 3, ...extra },
  }) as unknown as ObjectDescriptor;

  it('uses the linked canvas icon, else the generic link icon', () => {
    expect(nodeIcon(link({ icon: 'custom-vocera' }))).toBe('custom-vocera');
    expect(nodeIcon(link({ icon: '' }))).toBe('mdi-open-in-app');
    expect(nodeIcon(link())).toBe('mdi-open-in-app');
  });
});
