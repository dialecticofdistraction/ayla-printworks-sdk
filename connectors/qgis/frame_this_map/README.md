# Frame This Map

Your map. Printed, framed, delivered. A free, independent QGIS add-on for turning a finished print layout into a physical framed map. Optional framing/printing and delivery are sold separately by Āyla Printworks. Preview does not create a cart or order.

## Install

QGIS 3.40 or newer in the 3.x series. No extra Python packages are required. Download the release ZIP, then use **Plugins → Manage and Install Plugins → Install from ZIP**. Enable the add-on if necessary. It appears in the Web menu and toolbar. QGIS 4 is not yet advertised as supported; Windows and macOS are intended targets, but this release has been tested on Linux only.

## Make a framed map

1. Use **Project → New Print Layout** (or open an existing layout). Place your map, title, scale, legend, labels and any required credits as appropriate.
2. Click **Frame This Map** in the Web menu or toolbar. Choose exactly one layout page. Leave resolution at 300 DPI for typical fine-art prints; use a higher value when appropriate. PNG preserves crisp cartographic line work; JPEG is available for very large images.
3. Click **Render map preview**. Review the image and pixel dimensions. The export is capped at 60 megapixels and 24 MB to limit memory use and meet the editor's file limit; use a lower DPI or JPEG if needed.
4. Click **Preview your framed map**. A temporary local page shows exactly that image.
5. To compare frame options, click **Preview your framed map** in the local page. Your browser opens the Printworks editor and attempts to pass the image directly, without sharing your QGIS project. If the browser blocks the transfer, use the **Manual file transfer** controls.
6. Review the exact crop, size, frame and delivered price before any separate checkout. No obligation to purchase.

## Privacy and related terms

There is no account, analytics, telemetry or network request in the add-on before the optional browser service is opened. The temporary local preview is available only on the loopback interface, behind a random URL, and closes after five minutes or when the add-on is unloaded. Only the rendered page image is passed to the external editor after you click the preview button. The plug-in does not export vector data, project settings, layer files, embedded credentials, or georeferencing sidecars. Remember that visible labels and the map itself can contain sensitive information. Do not share a layout if you would not share its rendered image.

The optional external service handles frame selection and checkout. Product options and shipping vary by destination; preview is not proof an item is in stock. No purchase is initiated by the plugin. See [Printworks privacy](https://studio.aylaprintworks.com/privacy).

Only use map imagery you have permission to reproduce. Respect attribution and print-use restrictions of your map layers. The selected layout page is rendered as drawn, including its visible attribution. This add-on is not an official QGIS or map-provider product.

## License and development

This connector directory is GPL-2.0-or-later (see LICENSE), distinct from the separate MIT-licensed SDK elsewhere in this repository. The browser message format uses the public Ayla Printworks browser SDK protocol. No private Printworks server source or credentials are distributed. The SVG icon is original artwork released under the same license. Report issues at the linked GitHub tracker (please note “Frame This Map” in the title).

The example test builds its own synthetic vector geometry, with no third-party map data, and requires no account.
