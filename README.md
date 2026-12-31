# Āyla Printworks · Print and frame photos from your app

Add a **Print & frame** button beside an image your customer has already chosen. One click opens a free preview in Āyla Printworks. The customer reviews the crop, price and delivery there and decides whether to continue. Physical products, delivery and applicable taxes cost money. The app needs no API key, account or payment integration.

[Agent instructions](https://github.com/dialecticofdistraction/ayla-printworks-sdk/blob/main/skills/add-physical-printing/SKILL.md) · [Live browser demo](https://studio.aylaprintworks.com/developers) · [Privacy](https://studio.aylaprintworks.com/privacy) · [Standalone HTTPS example](https://dialecticofdistraction.github.io/ayla-printworks-sdk/examples/)

## Install the SDK

Run this in your web app.

```sh
npm install ayla-printworks@0.2.0
```

Review and commit the lockfile so fresh installs use the same revision. For a GitHub install of the same SDK code, use `npm install github:dialecticofdistraction/ayla-printworks-sdk#b4b201a42e5eb96317b8046d4c0ae043324aa13f`. Use the package name `ayla-printworks` in code. The plain browser module has no dependencies. The optional React entry uses the app's React 18+.

## One button in React or Next.js

Inside the client component that owns the original PNG or JPEG, render this beside the app's existing export control. Keep the file in the browser.

```tsx
'use client';

import { PrintFrameButton } from 'ayla-printworks/react';

export function ArtworkActions({ original }: { original: Blob | null }) {
  return <PrintFrameButton image={original} />;
}
```

Pass the selected `File` or full-resolution export `Blob`, never a thumbnail or URL. Keep the picker and the button on the same side of the Next.js client boundary. An optional `className` styles the button. It stays disabled until the file is ready and while importing. If a popup or opener policy prevents import, the manual link lets the customer choose their saved file.

<details>
<summary>Try it on a fresh Next.js App Router page with synthetic artwork</summary>

After installing, put this in `app/page.tsx` (or `src/app/page.tsx`) in a disposable TypeScript app. Start the app on localhost. Choose a synthetic image and click once. Confirm the actual image appears in the frame and stop before checkout. Remove the `test` prop for real customer use.

```tsx
'use client';

import { useState } from 'react';
import { PrintFrameButton } from 'ayla-printworks/react';

export default function Page() {
  const [image, setImage] = useState<File | null>(null);
  return (
    <main>
      <label>Choose artwork
        <input type="file" accept="image/png,image/jpeg"
          onChange={e => setImage(e.currentTarget.files?.[0] ?? null)} />
      </label>
      <PrintFrameButton image={image} test />
    </main>
  );
}
```

</details>

## Install the optional agent skill

The skill guides a coding agent. It does not install the runtime SDK. Review the [skill](https://github.com/dialecticofdistraction/ayla-printworks-sdk/blob/main/skills/add-physical-printing/SKILL.md), then run these commands in the project and choose your agent.

```sh
npx skills add dialecticofdistraction/ayla-printworks-sdk --list
npx skills add dialecticofdistraction/ayla-printworks-sdk --skill add-physical-printing
```

Try asking your agent to “Use add-physical-printing to put a Print & frame button beside my existing export. Pass the original image on click. Verify a synthetic preview and stop before checkout.”

## Plain JavaScript or asynchronous export

```js
import { openPrintworks, printworksUrl } from 'ayla-printworks';

button.addEventListener('click', async () => {
  try {
    await openPrintworks({ product: 'frame', files: selectedImageBlob });
    status.textContent = 'Review your image in Āyla Printworks.';
  } catch {
    status.textContent = 'Check the preview or choose your saved image in the editor.';
    fallback.href = printworksUrl('frame');
    fallback.hidden = false;
  }
});
```

Use a visible button and explain the free preview and paid physical order. Call the SDK directly in the click handler. For a canvas, pass `files: () => exportOriginalBlob()` so the tab opens before the asynchronous export begins. For a no-bundler app, copy the reviewed `index.mjs` file and change the import to `'./index.mjs'` in a module script. Never scrape a URL or transfer content without permission.

| Product | Input | Output |
|---|---|---|
| `frame` | one image | framed photo preview |
| `print` | one image | unframed art print preview |
| `mini` | 2–23 ordered pages | 24-page mini magazine, blank back cover |
| `magazine` | 2–39 ordered pages | 40-page standard magazine, blank back cover |

Inputs: PNG or JPEG; total <=24 MB; max 45 megapixels per image, 120 megapixels across all pages. The magazine editor fits pages without stretching; unused pages are blank. Source image quality is checked independently in the print editor. For unusual formats, blocked pop-ups, cross-origin-isolated apps, or larger documents, use the manual editor link to select a saved image or manually build the magazine. For synthetic QA, pass `test:true` to keep test events separate; test with real synthetic JPEG/PNG bytes; never place a paid test order.

The Promise resolves after the preview receives the file(s), not after order or payment; do not treat it as a sale. Only the customer can decide to prepare checkout or pay. Your app must not collect or transfer payment details.

## What happens to the images?

The SDK opens a new, top-level first-party Printworks page after the customer clicks. Browser window messages transfer only the selected bytes directly to the exact Printworks origin using a random, short-lived nonce. No image is uploaded or fetched by this SDK, and it sets no cookies or analytics. The regular Printworks editor handles preview, anonymous funnel measurement subject to privacy signals, print-quality checks and pricing. See the privacy notice for what happens if a customer approves checkout. Limit image access to content the customer selected and is authorized to print. Do not add this to other apps without their owners’ authorization.

The MIT license covers this small client SDK only; brand assets, Printworks server and printing service are not licensed under it. This is not an official integration of any coding platform.

## Verification

Run `npm test` from a repository checkout. The tests exercise the messaging contract with simulated windows. The React example was separately tested in Chromium with a Next.js production build, a synthetic 2400 × 3000 PNG and the live frame preview. The received bytes matched the original. No purchase or fulfillment was tested.

## Discover the service in agent tools

The existing public read-only MCP service is registered in the [official MCP Registry](https://registry.modelcontextprotocol.io/?q=com.aylaprintworks%2Fprint-and-frame) as `com.aylaprintworks/print-and-frame`. A compatible MCP client may discover it, request available frame options and a preview link. Directory presence does not imply installation, endorsement, or automatic orders.

### Connect without a partnership or API key

- [Glama connector directory](https://glama.ai/mcp/connectors/com.aylaprintworks/print-and-frame): inspect the existing seven tools, then use the connector in a compatible client. This is a public registry listing, not a partnership.
- [Open WebUI](https://docs.openwebui.com/features/tools/mcp/): an administrator can add the already-hosted server under Settings → Integrations → Connectors → MCP (Streamable HTTP). Use URL `https://magazine.commonpaste.com/mcp`, name `Āyla Printworks`, connection ID `ayla_printworks`, and Auth **None**. Verify Connection, save, and enable the connector in a chat. This is the manual connection path; the Open WebUI searchable connector catalog has not yet been confirmed to include us.
- For a web app with its own image export, use the existing browser SDK rather than a remote image URL. The customer must choose the image and explicitly click the print preview. No developer payment, user credential forwarding, order submission or revenue sharing is required.

Try a non-purchasing request: “What framed sizes would work for a 2400 × 3000 pixel photo with a black frame, delivered to California under $100?” The tools return options and a route to a free review. The customer chooses whether to open it, selects their local image if the host does not provide attachments, and pays separately only after confirming checkout. Host compatibility varies; a remote MCP client does not automatically receive chat attachments or render ChatGPT-specific widgets. No formal integration agreement or special commercial terms are implied.

### Find, print and frame museum art

[Open Art, the Āyla Printworks art librarian](https://studio.aylaprintworks.com/museum), is an independent service for customers looking for real framed fine-art prints. Search by subject, artist, title, mood, palette or desired proportions (for example, "large botanical art" or "moody coastal landscape"). The browser curates results from The Met, Art Institute of Chicago and Minneapolis Institute of Art, checks the actual museum JPEG dimensions when available and suggests suitable frame sizes. Color relevance is a preference, not a guarantee.

Share an exact verified museum record with a customer:

- The Met: [The Great Wave](https://studio.aylaprintworks.com/museum?object=45434) (numeric museum object ID).
- Art Institute of Chicago: [The Bedroom](https://studio.aylaprintworks.com/museum?object=aic%3A28560) (prefix the verified Chicago ID with `aic:`).
- Minneapolis Institute of Art: [Thomas Cole's Landscape](https://studio.aylaprintworks.com/museum?object=mia%3A61&size=24x30&orientation=landscape&finish=black) (prefix the verified Minneapolis ID with `mia:`; only works explicitly marked Public Domain with full image access). The live 30 × 24-inch preview measured 206 PPI in the selected crop; price and delivery may change.

A specific framing choice can be shared with `size=8x12&orientation=landscape&finish=black`. Use only verified artwork IDs and catalog sizes. The artist, source, rights and actual available image are checked again before the user's click imports it. The editor confirms crop, print resolution, price and delivery costs; no automatic order, image upload to the printer or payment. Never imply museum affiliation or that every artwork is suitable for a large print.


### Read-only art search for assistants

The existing [Open Art search API](https://studio.aylaprintworks.com/museum/openapi.json) accepts public art keywords or a supported museum artwork URL. It searches a source-checked catalog of 51 public-domain works verified December 31, 2026 (not the full live museum databases).

```sh
curl -X POST 'https://studio.aylaprintworks.com/museum/search' \
  -H 'Content-Type: application/json' \
  -d '{"query":"large botanical art","limit":4}'
```

Each result includes the original museum record, rights label, measured JPEG dimensions, suggested frame size when appropriate, and an exact `preview_url`. If no suitable artwork is returned, use `live_search_url` to open the broader live librarian (Met, Chicago and Minneapolis). The browser rechecks the current source record before a customer-clicked preview. No API key, new MCP tool, checkout action or order. Keep personal details, addresses and client names out of requests. Use `test:true` for synthetic QA only. Do not claim these estimates establish final print quality, price or delivery.
