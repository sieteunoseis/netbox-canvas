/** PRTG status overlay (netbox-prtg installed): an informational dot per box, not a monitoring tool. */

export type PrtgState = 'down' | 'warning' | 'up' | 'paused' | 'unknown';

export interface PrtgEntry {
  status: PrtgState;
  /** PRTG device page */
  url: string;
}

/** Refresh interval while the overlay is on; the server answers from netbox-prtg's 5-minute cache anyway. */
export const PRTG_POLL_MS = 5 * 60 * 1000;

const LABELS: Record<PrtgState, string> = {
  down: 'Down', warning: 'Warning', up: 'Up', paused: 'Paused', unknown: 'Unknown',
};

export function prtgLabel(state: string): string {
  return LABELS[state as PrtgState] ?? LABELS.unknown;
}

/** The overlay answer is a status map, or {error} when PRTG could not be read. */
export function splitStatus(answer: Record<string, unknown>): { entries: Record<string, PrtgEntry>; error: string } {
  if (typeof answer.error === 'string') return { entries: {}, error: answer.error };
  return { entries: answer as Record<string, PrtgEntry>, error: '' };
}

/** Elements left out of PNG/SVG/PDF exports: resize handles and anything marked nsc-no-export (PRTG dots). */
export function exportable(node: HTMLElement): boolean {
  const cls = node.classList;
  return !cls || (!cls.contains('react-flow__resize-control') && !cls.contains('nsc-no-export'));
}
