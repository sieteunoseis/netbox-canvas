import { Handle, NodeResizer, NodeToolbar, Position, useStore, type NodeProps } from '@xyflow/react';
import { memo } from 'react';
import type { ObjectNode as ObjectNodeType } from '../graph';
import { useEditor } from '../context';
import { NO_CONNECTION_TYPES, type ObjectDescriptor } from '../types';
import { t } from '../i18n';
import { prtgLabel } from '../prtg';
import { Icon } from './Icon';

export const NODE_ICONS: Record<string, string> = {
  device: 'mdi-server',
  virtualmachine: 'mdi-monitor',
  service: 'mdi-cog-outline',
  application: 'mdi-apps',
  prefix: 'mdi-ip-network-outline',
  vlan: 'mdi-lan',
  ipaddress: 'mdi-ip-outline',
  circuit: 'mdi-transit-connection-variant',
  cluster: 'mdi-server-network',
  canvas: 'mdi-open-in-app',
  dnsrecord: 'mdi-dns',
  endpoint: 'mdi-cellphone-link',
  shape: 'mdi-shape-outline',
};

/** Icon of a node: the application's own icon, a load balancer for VIPs, otherwise the icon of its type. */
export function nodeIcon(desc: ObjectDescriptor): string {
  if (desc.application?.icon) return desc.application.icon;
  if (desc.canvas_link?.icon) return desc.canvas_link.icon;
  if (desc.icon) return desc.icon;
  if (desc.ip?.role === 'vip') return 'mdi-scale-balance';
  return NODE_ICONS[desc.type] || 'mdi-shape-outline';
}

/** Short type label of a node ("VIP" for IP addresses with the VIP role). */
export function nodeTypeLabel(desc: ObjectDescriptor): string {
  if (desc.ip?.role === 'vip') return 'VIP';
  if (desc.docker && desc.type === 'shape') return 'Docker';
  return NODE_TYPE_LABELS[desc.type] ?? desc.type;
}

export const NODE_TYPE_LABELS: Record<string, string> = {
  device: 'Device',
  virtualmachine: 'VM',
  service: 'Service',
  application: 'App',
  prefix: 'Prefix',
  vlan: 'VLAN',
  ipaddress: 'IP',
  circuit: 'Circuit',
  cluster: 'Cluster',
  canvas: 'Canvas',
  dnsrecord: 'DNS',
  endpoint: 'Endpoint',
  shape: 'Shape',
};

/** NetBox color names (ColorChoices) used by status choices, mapped to Tabler CSS variables. */
export function statusColorVar(color: string | null | undefined): string {
  if (!color) return 'var(--tblr-secondary, #9aa0ac)';
  if (/^[0-9a-f]{6}$/i.test(color)) return `#${color}`;
  return `var(--tblr-${color}, ${color})`;
}

/**
 * The four attachment points on the top and bottom edge (left/right are the two main handles). A line drawn from or to
 * one of them is attached there; the ids are the side names stored in a line's "from"/"to" (ends.ts).
 */
const CORNERS = [
  ['top-left', Position.Top, '25%'], ['top-right', Position.Top, '75%'],
  ['bottom-left', Position.Bottom, '25%'], ['bottom-right', Position.Bottom, '75%'],
] as const;

function CornerDots({ connectable }: { connectable: boolean }) {
  if (!connectable) return null;
  return (
    <>
      {CORNERS.map(([id, position, left]) => (
        <Handle key={id} type="source" id={id} position={position} style={{ left }} isConnectable />
      ))}
    </>
  );
}

function ObjectNodeComponent({ id, data, selected }: NodeProps<ObjectNodeType>) {
  const { readOnly, perms, removeNode, resetNodeSize, prtgStatus, nodeColors } = useEditor();
  const prtg = prtgStatus[data.key];
  const desc = data.desc;
  const removable = !readOnly && perms.edit_layout;
  // Only a size set by resizing counts (the node's own width/height); NodeProps also carries the measured size,
  // which every node has, and treating that as "resized" let cards grow with their text.
  const sized = useStore((s) => {
    const node = s.nodeLookup.get(id);
    return !!(node?.width && node?.height);
  });
  const resizer = (
    <NodeResizer
      isVisible={removable && selected}
      minWidth={160}
      minHeight={56}
      shouldResize={() => removable}
    />
  );
  const toolbar = removable && (
    <NodeToolbar isVisible={selected} position={Position.Top} align="end" className="nsc-group-toolbar nsc-node-toolbar">
      {sized && (
        <button type="button" className="btn btn-sm btn-ghost-secondary" title={t('Back to the default size')} onClick={() => resetNodeSize(data.key)}>
          <i className="mdi mdi-arrow-collapse" /> {t('Reset size')}
        </button>
      )}
      <button type="button" className="btn btn-sm btn-ghost-danger" title={t('Remove from this canvas (Del). The object stays in NetBox.')} onClick={() => removeNode(data.key)}>
        <i className="mdi mdi-close-circle-outline" /> {t('Remove')}
      </button>
    </NodeToolbar>
  );
  // Networks only get derived "member of" edges, no connections
  const connectable = !readOnly && (perms.add_connection || perms.change_service)
    && !(desc && NO_CONNECTION_TYPES.has(desc.type));
  const impactClass = data.impact ? ` nsc-impact-${data.impact}` : '';

  if (!desc) {
    return (
      <div className={`nsc-node nsc-node-missing${selected ? ' selected' : ''}${impactClass}`} title={data.key}>
        {toolbar}
        <Handle type="target" id="left" position={Position.Left} isConnectable={false} />
        <div className="nsc-node-head">
          <i className="mdi mdi-help-circle-outline" />
          <span className="nsc-node-name">{t('Not available')}</span>
        </div>
        <div className="nsc-node-sub">{data.key}: {t('deleted or no permission')}</div>
        <Handle type="source" id="right" position={Position.Right} isConnectable={false} />
      </div>
    );
  }

  // Plugin setting node_colors: border, icon and background of the type (the object's own icon color comes first)
  const typeColor = nodeColors[desc.type];
  const typeHex = typeColor?.color ? `#${typeColor.color}` : undefined;
  const ownColor = desc.shape?.color || desc.application?.color || desc.canvas_link?.color;
  // Brand logos keep their brand color unless the object sets its own
  const iconColor = ownColor || (nodeIcon(desc).startsWith('si-') ? undefined : typeColor?.color) || undefined;

  // Shapes, applications and links to other canvases can be drawn as a large icon with the name under it
  const iconOnly = desc.shape?.style === 'icon' || (desc.type === 'application' && desc.application?.style === 'icon')
    || (desc.type === 'canvas' && desc.canvas_link?.style === 'icon');
  if (iconOnly) {
    return (
      <div
        className={`nsc-node nsc-node-${desc.type} nsc-node-icononly${selected ? ' selected' : ''}${data.focused ? ' focused' : ''}${impactClass}${sized ? ' nsc-node-sized' : ''}`}
        title={desc.status ? `${desc.name} · ${desc.status.label}` : (desc.subtitle || desc.name)}
      >
        {toolbar}
        {resizer}
        <Handle type="target" id="left" position={Position.Left} isConnectable={connectable} />
        <div className="nsc-node-bigicon"><Icon name={nodeIcon(desc)} color={iconColor} /></div>
        <div className="nsc-node-caption" title={desc.name}>{desc.name}</div>
        {desc.docker && (
          <div className="nsc-node-docker" style={{ ['--nsc-status' as string]: statusColorVar(desc.status?.color) }}>
            <span className="nsc-status-dot" /> {desc.docker.running}/{desc.docker.total}
          </div>
        )}
        {data.impact === 'root' && <span className="nsc-impact-badge"><i className="mdi mdi-lightning-bolt" /> {t('Failure')}</span>}
        <Handle type="source" id="right" position={Position.Right} isConnectable={connectable} />
        <CornerDots connectable={connectable} />
      </div>
    );
  }

  const ports = desc.service?.ports?.length
    ? desc.service.ports_label || `${desc.service.protocol_label} ${desc.service.ports.join(', ')}`
    : null;
  const app = desc.application;
  const webUrl = app?.web_url || desc.shape?.web_url;

  const typeStyle = typeColor ? {
    ...(typeHex ? { ['--nsc-type-color' as string]: typeHex } : {}),
    ['--nsc-type-bg' as string]: typeColor.background
      ? `#${typeColor.background}`
      : `color-mix(in srgb, ${typeHex} 15%, var(--nsc-card))`,
  } : {};

  return (
    <div
      className={`nsc-node nsc-node-${desc.type}${typeColor ? ' nsc-node-typed' : ''}${selected ? ' selected' : ''}${data.focused ? ' focused' : ''}${impactClass}${sized ? ' nsc-node-sized' : ''}`}
      style={{ ['--nsc-status' as string]: statusColorVar(desc.status?.color), ...typeStyle }}
      title={desc.status ? t('Status: {status}. Click for details', { status: desc.status.label }) : t('Click for details')}
    >
      {toolbar}
      {resizer}
      {prtg && (
        <a
          className={`nsc-prtg-dot nsc-prtg-${prtg.status} nsc-no-export nodrag`}
          href={prtg.url}
          target="_blank"
          rel="noreferrer"
          title={t('PRTG: {status}', { status: t(prtgLabel(prtg.status)) })}
          onClick={(e) => e.stopPropagation()}
        />
      )}
      <Handle type="target" id="left" position={Position.Left} isConnectable={connectable} />
      <div className="nsc-node-head">
        <Icon name={nodeIcon(desc)} color={iconColor} />
        <span className="nsc-node-name" title={desc.name}>{desc.name}</span>
        <span className="nsc-node-type">{nodeTypeLabel(desc)}</span>
      </div>
      <div className="nsc-node-sub">
        {ports && <span className="nsc-node-ports">{ports}</span>}
        {desc.docker && desc.type !== 'shape' && (
          <span title={desc.docker.containers.map((c) => c.name).join(', ')}>
            <i className="mdi mdi-docker" /> {desc.docker.running}/{desc.docker.total}
          </span>
        )}
        {app?.version && <span>v{app.version}</span>}
        {webUrl && (
          <a className="nodrag text-truncate" href={webUrl} target="_blank" rel="noreferrer" onClick={(e) => e.stopPropagation()}>
            <i className="mdi mdi-open-in-new" /> {webUrl.replace(/^https?:\/\//i, '')}
          </a>
        )}
        {desc.primary_ip && <span className="font-monospace">{desc.primary_ip}</span>}
        {desc.subtitle && !app && <span className="text-truncate">{desc.subtitle}</span>}
      </div>
      {data.impact === 'root' && <span className="nsc-impact-badge"><i className="mdi mdi-lightning-bolt" /> {t('Failure')}</span>}
      <Handle type="source" id="right" position={Position.Right} isConnectable={connectable} />
      <CornerDots connectable={connectable} />
    </div>
  );
}

export const ObjectNode = memo(ObjectNodeComponent);
