import { LINE_COLORS, LINE_SHAPES } from '../choices';
import { useEditor } from '../context';
import { SIDES, type Side } from '../ends';
import { t } from '../i18n';
import type { EdgeStyle, LineShape } from '../types';

const SIDE_LABELS: Record<Side, string> = {
  'top-left': 'Top left', 'top-right': 'Top right', right: 'Right', 'bottom-right': 'Bottom right',
  'bottom-left': 'Bottom left', left: 'Left', top: 'Top (middle)', bottom: 'Bottom (middle)',
};

interface Props {
  edgeStyle?: EdgeStyle;
  onEdgeStyle: (update: Partial<EdgeStyle>) => void;
  /** Shape drawn when the line has none of its own (cables: straight; connections: the canvas default). */
  defaultShape?: LineShape;
  /** Tooltip of the "automatic" color swatch. */
  autoColorTitle?: string;
}

/** Color, shape and the two attachment points of one line on this canvas (connection lines and cables). */
export function LineStyleControls({ edgeStyle, onEdgeStyle, defaultShape, autoColorTitle }: Props) {
  const { edgesEditable, defaultLine } = useEditor();
  const fallback = defaultShape ?? defaultLine;
  return (
    <>
      <div className="nsc-color-row mb-1" role="group" aria-label={t('Line color')}>
        <button
          type="button"
          className={`nsc-color-swatch nsc-color-auto${edgeStyle?.color ? '' : ' active'}`}
          title={autoColorTitle ?? t('Color of the status')}
          disabled={!edgesEditable}
          onClick={() => onEdgeStyle({ color: undefined })}
        />
        {LINE_COLORS.map(([value, label]) => (
          <button
            key={value}
            type="button"
            className={`nsc-color-swatch${edgeStyle?.color === value ? ' active' : ''}`}
            style={{ background: `#${value}` }}
            title={t(label)}
            disabled={!edgesEditable}
            onClick={() => onEdgeStyle({ color: value })}
          />
        ))}
      </div>
      <div className="btn-group btn-group-sm mb-2 nsc-line-shapes" role="group" aria-label={t('Line shape')}>
        <button
          type="button"
          className={`btn btn-outline-secondary${edgeStyle?.line ? '' : ' active'}`}
          title={t('Default of the canvas: {shape}', { shape: t(LINE_SHAPES.find(([v]) => v === fallback)?.[1] ?? 'Curved') })}
          disabled={!edgesEditable}
          onClick={() => onEdgeStyle({ line: undefined })}
        >
          {t('Default')}
        </button>
        {LINE_SHAPES.map(([shape, label, icon]) => (
          <button
            key={shape}
            type="button"
            className={`btn btn-outline-secondary${edgeStyle?.line === shape ? ' active' : ''}`}
            title={t(label)}
            aria-label={t(label)}
            disabled={!edgesEditable}
            onClick={() => onEdgeStyle({ line: shape })}
          >
            <i className={`mdi ${icon}`} />
          </button>
        ))}
      </div>
      <div className="d-flex gap-2 mb-2">
        {([['from', t('Starts at')], ['to', t('Ends at')]] as const).map(([end, label]) => (
          <label key={end} className="small flex-fill">
            <span className="text-muted">{label}</span>
            <select
              className="form-select form-select-sm"
              value={edgeStyle?.[end] ?? ''}
              disabled={!edgesEditable}
              onChange={(e) => onEdgeStyle({ [end]: (e.target.value || undefined) as Side | undefined })}
            >
              <option value="">{t('Nearest point')}</option>
              {SIDES.map((side) => <option key={side} value={side}>{t(SIDE_LABELS[side])}</option>)}
              {edgeStyle?.[end] && !SIDES.includes(edgeStyle[end]!) && (
                <option value={edgeStyle[end]}>{t(SIDE_LABELS[edgeStyle[end]!])}</option>
              )}
            </select>
          </label>
        ))}
      </div>
    </>
  );
}
