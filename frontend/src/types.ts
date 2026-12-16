import type { Side } from './ends';

export type ObjType =
  | 'device' | 'virtualmachine' | 'service' | 'application' | 'prefix' | 'vlan' | 'ipaddress' | 'circuit' | 'canvas'
  | 'dnsrecord' | 'endpoint' | 'shape' | 'cluster';

/** Object types that are networks: placed like other objects, linked by derived "member of" edges only. */
export const NETWORK_TYPES: ReadonlySet<ObjType> = new Set<ObjType>(['prefix', 'vlan']);

/** Node types that cannot be connection endpoints: networks, links to other canvases, DNS records and clusters. */
export const NO_CONNECTION_TYPES: ReadonlySet<ObjType> = new Set<ObjType>(['prefix', 'vlan', 'canvas', 'dnsrecord', 'cluster']);

export interface Status {
  value: string;
  label: string;
  color: string | null;
}

export interface ServiceInfo {
  protocol: string;
  protocol_label: string;
  ports: number[];
  /** Ready-to-display ports, e.g. "TCP 80, 443" or "TCP 53 · UDP 53" (NetBox 4.7 allows several protocols) */
  ports_label?: string;
  /** More than one protocol (NetBox 4.7+): protocol is empty and quick edit leaves the ports alone */
  multi_protocol?: boolean;
  parent_key: string;
  parent_type: string;
  parent_name: string;
}

export interface ApplicationInfo {
  version: string;
  /** Material Design icon class, e.g. "mdi-database"; empty = default icon. */
  icon?: string;
  /** Icon color (hex without "#"); empty = brand or theme color. */
  color?: string;
  /** "card" (default) or "icon": drawn as a large icon with the name under it, like a shape. */
  style?: string;
  web_url: string;
  description: string;
  service_keys: string[];
}

/** IP addresses, e.g. a load balancer VIP. */
export interface IpInfo {
  role: string;
  role_label: string;
  dns_name: string;
  vrf: string | null;
  vrf_id: number | null;
  /** Interface the address is configured on ("" if unassigned). */
  interface: string;
}

/** Prefixes and VLANs. */
export interface NetworkInfo {
  vrf: string | null;
  /** Prefixes only: key of the VLAN the prefix is assigned to, if any. */
  vlan_key: string | null;
  /** VLANs only: the VLAN ID. */
  vid: number | null;
}

/** A container of a Docker-bound shape, as synced by netbox-docker-agent. */
export interface DockerContainer {
  id: number;
  name: string;
  state: string;
  status: string;
  host: string;
}

/** Binding of a shape to a Docker Compose service and the containers matching it right now. */
export interface DockerInfo {
  host: string;
  project: string;
  service: string;
  hosts: string[];
  total: number;
  running: number;
  containers: DockerContainer[];
  /** false when netbox-docker-plugin is not installed: the binding is kept but nothing matches */
  available: boolean;
}

/** Compact description of a NetBox object, as returned by the plugin's graph endpoint. */
export interface ObjectDescriptor {
  key: string; // "<app_label>.<model>:<pk>"
  type: ObjType;
  id: number;
  name: string;
  url: string;
  status: Status | null;
  primary_ip: string | null;
  subtitle: string;
  service?: ServiceInfo;
  application?: ApplicationInfo;
  network?: NetworkInfo;
  ip?: IpInfo;
  /** Devices and VMs: icon from the device role / VM platform (plugin setting `role_icons` overrides). */
  icon?: string;
  /** Devices: manufacturer of the device type. */
  manufacturer?: string;
  /** Links to other canvases: their detail page and how many nodes they hold. */
  /** Links to other canvases; icon/color/style (how the linked canvas is drawn here) come from backends ≥ 0.23. */
  canvas_link?: { detail_url: string; node_count: number | null; icon?: string; color?: string; style?: string };
  /** DNS records (netbox-vitalqip): record type, target host/address and the IP addresses the name resolves to. */
  dns_record?: { rr_type: string; target: string; ip_keys: string[] };
  /** Endpoints (netbox-endpoints): MAC address, wired/wireless and the switch port of a wired one. */
  endpoint?: { mac_address: string; connection_type: string; interface: string };
  /** Shapes: generic boxes with a generic or brand icon ("si-<slug>"), optional color (hex) and URL. */
  shape?: { icon: string; color: string; style?: string; web_url: string; description: string };
  /** Shapes bound to a Docker Compose service (netbox-docker-plugin): the binding and its live containers. */
  docker?: DockerInfo;
  /** VMs and IP addresses: key of the device/VM they run on (VM pinned to a device, IP on an interface), if any. */
  host_key?: string | null;
  /** Device or VM: the virtualization cluster it belongs to (older backends do not send it). */
  cluster_key?: string | null;
  /** Cluster: its type and how many hosts and VMs it has in NetBox. */
  cluster?: { type: string; host_count: number | null; vm_count: number | null };
}

export interface LayoutNode {
  id: number;
  object_type: string;
  object_id: number;
  x: number;
  y: number;
  width: number | null;
  height: number | null;
  group: number | null;
}

export interface LayoutGroup {
  id: number;
  name: string;
  color: string;
  x: number;
  y: number;
  width: number;
  height: number;
  /** Drawn as a compact box with its objects hidden (older backends do not send it). */
  collapsed?: boolean;
}

export interface LayoutNote {
  id: number;
  text: string;
  color: string;
  x: number;
  y: number;
  width: number;
  height: number;
}

export type ConnectionStatus = 'active' | 'planned' | 'disabled';
/** uses: the source needs the target. proxy: the target is reached through the source (reverse proxy, gateway). */
export type ConnectionKind = 'uses' | 'proxy';
export type Direction = 'uni' | 'bi';

export interface Flow {
  id: number;
  source: string;
  target: string;
  direction: Direction;
  protocol: string;
  protocol_label: string;
  port: number | null;
  status: ConnectionStatus;
  status_label: string;
  data_description: string;
  description: string;
  hop_count: number | null;
  /** Kind for the impact analysis; older backends do not send it ("uses"). */
  kind?: ConnectionKind;
  /**
   * Connections from the same source with the same group are alternatives: the source only depends on all of them
   * failing (for proxies: a target behind several proxies of one group stays reachable while one works).
   */
  redundancy_group?: string;
  /** Keys of the objects the connection passes through (hops). */
  hop_keys?: string[];
  url: string;
}

export interface Point {
  x: number;
  y: number;
}

/** Per-canvas look of a connection line: bend points (canvas coordinates) and an optional color (rrggbb). */
/** How a connection line is drawn. */
export type LineShape = 'curved' | 'straight' | 'step';

export interface EdgeStyle {
  points: Point[];
  color?: string;
  /** Line shape of this connection; unset = the canvas default (plugin setting `edge_line_style`). */
  line?: LineShape;
  /** Moving dashes along the line (direction of the traffic); disabled connections never move. */
  animate?: boolean;
  /** Side of the source box the line starts at; unset = the side facing the target. */
  from?: Side;
  /** Side of the target box the line ends at; unset = the side facing the source. */
  to?: Side;
  /** Order in the message path played on the canvas (1, 2, …; lines with the same number run together). */
  step?: number;
}

export type EdgeStyles = Record<string, EdgeStyle>;

/** Plugin setting `node_colors`: border/icon color and background per node type ("application", "service", …). */
export type NodeColors = Record<string, { color: string | null; background: string | null }>;

export interface RunsOn {
  id: string;
  source: string; // service key, or VM key for a VM pinned to a device
  target: string; // host key (device or VM)
}

export interface PartOf {
  id: string;
  source: string; // service key
  target: string; // application key
}

/**
 * A device/VM in a prefix or VLAN (from its IP addresses or interface VLANs), a prefix assigned to a VLAN, or a DNS
 * alias and an IP address it resolves to (id "resolves_to:…").
 */
export interface MemberOf {
  id: string;
  source: string; // device, VM or prefix key
  target: string; // prefix or VLAN key
}

/** A host device or VM and its virtualization cluster (VMs pinned to a host on the canvas are linked to the host). */
export interface InCluster {
  id: string;
  source: string; // device or VM key
  target: string; // cluster key
}

/**
 * A cluster of a VM on the canvas, for the impact analysis: its hosts and VMs on the canvas. The cluster itself need not
 * be on the canvas (`present`). `floating` VMs are not pinned to a host: the cluster's hosts are their redundancy group.
 */
export interface ClusterMembers {
  key: string;
  present: boolean;
  hosts: string[];
  vms: string[];
  floating: string[];
}

/**
 * A connection whose far end is only on a linked canvas: drawn between the near object and the canvas node ("portal").
 */
export interface Portal {
  id: string;
  source: string;
  target: string;
  far_key: string;
  far_name: string;
  flow: Flow;
}

/** Physical link between two devices, from the cables documented in NetBox (merged per device pair). */
export interface Cable {
  id: string;
  source: string; // device key
  target: string; // device key
  /** Interface names at both ends, one pair per link: [source side, target side]. */
  interfaces: [string, string][];
  cable_ids: number[];
  /** All cables of the link are "connected" (not planned or decommissioning). */
  active: boolean;
  /** The link runs through patch panels or other pass-through ports. */
  patched: boolean;
}

export interface GraphEdges {
  runs_on: RunsOn[];
  part_of: PartOf[];
  flows: Flow[];
  cables?: Cable[];
  /** Older backends do not send it. */
  member_of?: MemberOf[];
  /** Older backends do not send it. */
  portals?: Portal[];
  /** Older backends do not send them. */
  in_cluster?: InCluster[];
  clusters?: ClusterMembers[];
}

export interface GraphResponse {
  canvas: number;
  grid_size: number;
  groups: LayoutGroup[];
  nodes: LayoutNode[];
  notes: LayoutNote[];
  objects: Record<string, ObjectDescriptor>;
  edges: GraphEdges;
  edge_styles?: EdgeStyles;
  step_markers?: StepMarker[];
}

/** A numbered step badge on the canvas; with `on` it is attached to that box (x/y relative to it). */
export interface StepMarker {
  n: number;
  x: number;
  y: number;
  on: string;
}

export interface Perms {
  change_canvas: boolean;
  edit_layout: boolean;
  edit_groups: boolean;
  add_connection: boolean;
  change_connection: boolean;
  delete_connection: boolean;
  add_hop: boolean;
  change_hop: boolean;
  delete_hop: boolean;
  add_service: boolean;
  change_service: boolean;
  add_device: boolean;
  add_virtualmachine: boolean;
  add_application: boolean;
  change_application: boolean;
  /** Older configs lack them */
  add_shape?: boolean;
  change_shape?: boolean;
  edit_notes: boolean;
  /** Save the canvas as a revision (change on the canvas + add on revisions); older configs lack it */
  add_revision?: boolean;
  /** Change icon, color and style of linked canvases (backends ≥ 0.23). */
  change_linked_canvas?: boolean;
  add_customicon?: boolean;
}

/** Title block below the drawing (Canvas.footer()); empty strings = not set. */
export interface CanvasFooter {
  title: string;
  /** Number of the latest revision ('' = none yet) */
  revision: string;
  /** Date of the latest revision, else of the last change */
  date: string;
  site: string;
  address: string;
  author: string;
}

export interface EditorConfig {
  canvas: {
    id: number; name: string; site_id: number | null; cluster_id: number | null;
    /** null/absent = the canvas shows no footer */
    footer?: CanvasFooter | null;
    /** Text repeated diagonally over the drawing; empty/absent = none. Older backends do not send it. */
    watermark?: string;
  };
  urls: {
    api: string; plugin_api: string; canvas: string; editor?: string; custom_icon_add?: string; custom_icon_list?: string;
  };
  grid_size: number;
  /** Uploaded icons ("custom-<slug>"). Older backends do not send it. */
  custom_icons?: Array<{ slug: string; name: string; url: string }>;
  /** Default shape of connection lines (plugin setting). Older configs may not have it. */
  edge_line_style?: LineShape;
  /** Color per node type (plugin setting `node_colors`); hex without "#", background null = a tint of the color. */
  node_colors?: NodeColors;
  /** Connection protocols [value, label], including FIELD_CHOICES extensions. Older backends do not send it. */
  protocols?: Array<[string, string]>;
  /** Read-only preview on the canvas detail page: no toolbar, sidebar or panels. */
  preview?: boolean;
  perms: Perms;
  focus: string;
  /** NetBox UI language of the user, e.g. "en" or "de". Older configs may not have it. */
  language?: string;
  /** Node types of other installed plugins (sidebar tabs). Older backends do not send it. */
  extra_types?: ExtraType[];
  /** Optional integrations with other installed plugins; a key is only present when available. */
  integrations?: Integrations;
}

export interface Integrations {
  /** URL of the canvas's Graylog tab (netbox-graylog installed) */
  graylog_url?: string;
  /** netbox-prtg is installed: the PRTG status overlay can be switched on */
  prtg?: boolean;
}

export interface ExtraType {
  label: string;
  title: string;
  icon: string;
  /** Absolute REST list URL */
  list_url: string;
}

/** Layout state as stored by the backend (x/y relative to the group if a node belongs to one). */
export interface SnapNode {
  key: string;
  dbId: number | null;
  x: number;
  y: number;
  width: number | null;
  height: number | null;
  groupKey: string | null;
}

export interface SnapGroup {
  clientKey: string;
  dbId: number | null;
  name: string;
  color: string;
  x: number;
  y: number;
  width: number;
  height: number;
  collapsed?: boolean;
}

export interface SnapNote {
  clientKey: string;
  dbId: number | null;
  text: string;
  color: string;
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface Snapshot {
  nodes: Record<string, SnapNode>;
  groups: Record<string, SnapGroup>;
  notes: Record<string, SnapNote>;
}

export interface LayoutPayload {
  groups: Array<Record<string, unknown>>;
  nodes: Array<Record<string, unknown>>;
  notes: Array<Record<string, unknown>>;
  deleted_nodes: number[];
  deleted_groups: number[];
  deleted_notes: number[];
  /** Complete style map; only sent when it changed. */
  edge_styles?: EdgeStyles;
  /** Complete list of step badges; only sent when it changed. */
  step_markers?: StepMarker[];
}

export interface Hop {
  id: number;
  order: number;
  object_type: string;
  object_id: number;
  object: { id: number; display: string; url?: string; display_url?: string } | null;
  note: string;
}
