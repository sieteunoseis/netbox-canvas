/**
 * Brand logos from Simple Icons (CC0, https://simpleicons.org), stored as "si-<slug>". The ~3,500 icons are loaded as a
 * separate chunk the first time one is shown. No React here: the card pages (brands.ts) use this loader too.
 */
export interface BrandIcon {
  slug: string;
  title: string;
  hex: string;
  path: string;
}

let cache: Map<string, BrandIcon> | null = null;
let pending: Promise<Map<string, BrandIcon>> | null = null;

/** The brand icon map if it is loaded already, else null. */
export function getLoadedBrandIcons(): Map<string, BrandIcon> | null {
  return cache;
}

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

/** Very dark brand colors (black logos such as Apple or GitHub) would vanish on the dark theme. */
export function isDarkHex(hex: string): boolean {
  const n = parseInt(hex, 16);
  if (Number.isNaN(n)) return false;
  const r = (n >> 16) & 255;
  const g = (n >> 8) & 255;
  const b = n & 255;
  return 0.2126 * r + 0.7152 * g + 0.0722 * b < 48;
}
