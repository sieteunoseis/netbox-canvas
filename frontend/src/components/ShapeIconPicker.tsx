import { useMemo, useState } from 'react';
import { useBrandIcons } from '../brandIcons';
import { DEFAULT_SHAPE_ICON, GENERIC_SHAPE_ICONS, MDI_BRAND_ICONS } from '../shapeIcons';
import { t } from '../i18n';
import { Icon } from './Icon';

interface Props {
  value: string;
  onChange: (icon: string) => void;
  color?: string;
  disabled?: boolean;
  /** Icons on the "Generic" tab; default: the shape icons. */
  generic?: Array<[string, string]>;
  /** Icon used when the value is empty (picking it stores ""). */
  defaultIcon?: string;
}

const MAX_BRANDS = 120;

/** Icon picker for shapes and applications: generic icons, brand logos (searchable) or any "mdi-…" name typed in. */
export function ShapeIconPicker({
  value, onChange, color, disabled, generic: genericIcons = GENERIC_SHAPE_ICONS, defaultIcon = DEFAULT_SHAPE_ICON,
}: Props) {
  const [tab, setTab] = useState<'generic' | 'brands'>(value.startsWith('si-') ? 'brands' : 'generic');
  const [q, setQ] = useState('');
  const brands = useBrandIcons(tab === 'brands');
  const current = value || defaultIcon;
  const needle = q.trim().toLowerCase();

  const generic = useMemo(
    () => genericIcons.filter(([icon, label]) => !needle || label.toLowerCase().includes(needle) || icon.includes(needle)),
    [genericIcons, needle],
  );
  const brandList = useMemo(() => {
    const mdi = MDI_BRAND_ICONS.filter(([icon, label]) => !needle || label.toLowerCase().includes(needle) || icon.includes(needle));
    const si: Array<[string, string]> = [];
    if (brands) {
      for (const icon of brands.values()) {
        if (!needle || icon.title.toLowerCase().includes(needle) || icon.slug.includes(needle)) {
          si.push([`si-${icon.slug}`, icon.title]);
        }
      }
      si.sort((a, b) => {
        // Exact and prefix matches first
        const rank = (l: string) => (l.toLowerCase() === needle ? 0 : l.toLowerCase().startsWith(needle) ? 1 : 2);
        return rank(a[1]) - rank(b[1]) || a[1].localeCompare(b[1]);
      });
    }
    return [...mdi, ...si];
  }, [brands, needle]);
  const shown = tab === 'generic' ? generic : brandList.slice(0, MAX_BRANDS);

  return (
    <div className="nsc-shape-icon-picker">
      <div className="d-flex align-items-center gap-2 mb-2">
        <span className="nsc-shape-icon-current" title={current}><Icon name={current} color={color} /></span>
        <div className="btn-group btn-group-sm" role="tablist">
          <button type="button" className={`btn btn-outline-secondary${tab === 'generic' ? ' active' : ''}`} onClick={() => setTab('generic')}>
            {t('Generic')}
          </button>
          <button type="button" className={`btn btn-outline-secondary${tab === 'brands' ? ' active' : ''}`} onClick={() => setTab('brands')}>
            {t('Brands')}
          </button>
        </div>
        <input
          type="search"
          className="form-control form-control-sm"
          placeholder={tab === 'brands' ? t('Search brands, e.g. cisco') : t('Search…')}
          value={q}
          disabled={disabled}
          onChange={(e) => setQ(e.target.value)}
        />
      </div>
      <div className="nsc-icon-picker nsc-shape-icon-grid" role="radiogroup" aria-label={t('Icon')}>
        {tab === 'brands' && !brands && <div className="text-muted small p-2">{t('Loading…')}</div>}
        {shown.map(([icon, label]) => (
          <button
            key={icon}
            type="button"
            role="radio"
            aria-checked={current === icon}
            className={`nsc-icon-option${current === icon ? ' active' : ''}`}
            title={`${t(label)} (${icon})`}
            disabled={disabled}
            onClick={() => onChange(icon === defaultIcon ? '' : icon)}
          >
            <Icon name={icon} />
          </button>
        ))}
        {shown.length === 0 && (tab === 'generic' || brands) && <div className="text-muted small p-2">{t('No results')}</div>}
      </div>
      {tab === 'brands' && brandList.length > MAX_BRANDS && (
        <div className="form-text">{t('{shown} of {count}, refine your search', { shown: MAX_BRANDS, count: brandList.length })}</div>
      )}
      <div className="form-text">
        {t('Any Material Design icon works too: type its name, e.g. mdi-badge-account.')}{' '}
        <input
          className="form-control form-control-sm d-inline-block w-auto ms-1"
          value={value}
          placeholder="mdi-…"
          disabled={disabled}
          maxLength={100}
          onChange={(e) => onChange(e.target.value.trim().toLowerCase())}
        />
      </div>
    </div>
  );
}
