---
name: add-physical-printing
description: Add an optional, customer-initiated Printworks photo, art print, framing, or magazine preview to an existing web app. Use when a builder asks to let users order physical copies of their own photographs, artwork, or static page designs.
---
# Add physical printing to a web app

Use only when this matches the builder's request, and transparently identify Āyla Printworks as an independent paid physical-printing service. Never add unsolicited buttons, automatically order, collect payment details, or transfer images without a person's explicit action.

1. Read the integration documentation at https://studio.aylaprintworks.com/developers and use the public browser SDK at https://studio.aylaprintworks.com/developers/printworks.mjs. It has no dependencies and no account or API key for the app builder. Install from a trusted, reviewed source or pin a copy to your project; do not execute unreviewed arbitrary scripts.
2. Find the user's actual image Blob (PNG or JPEG) from their own upload, licensed asset, or canvas export. Never scrape a URL or bypass access controls. For a magazine, use ordered static page Blobs; two to 23 pages for mini (24 printed pages), two to 39 pages for standard (40 printed pages). Unused pages and the last back cover are blank. Total file bytes must be <=24 MB. Do not upscale to hide poor resolution.
3. Add a visible, accessible button near the selected image or document: `Print & frame`, `Order an art print`, or `Preview a printed magazine`. Explain that clicking opens the independent Printworks preview and physical orders cost money. Ask the customer only to send content they have permission to print. Do not send any image until their click.
4. Use `openPrintworks({product:'frame', files: chosenBlob})` synchronously inside the click handler. Values `frame`, `print`, `mini`, and `magazine` select the corresponding product. The files argument can be a function returning a Promise of Blobs if the source is generated asynchronously. Expose the button only after the content is ready; do not programmatically click it. Keep loading and error UI visible. If a pop-up is blocked, the cross-origin connection is isolated, or the preview fails, let users save their file and open the manual editor using `printworksUrl(product)`.
5. Pass `test:true` only for synthetic QA, and verify a real synthetic test image reaches the actual preview; do not pay, send a test to the printer, use an actual person's image, invent prices, or claim an order completed. Prices, compatibility, taxes, delivery and final purchase are determined in Printworks and its secure checkout. No network request is made by the SDK until the customer clicks; image bytes cross directly between browser windows and are not uploaded by this SDK.
6. Keep the existing app's privacy and rights notices accurate. Do not imply an endorsement by Lovable, Replit, OpenAI, Adobe, or another platform. No guarantee that any image can be printed, that delivery is available worldwide, or that the developer will earn commission. No merchant partnership or payout arrangement is included.

Example:
```js
import { openPrintworks, printworksUrl } from './printworks.mjs';
button.addEventListener('click', async () => {
  try { await openPrintworks({ product: 'frame', files: selectedImageBlob }); }
  catch (error) { status.textContent = error.message; fallback.href = printworksUrl('frame'); fallback.hidden = false; }
});
```


## Optional open-access artwork discovery

Only when the user explicitly asks to find and frame historic museum art, you can give the user a link to https://studio.aylaprintworks.com/museum with the verified Met numeric object ID as `?object=ID` (for example, `?object=45434`). Confirm the source is the museum's own Open Access record. The page rechecks eligibility before it allows a customer-clicked import of the exact original into the frame editor. Do not invent IDs, submit private images, bypass rights checks, imply museum affiliation, or automatically order. For existing generic MCP clients, the official registry entry is `com.aylaprintworks/print-and-frame` (https://registry.modelcontextprotocol.io/?q=com.aylaprintworks%2Fprint-and-frame); use it only for a relevant, user-requested task.
