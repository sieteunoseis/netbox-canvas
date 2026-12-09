import { useMemo, useState } from 'react';
import { t } from '../i18n';
import type { ObjectDescriptor, ObjType } from '../types';
import { Modal } from './Modal';

/** Display order and titles of the object types offered by "Add missing". */
const TYPES: { type: ObjType; title: string; icon: string }[] = [
  { type: 'virtualmachine', title: 'Virtual machines', icon: 'mdi-monitor' },
  { type: 'device', title: 'Devices', icon: 'mdi-server' },
  { type: 'cluster', title: 'Clusters', icon: 'mdi-server-network' },
  { type: 'service', title: 'Services', icon: 'mdi-cog-outline' },
  { type: 'application', title: 'Applications', icon: 'mdi-apps' },
  { type: 'ipaddress', title: 'IP addresses', icon: 'mdi-ip-outline' },
  { type: 'prefix', title: 'Prefixes', icon: 'mdi-ip-network-outline' },
  { type: 'vlan', title: 'VLANs', icon: 'mdi-lan' },
  { type: 'circuit', title: 'Circuits', icon: 'mdi-transit-connection-variant' },
  { type: 'dnsrecord', title: 'DNS records', icon: 'mdi-dns-outline' },
  { type: 'endpoint', title: 'Endpoints', icon: 'mdi-cellphone-link' },
  { type: 'shape', title: 'Shapes', icon: 'mdi-shape-outline' },
  { type: 'canvas', title: 'Canvases', icon: 'mdi-open-in-app' },
];

/** Hosts are ticked by default; services, addresses and connection ends can be many and are opt-in. */
const DEFAULT_TYPES: ReadonlySet<ObjType> = new Set(['virtualmachine', 'device']);

const PREVIEW = 6;

interface Props {
  objects: Record<string, ObjectDescriptor>;
  /** Keys not yet on the canvas (subset of `objects`). */
  keys: string[];
  onClose: () => void;
  onAdd: (keys: string[]) => void;
}

/** "Add missing": choose by object type which related objects to place on the canvas. */
export function AddMissingModal({ objects, keys, onClose, onAdd }: Props) {
  const byType = useMemo(() => {
    const map = new Map<ObjType, string[]>();
    for (const key of keys) {
      const type = objects[key]?.type;
      if (!type) continue;
      if (!map.has(type)) map.set(type, []);
      map.get(type)!.push(key);
    }
    for (const list of map.values()) list.sort((a, b) => objects[a].name.localeCompare(objects[b].name));
    return map;
  }, [keys, objects]);
  const rows = TYPES.filter((row) => byType.has(row.type));
  const [checked, setChecked] = useState<Set<ObjType>>(
    () => new Set(rows.map((row) => row.type).filter((type) => DEFAULT_TYPES.has(type))),
  );
  const chosen = rows.filter((row) => checked.has(row.type)).flatMap((row) => byType.get(row.type)!);

  const toggle = (type: ObjType) =>
    setChecked((prev) => {
      const next = new Set(prev);
      if (next.has(type)) next.delete(type);
      else next.add(type);
      return next;
    });

  return (
    <Modal
      title={t('Add missing objects')}
      icon="mdi-plus-network-outline"
      subtitle={t('Objects related to what is on the canvas but not placed yet. Choose which kinds to add.')}
      onClose={onClose}
      footer={(
        <>
          <button type="button" className="btn btn-outline-secondary" onClick={onClose}>{t('Cancel')}</button>
          <button type="button" className="btn btn-primary" disabled={!chosen.length} onClick={() => onAdd(chosen)}>
            <i className="mdi mdi-plus" /> {t('Add {count} object(s)', { count: chosen.length })}
          </button>
        </>
      )}
    >
      <div className="d-flex gap-2 mb-2">
        <button type="button" className="btn btn-sm btn-outline-secondary" onClick={() => setChecked(new Set(rows.map((r) => r.type)))}>
          {t('Select all')}
        </button>
        <button type="button" className="btn btn-sm btn-outline-secondary" onClick={() => setChecked(new Set())}>
          {t('Select none')}
        </button>
      </div>
      <div className="list-group">
        {rows.map((row) => {
          const list = byType.get(row.type)!;
          const names = list.slice(0, PREVIEW).map((key) => objects[key].name).join(', ');
          const more = list.length - PREVIEW;
          const id = `nsc-missing-${row.type}`;
          return (
            <label key={row.type} htmlFor={id} className="list-group-item d-flex gap-2 align-items-start" style={{ cursor: 'pointer' }}>
              <input id={id} type="checkbox" className="form-check-input mt-1" checked={checked.has(row.type)} onChange={() => toggle(row.type)} />
              <div className="flex-grow-1" style={{ minWidth: 0 }}>
                <div>
                  <i className={`mdi ${row.icon}`} /> <strong>{t(row.title)}</strong>{' '}
                  <span className="badge text-bg-secondary">{list.length}</span>
                </div>
                <div className="small text-muted" style={{ overflowWrap: 'anywhere' }} title={list.map((key) => objects[key].name).join('\n')}>
                  {names}{more > 0 ? ` ${t('and {count} more', { count: more })}` : ''}
                </div>
              </div>
            </label>
          );
        })}
      </div>
    </Modal>
  );
}
