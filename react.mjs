'use client';

import { createElement as h, useMemo, useState } from 'react';
import { openPrintworks, printworksUrl } from './index.mjs';

/** Keep the original in the app until the customer explicitly opens a preview. */
export function PrintFrameButton({ image, test = false, className }) {
  const [pending, setPending] = useState(false);
  const [result, setResult] = useState(null);
  // Keep only an identity marker in status state, never the previous file.
  const selection = useMemo(() => ({}), [image]);
  const current = result?.selection === selection ? result : null;
  const valid = typeof Blob !== 'undefined' && image instanceof Blob && ['image/png', 'image/jpeg'].includes(image.type)
    && image.size > 0 && image.size <= 24 * 1024 * 1024;

  async function preview() {
    if (!valid || pending) return;
    setPending(true);
    setResult(null);
    try {
      await openPrintworks({ product: 'frame', files: image, test });
      setResult({ selection, imported: true });
    } catch {
      setResult({ selection, imported: false });
    } finally {
      setPending(false);
    }
  }

  let status = '';
  if (pending) status = 'Opening preview…';
  else if (image && !valid) status = 'Choose a PNG or JPEG up to 24 MB.';
  else if (current?.imported) status = 'Image imported. Review your preview in Āyla Printworks.';
  else if (current) status = h('span', null,
    'Import unconfirmed. Check the preview or ',
    h('a', { href: printworksUrl('frame'), target: '_blank', rel: 'noopener noreferrer' },
      'open the editor and choose your saved image'), '.');

  return h('div', null,
    h('button', { type: 'button', className, disabled: !valid || pending, onClick: preview },
      'Print & frame with Āyla Printworks'),
    h('p', null, 'Opens your selected image in a free preview in a new tab. Only use images you have permission to print. Physical orders cost money.'),
    h('div', { role: 'status' }, status));
}
