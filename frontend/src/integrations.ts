/** Links and helpers for optional integrations with other NetBox plugins (Graylog tab, PRTG status). */

/** Placed object types that run on a host, so the Graylog tab can show their logs. */
const LOG_TYPES = new Set(['device', 'virtualmachine', 'service', 'ipaddress']);

export function hasLogs(type: string): boolean {
  return LOG_TYPES.has(type);
}

/** The canvas's Graylog tab, narrowed to one placed object or one connection. */
export function logsUrl(base: string, filter: { node: string } | { connection: number }): string {
  const params = new URLSearchParams('node' in filter ? { node: filter.node } : { connection: String(filter.connection) });
  return `${base}?${params.toString()}`;
}
