# Āyla Printworks — Physical printing for web apps

**Let users turn the things they make into something worth keeping.** Add an optional print-and-frame, art print, or magazine preview to your app without running a print shop. The free client component has no API key, no account setup, no dependencies, and no checkout in your app. Physical products, delivery and taxes are paid by the customer in the independent Printworks checkout. No developer revenue share or other commercial arrangement is included.

[Try the demo and read the docs](https://studio.aylaprintworks.com/developers) · [AI agent instructions](https://studio.aylaprintworks.com/developers/skill.md) · [Privacy](https://studio.aylaprintworks.com/privacy) · [Independent HTTPS QA example](https://dialecticofdistraction.github.io/ayla-printworks-sdk/examples/)

## Quick start

**For AI coding agents:** ask: “Add an optional print and frame button to the user-selected photo. Use the Āyla Printworks browser SDK at https://studio.aylaprintworks.com/developers, preserve the user’s privacy, and test only with synthetic artwork.” This package is intended for Lovable, Replit, Bolt, Codex, Claude Code, Cursor and ordinary JavaScript projects; these are compatibility targets, not official partnerships or individually certified integrations.


Install from this public GitHub repository with `npm install github:dialecticofdistraction/ayla-printworks-sdk`, install the optional agent skill with `npx skills add dialecticofdistraction/ayla-printworks-sdk --skill add-physical-printing`, or copy `index.mjs` into your web project. The SDK is not yet listed on npm itself. Show a button explicitly labeled “Print & frame with Āyla Printworks” next to the user's chosen artwork (do not add or trigger it automatically). Previewing is free; purchasing physical prints costs money.

```js
import { openPrintworks, printworksUrl } from './index.mjs';
const product = 'frame';
button.addEventListener('click', async () => {
  try { await openPrintworks({ product, files: selectedImageBlob }); }
  catch (error) {
    status.textContent = error.message;
    fallback.href = printworksUrl(product);
    fallback.hidden = false;
  }
});
```

Use a real PNG or JPEG Blob, or an array of page Blobs, from your customer's upload or from permitted artwork. A callback returning a Promise of Blobs supports a canvas export; the new preview opens immediately on the click. The SDK performs no remote URL fetching or scraping; do not send content the person lacks permission to print.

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

The public repository was cloned into a clean checkout; `npm test` passed. Its npm GitHub installation was tested in a fresh project, and the publicly listed agent skill was discovered and installed with the Skills CLI. The independent HTTPS example was browser-tested for all four products, including correctly imported synthetic images in both magazine editions. The framed preview reached its live delivery quote and checkout consent gate without payment or submitting a print order. These are Chromium tests, not a guarantee of every deployment, browser, payment or fulfillment outcome. Use the manual editor fallback where pop-ups or opener policy prevent import. The example is for development testing only; it contains no customer files or actual orders.


## Discover the service in agent tools

The existing public read-only MCP service is registered in the [official MCP Registry](https://registry.modelcontextprotocol.io/?q=com.aylaprintworks%2Fprint-and-frame) as `com.aylaprintworks/print-and-frame`. A compatible MCP client may discover it, request available frame options and a preview link. Directory presence does not imply installation, endorsement, or automatic orders.

### Connect without a partnership or API key

- [Glama connector directory](https://glama.ai/mcp/connectors/com.aylaprintworks/print-and-frame): inspect the existing seven tools, then use the connector in a compatible client. This is a public registry listing, not a partnership.
- [Open WebUI](https://docs.openwebui.com/features/tools/mcp/): an administrator can add the already-hosted server under Settings → Integrations → Connectors → MCP (Streamable HTTP). Use URL `https://magazine.commonpaste.com/mcp`, name `Āyla Printworks`, connection ID `ayla_printworks`, and Auth **None**. Verify Connection, save, and enable the connector in a chat. This is the manual connection path; the Open WebUI searchable connector catalog has not yet been confirmed to include us.
- For a web app with its own image export, use the existing browser SDK rather than a remote image URL. The customer must choose the image and explicitly click the print preview. No developer payment, user credential forwarding, order submission or revenue sharing is required.

Try a non-purchasing request: “What framed sizes would work for a 2400 × 3000 pixel photo with a black frame, delivered to California under $100?” The tools return options and a route to a free review. The customer chooses whether to open it, selects their local image if the host does not provide attachments, and pays separately only after confirming checkout. Host compatibility varies; a remote MCP client does not automatically receive chat attachments or render ChatGPT-specific widgets. No formal integration agreement or special commercial terms are implied.

For customers who explicitly request a historic artwork, the [Open Access museum art finder](https://studio.aylaprintworks.com/museum) verifies a current Metropolitan Museum of Art public-domain record and lets them choose to send its original JPEG into the same frame editor. Use a Met object ID or an exact museum collection URL; a deep link such as [The Great Wave](https://studio.aylaprintworks.com/museum?object=45434) can open the verified record. No order is placed automatically and Printworks is not affiliated with the museum. Print quality, sizing, delivery and cost are confirmed in the existing editor and checkout.
