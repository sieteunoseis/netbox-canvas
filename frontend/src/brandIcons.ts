/**
 * Brand logos from Simple Icons (CC0, https://simpleicons.org), stored as "si-<slug>". The ~3,500 icons are loaded as a
 * separate chunk the first time one is shown or the picker opens, so canvases without brand logos never load them.
 */
import { useEffect, useState } from 'react';

export interface BrandIcon {
  slug: string;
  title: string;
  hex: string;
  path: string;
}

let cache: Map<string, BrandIcon> | null = null;
let pending: Promise<Map<string, BrandIcon>> | null = null;

export function loadBrandIcons(): Promise<Map<string, BrandIcon>> {
  if (cache) return Promise.resolve(cache);
  if (!pending) {
    pending = import('simple-icons').then((mod) => {
      const map = new Map<string, BrandIcon>();
      for (const value of Object.values(mod as Record<string, unknown>)) {
        if (value && typeof value === 'object' && 'slug' in value && 'path' in value) {
          const icon = value as BrandIcon;
          map.set(icon.slug, { slug: icon.slug, title: icon.title, hex: icon.hex, path: icon.path });
        }
      }
      cache = map;
      return map;
    });
  }
  return pending;
}

/** The brand icon map once loaded (null before); `enabled = false` skips loading. */
export function useBrandIcons(enabled = true): Map<string, BrandIcon> | null {
  const [icons, setIcons] = useState(cache);
  useEffect(() => {
    if (!enabled || icons) return undefined;
    let alive = true;
    void loadBrandIcons().then((m) => alive && setIcons(m));
    return () => {
      alive = false;
    };
  }, [enabled, icons]);
  return icons;
}

export const BRAND_PREFIX = 'si-';

export function isBrandIcon(name: string | null | undefined): boolean {
  return !!name && name.startsWith(BRAND_PREFIX);
}

/** Very dark brand colors (black logos such as Apple or GitHub) would vanish on the dark theme. */
export function isDarkHex(hex: string): boolean {
  const n = parseInt(hex, 16);
  if (Number.isNaN(n)) return false;
  const r = (n >> 16) & 255;
  const g = (n >> 8) & 255;
  const b = n & 255;
  return 0.2126 * r + 0.7152 * g + 0.0722 * b < 48;
}
