import { useEditor } from '../context';
import { t } from '../i18n';
import type { Cable, EdgeStyle, ObjectDescriptor } from '../types';
import { LineStyleControls } from './LineStyleControls';

interface Props {
  cable: Cable;
  edgeStyle?: EdgeStyle;
  onEdgeStyle: (update: Partial<EdgeStyle>) => void;
  source: ObjectDescriptor | null;
  target: ObjectDescriptor | null;
  onClose: () => void;
}

/**
 * Side panel of a selected cable line: the links it stands for (documented in NetBox, read-only here) and its look on
 * this canvas: attachment points, bend points and color, stored like a connection line's.
 */
export function CablePanel({ cable, edgeStyle, onEdgeStyle, source, target, onClose }: Props) {
  const { netboxBase, edgesEditable } = useEditor();
  return (
    <aside className="nsc-panel">
      <div className="nsc-panel-head">
        <h6 className="mb-0">
          <i className="mdi mdi-cable-data" />{' '}
          {cable.cable_ids.length > 1 ? t('{count} cables', { count: cable.cable_ids.length }) : t('Cable')}
        </h6>
        <button type="button" className="btn-close" aria-label={t('Close')} onClick={onClose} />
      </div>
      <div className="nsc-panel-body">
        <p className="small mb-2">
          <strong>{source?.name ?? cable.source}</strong> <i className="mdi mdi-swap-horizontal" />{' '}
          <strong>{target?.name ?? cable.target}</strong>
        </p>
        <ul className="list-unstyled small mb-2">
          {cable.interfaces.map(([a, b], i) => (
            <li key={`${a}-${b}-${i}`} className="font-monospace">
              {cable.cable_ids[i] ? (
                <a href={`${netboxBase}dcim/cables/${cable.cable_ids[i]}/`} target="_blank" rel="noreferrer">
                  {a} ↔ {b}
                </a>
              ) : (
                <span>{a} ↔ {b}</span>
              )}
            </li>
          ))}
        </ul>
        <p className="small text-muted mb-3">
          {!cable.active && <span className="badge text-bg-warning me-1">{t('Not connected')}</span>}
          {cable.patched && <span className="badge text-bg-secondary me-1">{t('Via patch panel')}</span>}
          {t('Cables come from NetBox; change them there.')}
        </p>

        <h6 className="small text-uppercase text-muted">{t('Line on this canvas')}</h6>
        <LineStyleControls
          edgeStyle={edgeStyle}
          onEdgeStyle={onEdgeStyle}
          defaultShape="straight"
          autoColorTitle={t('Color of cables')}
        />
        {edgesEditable && (
          <div className="d-flex align-items-center gap-2 mb-3">
            <span className="small text-muted flex-grow-1">{t('Drag the + dots on the selected line to bend it; click a dot on a box to attach that end there.')}</span>
            <button type="button" className="btn btn-sm btn-outline-secondary" disabled={!edgeStyle?.points.length} onClick={() => onEdgeStyle({ points: [] })}>
              <i className="mdi mdi-vector-line" /> {t('Reset shape')}
            </button>
          </div>
        )}
      </div>
    </aside>
  );
}
