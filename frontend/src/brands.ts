/**
 * Brand logos on server-rendered pages (shape and application cards). The template renders a generic MDI icon with
 * data-nsc-brand="<slug>" (and data-nsc-color when the object has its own color); this swaps it for the Simple Icons
 * logo. The icon chunk is shared with the editor and only loaded when a page has a brand icon.
 */
import { isDarkHex, loadBrandIcons } from './brandLoader';

const SVG_NS = 'http://www.w3.org/2000/svg';

export function applyBrandIcons(root: ParentNode = document): void {
  const targets = Array.from(root.querySelectorAll<HTMLElement>('[data-nsc-brand]'));
  if (!targets.length) return;
  void loadBrandIcons().then((icons) => {
    for (const el of targets) {
      const icon = icons.get(el.dataset.nscBrand ?? '');
      if (!icon) continue; // unknown slug: keep the generic icon
      const own = el.dataset.nscColor;
      const fill = own ? `#${own}` : isDarkHex(icon.hex) ? 'currentColor' : `#${icon.hex}`;
      const svg = document.createElementNS(SVG_NS, 'svg');
      svg.setAttribute('viewBox', '0 0 24 24');
      svg.setAttribute('role', 'img');
      svg.setAttribute('aria-label', icon.title);
      svg.setAttribute('fill', fill);
      svg.setAttribute('class', 'nsc-brand-icon');
      const title = document.createElementNS(SVG_NS, 'title');
      title.textContent = icon.title;
      const path = document.createElementNS(SVG_NS, 'path');
      path.setAttribute('d', icon.path);
      svg.append(title, path);
      el.replaceWith(svg);
      // Without an own color the card's accent follows the brand color, like the logo
      const preview = svg.closest<HTMLElement>('.nsc-shape-preview');
      if (preview && !own && fill !== 'currentColor') preview.style.setProperty('--nsc-shape-color', fill);
    }
  });
}

applyBrandIcons();
