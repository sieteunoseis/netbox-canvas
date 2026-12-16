/**
 * Brand logos for the editor: the loader (brandLoader.ts) plus a React hook. The ~3,500 icons are loaded as a separate
 * chunk the first time one is shown or the picker opens, so canvases without brand logos never load them.
 */
import { useEffect, useState } from 'react';
import { type BrandIcon, getLoadedBrandIcons, isDarkHex, loadBrandIcons } from './brandLoader';

export { type BrandIcon, isDarkHex, loadBrandIcons };

/** The brand icon map once loaded (null before); `enabled = false` skips loading. */
export function useBrandIcons(enabled = true): Map<string, BrandIcon> | null {
  const [icons, setIcons] = useState(getLoadedBrandIcons());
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

