import { isBrandIcon, isDarkHex, useBrandIcons } from '../brandIcons';
import { DEFAULT_SHAPE_ICON } from '../shapeIcons';

interface Props {
  /** "mdi-<name>" or "si-<slug>" (brand logo). */
  name: string;
  /** Hex color without "#"; empty uses the brand color (logos) or the inherited text color. */
  color?: string | null;
  className?: string;
}

/** An icon from NetBox's Material Design Icons font, or a Simple Icons brand logo drawn as inline SVG. */
export function Icon({ name, color, className = '' }: Props) {
  const brand = isBrandIcon(name);
  const icons = useBrandIcons(brand);
  const style = color ? { color: `#${color}` } : undefined;
  if (!brand) return <i className={`mdi ${name}${className ? ` ${className}` : ''}`} style={style} />;
  const icon = icons?.get(name.slice(3));
  if (!icon) {
    // Not loaded yet, or an unknown slug
    return <i className={`mdi ${DEFAULT_SHAPE_ICON}${className ? ` ${className}` : ''}`} style={style} />;
  }
  const fill = color ? `#${color}` : isDarkHex(icon.hex) ? 'currentColor' : `#${icon.hex}`;
  return (
    <svg className={`nsc-brand-icon${className ? ` ${className}` : ''}`} viewBox="0 0 24 24" role="img" aria-label={icon.title} fill={fill}>
      <title>{icon.title}</title>
      <path d={icon.path} />
    </svg>
  );
}
