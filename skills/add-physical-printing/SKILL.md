---
name: add-physical-printing
description: Add a print and frame button to an existing React, Next.js or JavaScript creative app with Āyla Printworks. Use for customer-requested physical photo printing, custom framing, wall art, art prints or printed magazines from a selected File, Blob or canvas export. Opens a free preview. Physical orders cost money.
---

# Add a print and frame button

Use this only when the app owner asks for physical printing. Keep the existing editor, download action and privacy controls. Show the independent service name, the free preview and the cost of physical orders. Never open a preview automatically or handle an order, payment or printer submission.

## Install in the existing app

1. Locate the app workspace, package manager, lockfile and original image export. Reuse an installed compatible SDK. The skill alone provides instructions, not the JavaScript package.
2. Review [the public SDK](https://github.com/dialecticofdistraction/ayla-printworks-sdk). For npm, run the following in the app workspace. For another package manager use its equivalent install command. Keep the resolved version in the lockfile. If registry access is unavailable, use the pinned GitHub source listed in the README. Never substitute a similarly named package.

```sh
npm install ayla-printworks@0.2.0
node --input-type=module -e "import {version} from 'ayla-printworks'; console.log(version)"
```

3. Use `ayla-printworks/react` for React 18+ with SDK 0.2.0 or later. The base import is `ayla-printworks`. Only use `./index.mjs` if you actually copied the reviewed module for a plain browser app. No API key or account is required. The [hosted demo](https://studio.aylaprintworks.com/developers) is a separate standalone example.

## Wire one visible action

Use the existing selected JPEG/PNG File or full-resolution Blob. Avoid a second picker, thumbnail, screenshot, public URL, API route, analytics payload or background upload. Never bypass access controls, scrape images, upscale to hide poor quality or change rights notices. Only send content the user chose and may print.

In Next.js put `'use client'` first in the component that owns the selection. Keep the Blob in client state. Add the import and render the button beside the existing export action.

```tsx
import { PrintFrameButton } from 'ayla-printworks/react';

// Inside the existing client component's JSX
<PrintFrameButton image={originalImage} />
```

For plain JavaScript, other products or asynchronous export, call the SDK directly from a user click. For a canvas, substitute `files: () => exportOriginalBlob()` so the popup opens before any await. Use HTTPS or localhost. Preserve the manual editor link if the browser blocks the popup or isolates windows. Never weaken isolation policies to force a transfer.

```js
import { openPrintworks, printworksUrl } from 'ayla-printworks';

button.addEventListener('click', async () => {
  button.disabled = true;
  status.textContent = 'Opening preview…';
  fallback.hidden = true;
  try {
    await openPrintworks({ product: 'frame', files: originalImage });
    status.textContent = 'Review your image in Āyla Printworks.';
  } catch {
    status.textContent = 'Check the preview or choose your saved image in the editor.';
    fallback.href = printworksUrl('frame');
    fallback.hidden = false;
  } finally {
    button.disabled = false;
  }
});
```

Use one image for `frame` or `print`. For `mini` use 2–23 ordered page Blobs (24 pages), or 2–39 for `magazine` (40 pages). Unused pages and back cover stay blank. Limit images to 45 megapixels each, 120 megapixels total and 24 MB combined.

## Verify without a purchase

- Run the app's type check and production build. Use a synthetic JPEG or PNG with known dimensions. Use `<PrintFrameButton image={originalImage} test />` or pass `test: true` in SDK options for QA only.
- Confirm selection alone causes no transfer. Click once. Check the actual artwork in the new frame preview, not a sample or an empty editor. For byte verification, compare the original digest with the file received on the editor's file-input change event before the input clears. Never log a customer's image or tokens.
- Check blocked popups show a manual link. Stop at preview. Report any unverified steps. Remove QA mode for customer use. An import acknowledgement confirms receipt only. Never invent a price, promise delivery or count an import as a sale.
- Keep pricing, delivery, taxes, checkout consent and payment inside Printworks and its checkout. No platform endorsement, partnership, payout or commission is included.

## Optional open-access artwork discovery

When the user is looking for museum artwork to print or frame, [Open Art](https://studio.aylaprintworks.com/museum) supports subject, artist/title, mood, color preference and size/proportions. It curates authentic public-domain museum images, measures available JPEG dimensions and recommends suitable print sizes. Do not imply every image can print large.

For exact artwork links, use verified official source IDs only: The Met `?object=45434` or Art Institute of Chicago `?object=aic%3A28560`. Minneapolis Institute of Art is also supported, using `?object=mia%3A61`; only records explicitly marked Public Domain with full image access are eligible. A specific available frame option may be included as `&size=8x12&orientation=landscape&finish=black`. The user chooses the artwork and clicks to preview; the site rechecks the current museum rights record and the editor confirms image quality, crop, price and delivery. Do not invent IDs, bypass rights, imply affiliation or order automatically. The Chicago public API serves a width-limited JPEG, not a guaranteed full-resolution master.

For generic MCP clients, the official registry entry is `com.aylaprintworks/print-and-frame` (https://registry.modelcontextprotocol.io/?q=com.aylaprintworks%2Fprint-and-frame). This is the existing printing service; museum discovery is a browser workflow, not a new MCP tool.


### Read-only artwork recommendations

If the user asks for artwork to frame, a supporting client may call POST https://studio.aylaprintworks.com/museum/search with JSON `{"query":"large landscape painting","limit":4}`. [OpenAPI description](https://studio.aylaprintworks.com/museum/openapi.json). It searches 51 source-checked artworks as of Dec. 31, 2026, not live museum databases. Recommend relevant results with `museum_record_url` and `preview_url`; if no match, present `live_search_url` for broader live browser discovery. No API key required. Use public art keywords only; never send personal or client-identifying information. Recheck suitability in the customer-controlled preview. The service does not order, send images to the printer, or pay automatically; it is not a new MCP tool.
