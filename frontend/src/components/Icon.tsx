import { isBrandIcon, isDarkHex, useBrandIcons } from '../brandIcons';
import { getCustomIcon, isCustomIcon } from '../customIcons';
import { DEFAULT_SHAPE_ICON } from '../shapeIcons';

interface Props {
  /** "mdi-<name>", "si-<slug>" (brand logo) or "custom-<slug>" (uploaded picture). */
  name: string;
  /** Hex color without "#"; empty uses the brand color (logos) or the inherited text color. Not for pictures. */
  color?: string | null;
  className?: string;
}

/**
 * An icon from NetBox's Material Design Icons font, a Simple Icons brand logo drawn as inline SVG, or an uploaded
 * custom picture drawn as <img> (never inline, so an SVG upload cannot run scripts).
 */
export function Icon({ name, color, className = '' }: Props) {
  const brand = isBrandIcon(name);
  const icons = useBrandIcons(brand);
  const style = color ? { color: `#${color}` } : undefined;
  const extra = className ? ` ${className}` : '';
  if (isCustomIcon(name)) {
    const custom = getCustomIcon(name);
    if (custom) {
      return <img className={`nsc-custom-icon${extra}`} src={custom.url} alt={custom.name} title={custom.name} draggable={false} />;
    }
    // Unknown or deleted icon
    return <i className={`mdi ${DEFAULT_SHAPE_ICON}${extra}`} style={style} />;
  }
  if (!brand) return <i className={`mdi ${name}${extra}`} style={style} />;
  const icon = icons?.get(name.slice(3));
  if (!icon) {
    // Not loaded yet, or an unknown slug
    return <i className={`mdi ${DEFAULT_SHAPE_ICON}${extra}`} style={style} />;
  }
  const fill = color ? `#${color}` : isDarkHex(icon.hex) ? 'currentColor' : `#${icon.hex}`;
  return (
    <svg className={`nsc-brand-icon${extra}`} viewBox="0 0 24 24" role="img" aria-label={icon.title} fill={fill}>
      <title>{icon.title}</title>
      <path d={icon.path} />
    </svg>
  );
}
