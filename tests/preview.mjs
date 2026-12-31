import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { openPrintworks, PRINTWORKS_ORIGIN, version } from 'ayla-printworks';

const manifest = JSON.parse(await readFile(new URL('../package.json', import.meta.url)));
assert.equal(version, manifest.version);
assert.equal(manifest.peerDependenciesMeta.react.optional, true);
assert.match(await readFile(new URL('../react.mjs', import.meta.url), 'utf8'), /^['"]use client['"]/);
await assert.rejects(openPrintworks(), /secure browser/);

const bytes = Uint8Array.of(137, 80, 78, 71, 0, 255, 43);
const files = new Blob([bytes], { type: 'image/png' });
globalThis.location = { origin: 'https://example.test' };
Object.defineProperty(globalThis, 'navigator', { value: { userActivation: { isActive: true } } });
let listener, url, posts;
const child = {
  postMessage(message, origin, transfer) {
    posts.push({ message, origin, transfer });
  }
};
globalThis.window = {
  isSecureContext: true,
  addEventListener(_, fn) { listener = fn; },
  removeEventListener(_, fn) { assert.equal(listener, fn); listener = null; },
  open(href) { url = new URL(href); return child; }
};

for (const test of [undefined, true]) {
  posts = [];
  const pending = openPrintworks({ files, test });
  assert.equal(url.searchParams.get('cp_qa'), test ? '1' : null);
  assert.equal(url.pathname, '/frames');
  const token = new URLSearchParams(url.hash.slice(1)).get('ayla_app');
  const send = (type, nonce = token) => listener({
    origin: PRINTWORKS_ORIGIN, source: child, data: { type, token: nonce }
  });
  await new Promise(resolve => setImmediate(resolve));
  send('ayla-app-ready', 'wrong');
  assert.equal(posts.length, 0);
  send('ayla-app-ready');
  send('ayla-app-ready');
  assert.equal(posts.length, 1);
  const { message, origin, transfer } = posts[0];
  assert.equal(origin, PRINTWORKS_ORIGIN);
  assert.equal(message.files.length, 1);
  assert.equal(transfer[0], message.files[0]);
  assert.deepEqual(new Uint8Array(message.files[0]), bytes);
  send('ayla-app-ack', 'wrong');
  assert.ok(listener);
  send('ayla-app-ack');
  assert.deepEqual(await pending, { status: 'preview-imported', product: 'frame' });
  assert.equal(listener, null);
}
console.log('PASS: original bytes, single transfer, nonce, QA flag, SSR guard and preview-only acknowledgement.');
