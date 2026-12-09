import { t } from '../i18n';

interface Props {
  /** Hex color without "#", or "" for the default. */
  value: string;
  onChange: (color: string) => void;
  disabled?: boolean;
}

/** Optional icon color of a shape or application: a color picker with "Use default". */
export function ColorInput({ value, onChange, disabled }: Props) {
  return (
    <div className="d-flex align-items-center gap-2">
      <input
        type="color"
        className="form-control form-control-color"
        value={`#${value || '607d8b'}`}
        disabled={disabled}
        onChange={(e) => onChange(e.target.value.slice(1).toLowerCase())}
      />
      {value ? (
        <button type="button" className="btn btn-sm btn-ghost-secondary" disabled={disabled} onClick={() => onChange('')}>
          {t('Use default')}
        </button>
      ) : (
        <span className="text-muted small">{t('Default: brand color or theme color')}</span>
      )}
    </div>
  );
}
