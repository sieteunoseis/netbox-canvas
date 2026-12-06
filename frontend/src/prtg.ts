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

/**
 * One overlay refresh cycle: fetch, then show the entries (none on failure) and report each new error once. After
 * cancel() (overlay switched off, editor closed) a late answer is ignored, so no dots come back.
 */
export function prtgPoller(
  fetchStatus: () => Promise<Record<string, unknown>>,
  apply: (entries: Record<string, PrtgEntry>) => void,
  report: (error: string) => void,
): { load: () => Promise<void>; cancel: () => void } {
  let cancelled = false;
  let lastError = '';
  const fail = (error: string) => {
    if (error && error !== lastError) report(error);
    lastError = error;
  };
  return {
    async load() {
      try {
        const answer = await fetchStatus();
        if (cancelled) return;
        const { entries, error } = splitStatus(answer);
        apply(entries);
        fail(error);
      } catch (e) {
        if (cancelled) return;
        apply({});
        fail((e as Error).message);
      }
    },
    cancel() {
      cancelled = true;
    },
  };
}
