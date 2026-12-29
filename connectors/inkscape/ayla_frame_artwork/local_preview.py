#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Serve an expiring preview to the user's own browser on loopback only."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import secrets
import shutil
import threading
import time
import webbrowser

ORIGIN = 'https://studio.aylaprintworks.com'
LIFETIME = 15 * 60
SCRIPT = """'use strict';
const button=document.getElementById('frame'), status=document.getElementById('status'), fallback=document.getElementById('fallback');
const test=document.body.dataset.qa==='1';
const url=new URL('https://studio.aylaprintworks.com/frames');
url.searchParams.set('cp_src','ayla');url.searchParams.set('cp_ch','ai_builder');url.searchParams.set('utm_source','inkscape');
if(test)url.searchParams.set('cp_qa','1');
fallback.href=url.href;
button.addEventListener('click',async()=>{
 if(!window.isSecureContext||!window.crypto?.randomUUID){status.textContent='Automatic import unavailable. Save the PNG, then open the frame editor.';fallback.hidden=false;return;}
 button.disabled=true;status.textContent='Opening your frame preview…';
 const token=crypto.randomUUID(), destination=new URL(url); destination.searchParams.set('cp_app','1');destination.hash=new URLSearchParams({ayla_app:token,source:location.origin}).toString();
 let child,ready=false,bytes=null,done=false,sent=false,timer;
 const origin=destination.origin;
 function finish(message,failed){if(done)return;done=true;clearTimeout(timer);window.removeEventListener('message',receive);status.textContent=message;fallback.hidden=!failed;button.disabled=false;bytes=null;}
 function send(){if(done||sent||!child||!ready||!bytes)return;try{sent=true;child.postMessage({type:'ayla-app-files',token,files:[bytes]},origin,[bytes]);}catch{finish('Could not transfer your image. Save the PNG and use manual import.',true);}}
 function receive(e){if(done||e.origin!==origin||e.source!==child||e.data?.token!==token)return;if(e.data.type==='ayla-app-ready'){ready=true;send();}else if(e.data.type==='ayla-app-ack'&&sent)finish('Artwork imported. Continue in the frame preview tab. No order placed.',false);else if(e.data.type==='ayla-app-error'&&sent)finish('Automatic import failed. Save the PNG and use manual import.',true);}
 window.addEventListener('message',receive);timer=setTimeout(()=>finish('The preview did not connect. Save the PNG and use manual import.',true),90000);
 try{child=window.open(destination.href,'_blank');if(!child){finish('Your browser blocked the new tab. Save the PNG and use manual import.',true);return;}
  const response=await fetch('artwork.png',{cache:'no-store',credentials:'omit'});if(!response.ok)throw Error('Local image unavailable');bytes=await response.arrayBuffer();if(!bytes.byteLength||bytes.byteLength>24*1024*1024)throw Error('Invalid image');send();
 }catch{finish('Could not transfer your image. Save the PNG and use manual import.',true);}
});
"""
CSS = """*{box-sizing:border-box}html{background:#f5f6f6}body{margin:0;color:#172b37;font:16px system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}main{max-width:1190px;margin:auto;padding:32px 40px 55px}header{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 0 22px;border-bottom:1px solid #d5dddf;font-weight:650;letter-spacing:-.035em;font-size:22px}header span{font-size:12px;font-weight:550;letter-spacing:.065em;text-transform:uppercase;color:#5b6c75}section{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(290px,1fr);gap:60px;align-items:center;margin:32px 0 0}figure{margin:0;padding:30px 28px 20px;border:1px solid #e2e7e7;border-radius:14px;background:#e9ecea;display:grid;place-items:center;min-height:310px}img{display:block;width:auto;height:auto;max-width:100%;max-height:min(65vh,680px);box-shadow:0 6px 22px #0d27351c}figcaption{font-size:12px;line-height:1.45;color:#485d67;margin-top:17px;text-align:center}h1{font-size:clamp(37px,4.2vw,58px);font-weight:690;line-height:1.05;letter-spacing:-.056em;margin:0 0 19px}p{font-size:17px;line-height:1.55;color:#4d606b;margin:0 0 25px}button,.action{display:block;width:100%;text-align:center;padding:16px 18px;border-radius:10px;border:0;background:#203e50;font:650 16px system-ui,sans-serif;color:#fff;text-decoration:none;cursor:pointer;transition:background .15s}button:hover{background:#112735}button:disabled{opacity:.55;cursor:wait}button:focus-visible,.action:focus-visible,summary:focus-visible{outline:3px solid #476e85;outline-offset:3px}.secondary{background:transparent;color:#203e50;border:1px solid #c4ced0;margin-top:11px}.secondary:hover{background:#e6ebeb}.fineprint{font-size:13px;line-height:1.5;color:#5b6c75;margin:17px 0 0}p[role=status]{font-size:14px;line-height:1.4;color:#314f5d;margin:14px 0 0}p[role=status]:empty{display:none}details{border-top:1px solid #d5dddf;margin-top:24px;padding-top:16px;font-size:13px;line-height:1.55;color:#546770}summary{font-size:14px;color:#294655;cursor:pointer;font-weight:600}details p{font-size:13px;line-height:1.58;margin:12px 0 0}details a{color:#294655}a[hidden]{display:none}footer{display:flex;justify-content:space-between;border-top:1px solid #d5dddf;margin-top:40px;padding-top:20px;color:#5f7079;font-size:12px;gap:12px} @media(max-width:760px){main{padding:23px 18px 34px}header{padding-bottom:15px;font-size:20px}section{grid-template-columns:1fr;gap:30px;margin-top:20px}figure{padding:20px 16px 15px;min-height:0}img{max-height:48vh}h1{font-size:39px}footer{margin-top:25px;flex-wrap:wrap}}"""


def page_html(w,h,qa,nonce):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Frame your artwork · Āyla Printworks</title><meta name="referrer" content="no-referrer"><style nonce="{nonce}">{CSS}</style></head><body data-qa="{int(qa)}"><main><header>Āyla Printworks <span>Inkscape export</span></header><section aria-label="Your artwork"><figure><img src="artwork.png" alt="Your exported artwork, ready to frame"><figcaption>{w:,} × {h:,} px &nbsp;·&nbsp; Rendered PNG</figcaption></figure><div><h1>Your artwork.<br>In a real frame.</h1><p>Find the right frame, size and delivered price for your design.</p><button id="frame" type="button">Preview your framed print</button><a class="action secondary" href="artwork.png" download="Inkscape-artwork.png">Save PNG</a><a class="action secondary" id="fallback" target="_blank" rel="noopener noreferrer" hidden>Open editor for manual import</a><p id="status" role="status" aria-live="polite"></p><p class="fineprint">Free to preview. Printing and delivery are optional paid services.</p><details><summary>About this preview &amp; privacy</summary><p>This image stays on your device until you choose the Printworks preview. Only the rendered PNG transfers directly between browser tabs; the source document is not sent. No printer upload or order is made here. This temporary preview expires in 15 minutes.</p><p>Print only artwork you have permission to reproduce. See <a href="https://studio.aylaprintworks.com/privacy" target="_blank" rel="noopener noreferrer">Printworks privacy information</a>.</p></details></div></section><footer><span>Independent print &amp; framing studio</span><span>Not affiliated with Inkscape</span></footer></main><script nonce="{nonce}">{SCRIPT}</script></body></html>'''.encode('utf-8')


def make_server(png,w,h,qa=False):
    token=secrets.token_urlsafe(32)
    nonce=secrets.token_hex(16)
    prefix='/' + token + '/'
    html=page_html(w,h,qa,nonce)
    csp=f"default-src 'none'; img-src 'self'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_GET(self):
            # A random path, exact Host, same-origin image fetch; no filesystem browsing or CORS.
            if self.headers.get('Host') != '127.0.0.1:'+str(self.server.server_port):
                self.send_error(403);return
            if self.path==prefix:
                payload=html;content='text/html; charset=utf-8'
            elif self.path==prefix+'artwork.png' and self.headers.get('Sec-Fetch-Site','same-origin') in ('same-origin','none'):
                try: payload=png.read_bytes()
                except OSError: self.send_error(410);return
                content='image/png'
            else: self.send_error(404);return
            self.send_response(200);self.send_header('Content-Type',content);self.send_header('Content-Length',str(len(payload)));self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Security-Policy',csp);self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.end_headers()
            try:self.wfile.write(payload)
            except (BrokenPipeError,ConnectionResetError):pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    server.daemon_threads=True
    return server,f'http://127.0.0.1:{server.server_port}{prefix}'


def main():
    p=argparse.ArgumentParser();p.add_argument('png',type=Path);p.add_argument('width',type=int);p.add_argument('height',type=int);p.add_argument('--qa',action='store_true');p.add_argument('--no-browser',action='store_true');args=p.parse_args()
    png=args.png.resolve()
    server=None
    try:
        server,url=make_server(png,args.width,args.height,args.qa)
        if args.no_browser: print(url,flush=True)
        else: threading.Thread(target=webbrowser.open,args=(url,),daemon=True).start()
        end=time.monotonic()+LIFETIME;server.timeout=1
        while time.monotonic()<end: server.handle_request()
    finally:
        if server:server.server_close()
        # Only clean up private extension-created files; never arbitrary paths.
        if png.name=='artwork.png' and png.parent.name.startswith('ayla-frame-') and png.parent.parent==Path(__import__('tempfile').gettempdir()).resolve():
            shutil.rmtree(png.parent,ignore_errors=True)
if __name__=='__main__':main()
