import { NodeToolbar, Position, type NodeProps } from '@xyflow/react';
import { memo } from 'react';
import type { MarkerNode as MarkerNodeType } from '../graph';
import { useEditor } from '../context';
import { t } from '../i18n';

/**
 * Numbered step badge (like a screenshot counter): drag it anywhere, drop it on a box to make it follow the box.
 * Double-click to give it another number; the others shift around it.
 */
function MarkerNodeComponent({ id, data, selected }: NodeProps<MarkerNodeType>) {
  const { readOnly, perms, renumberMarker, deleteMarker } = useEditor();
  const editable = !readOnly && perms.edit_layout;

  const askNumber = () => {
    if (!editable) return;
    const answer = window.prompt(t('Step number'), String(data.n));
    if (answer === null) return;
    const to = Number.parseInt(answer, 10);
    if (Number.isInteger(to) && to > 0) renumberMarker(id, to);
  };

  return (
    <div
      className={`nsc-marker${selected ? ' selected' : ''}`}
      onDoubleClick={askNumber}
      title={editable ? t('Step {n}: drag it, drop it on a box to attach it, double-click to renumber', { n: data.n }) : t('Step {n}', { n: data.n })}
    >
      {editable && (
        <NodeToolbar isVisible={selected} position={Position.Top} align="center" className="nsc-group-toolbar">
          <button type="button" className="btn btn-sm btn-ghost-secondary" title={t('Renumber')} onClick={askNumber}>
            <i className="mdi mdi-numeric" />
          </button>
          <button type="button" className="btn btn-sm btn-ghost-danger" title={t('Delete step')} onClick={() => deleteMarker(id)}>
            <i className="mdi mdi-trash-can-outline" />
          </button>
        </NodeToolbar>
      )}
      {data.n}
    </div>
  );
}

export const MarkerNode = memo(MarkerNodeComponent);
