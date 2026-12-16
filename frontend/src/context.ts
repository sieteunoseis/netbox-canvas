import { createContext, useContext } from 'react';
import type { Api } from './api';
import type { PrtgEntry } from './prtg';
import type { EdgeStyle, Integrations, LineShape, NodeColors, Perms } from './types';

export interface GroupUpdate {
  name?: string;
  color?: string;
  width?: number;
  height?: number;
  collapsed?: boolean;
}

export interface NoteUpdate {
  text?: string;
  color?: string;
  width?: number;
  height?: number;
}

export interface EditorContextValue {
  api: Api;
  perms: Perms;
  readOnly: boolean;
  grid: number;
  /** NetBox UI base path, e.g. "/" or "/netbox/" (derived from the API root). */
  netboxBase: string;
  updateGroup: (nodeId: string, update: GroupUpdate) => void;
  deleteGroup: (nodeId: string) => void;
  updateNote: (nodeId: string, update: NoteUpdate) => void;
  deleteNote: (nodeId: string) => void;
  /** Bend points and color of connection lines may be edited. */
  edgesEditable: boolean;
  /** Shape of connection lines that do not set their own (plugin setting `edge_line_style`). */
  defaultLine: LineShape;
  /** Color per node type (plugin setting `node_colors`). */
  nodeColors: NodeColors;
  /** Connection protocols offered in the editor ([value, label]). */
  protocols: Array<[string, string]>;
  /** Optional integrations with other installed plugins (Graylog tab link, PRTG overlay). */
  integrations: Integrations;
  /** PRTG status per box key while the overlay is on (empty otherwise). */
  prtgStatus: Record<string, PrtgEntry>;
  /** Change the look of a connection line on this canvas (saved with the layout). */
  /** Update the look of a line: key = connection id, or the cable edge id ("cable:…"). */
  setEdgeStyle: (key: number | string, update: Partial<EdgeStyle>) => void;
  /** Remove an object node from the canvas (the NetBox object stays). */
  removeNode: (key: string) => void;
  /** Give a resized object node its default size again. */
  resetNodeSize: (key: string) => void;
  notify: (message: string, kind?: 'success' | 'danger' | 'info') => void;
  /** Highest step of the message path on this canvas (0 = none). */
  stepCount: number;
  /** The message path is playing (a dot travels the lines in step order). */
  playing: boolean;
  /** Give a step badge another number; the other badges shift around it. */
  renumberMarker: (nodeId: string, to: number) => void;
  /** Delete a step badge; the ones after it move up by one. */
  deleteMarker: (nodeId: string) => void;
}

export const EditorContext = createContext<EditorContextValue | null>(null);

export function useEditor(): EditorContextValue {
  const ctx = useContext(EditorContext);
  if (!ctx) throw new Error('EditorContext missing');
  return ctx;
}
