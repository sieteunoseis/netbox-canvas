import { describe, expect, it } from 'vitest';
import { hasLogs, logsUrl } from './integrations';

describe('integrations', () => {
  it('builds Graylog tab links for a node or a connection', () => {
    expect(logsUrl('/plugins/service-canvas/canvases/3/logs/', { node: 'dcim.device:12' }))
      .toBe('/plugins/service-canvas/canvases/3/logs/?node=dcim.device%3A12');
    expect(logsUrl('/x/logs/', { connection: 7 })).toBe('/x/logs/?connection=7');
  });

  it('offers logs only for objects that run on a host', () => {
    expect(hasLogs('device')).toBe(true);
    expect(hasLogs('service')).toBe(true);
    expect(hasLogs('prefix')).toBe(false);
  });
});
