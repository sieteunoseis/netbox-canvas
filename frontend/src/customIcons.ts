/**
 * Custom icons: pictures users uploaded in NetBox (Canvas → Custom Icons), stored as "custom-<slug>". The editor gets
 * the whole list once in its config; an icon uploaded after the editor opened shows after a reload.
 */
export interface CustomIcon {
  slug: string;
  name: string;
  url: string;
}

export const CUSTOM_PREFIX = 'custom-';

let icons = new Map<string, CustomIcon>();
let uploadUrl: string | null = null;

export function setCustomIcons(list: CustomIcon[] | undefined, addUrl?: string | null): void {
  icons = new Map((list ?? []).map((icon) => [icon.slug, icon]));
  uploadUrl = addUrl ?? null;
}

export function isCustomIcon(name: string | null | undefined): boolean {
  return !!name && name.startsWith(CUSTOM_PREFIX);
}

/** The uploaded icon of a "custom-<slug>" name, or undefined (other icon sets, unknown or deleted slug). */
export function getCustomIcon(name: string | null | undefined): CustomIcon | undefined {
  return isCustomIcon(name) ? icons.get(name!.slice(CUSTOM_PREFIX.length)) : undefined;
}

/** Every custom icon, by name. */
export function listCustomIcons(): CustomIcon[] {
  return [...icons.values()].sort((a, b) => a.name.localeCompare(b.name));
}

/** Upload page for a new custom icon, or null when the user may not add one. */
export function customIconUploadUrl(): string | null {
  return uploadUrl;
}
