// SPDX-License-Identifier: GPL-2.0-or-later
// Browser handoff implements the public Ayla Printworks SDK message protocol.
"use strict";
const ORIGIN = "https://studio.aylaprintworks.com";
const button = document.querySelector("#open");
const status = document.querySelector("#status");
let image;
fetch("map", {cache: "no-store"}).then(response => {
  if (!response.ok) throw new Error("Expired preview");
  return response.blob();
}).then(blob => {
  if (!["image/png", "image/jpeg"].includes(blob.type) || blob.size > 24 * 1024 * 1024)
    throw new Error("Unsupported image");
  image = blob;
  status.textContent = "Ready to preview. No order will be placed.";
  button.disabled = false;
}).catch(() => {status.textContent = "Preview expired or unavailable. Return to QGIS and render it again.";});

button.addEventListener("click", () => {
  if (!image) return;
  const token = crypto.randomUUID();
  const url = new URL("/frames", ORIGIN);
  url.searchParams.set("cp_src", "ayla");
  url.searchParams.set("cp_ch", "ai_builder");
  url.searchParams.set("utm_source", "qgis");
  url.searchParams.set("cp_app", "1");
  url.hash = new URLSearchParams({ayla_app: token, source: location.origin}).toString();
  // Opening happens in the actual user click, so normal popup blockers permit it.
  let child;
  try { child = window.open(url.href, "_blank"); } catch { child = null; }
  if (!child) {
    status.textContent = "Browser blocked the preview. Allow popups or use the manual file transfer.";
    return;
  }
  button.disabled = true;
  status.textContent = "Opening your frame preview…";
  let sent = false, ready = false, done = false, data;
  const finish = message => {
    if (done) return;
    done = true;
    data = null;
    clearTimeout(timer);
    window.removeEventListener("message", receive);
    button.disabled = false;
    status.textContent = message;
  };
  const send = () => {
    if (!done && !sent && ready && data) {
      sent = true;
      try {
        child.postMessage({type:"ayla-app-files",token,files:[data]}, ORIGIN, [data]);
      } catch {
        finish("Could not transfer your map. Use the manual file transfer below.");
      }
      data = null;
    }
  };
  function receive(event) {
    if (done || event.origin !== ORIGIN || event.source !== child || event.data?.token !== token) return;
    if (event.data.type === "ayla-app-ready") {ready = true; send();}
    else if (event.data.type === "ayla-app-ack" && sent)
      finish("Map opened in the frame editor. No order was placed.");
    else if (event.data.type === "ayla-app-error" && sent)
      finish("Could not import your map automatically. Use the manual file transfer below.");
  }
  const timer = setTimeout(() => finish("Could not connect. Use the manual file transfer below."), 90000);
  window.addEventListener("message", receive);
  image.arrayBuffer().then(buffer => {if (!done) {data = buffer; send();}}).catch(() =>
    finish("Could not prepare the image. Use the manual file transfer below."));
});
