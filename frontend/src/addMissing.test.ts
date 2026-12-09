/** "Add missing" dialog: hosts are ticked by default, everything else is opt-in. */
import { renderToString } from 'react-dom/server';
import { createElement } from 'react';
import { it, expect } from 'vitest';
import { AddMissingModal } from './components/AddMissingModal';
import type { ObjectDescriptor } from './types';
const d = (key: string, type: string, name: string) => ({ key, type, name, id: 1, url: '', status: null, primary_ip: null, subtitle: '' }) as ObjectDescriptor;
it('opens with virtual machines and devices ticked', () => {
  const objects: Record<string, ObjectDescriptor> = { 'a:1': d('a:1', 'virtualmachine', 'vm1'), 'b:1': d('b:1', 'device', 'dev1'), 'c:1': d('c:1', 'service', 's1') };
  const html = renderToString(createElement(AddMissingModal, { objects, keys: Object.keys(objects), onClose: () => {}, onAdd: () => {} }));
  expect(html).toContain('Add 2 object');
});
