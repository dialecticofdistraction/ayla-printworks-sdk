#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Render one page of an Inkscape SVG without changing it or sending it anywhere."""
import argparse
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET

MAX_PIXELS = 45_000_000
MAX_BYTES = 24 * 1024 * 1024
LONGEDGES = (3600,4800,6000,7200)
SVG = '{http://www.w3.org/2000/svg}'
INK = '{http://www.inkscape.org/namespaces/inkscape}'
SODI = '{http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd}'
UNIT = {'':1,'px':1,'in':96,'mm':96/25.4,'cm':96/2.54,'pt':96/72,'pc':16,'q':96/101.6}


def read_png(path):
    with open(path,'rb') as fp: header=fp.read(24)
    if len(header)!=24 or header[:8]!=b'\x89PNG\r\n\x1a\n' or header[12:16]!=b'IHDR':
        raise ValueError('The rendered artwork is not a PNG.')
    return struct.unpack('>II',header[16:24])


def length(value):
    m=re.fullmatch(r'\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)([a-zA-Z]*)\s*',str(value or ''))
    if not m or m[2].lower() not in UNIT:return None
    return float(m[1])*UNIT[m[2].lower()]


def page_dimensions(raw,page):
    root=ET.fromstring(raw)
    if root.tag!=SVG+'svg':raise ValueError('Please open an SVG document in Inkscape.')
    pages=root.findall('./'+SODI+'namedview/'+INK+'page')
    count=max(1,len(pages))
    if not 1<=page<=count:raise ValueError(f'Choose a page number between 1 and {count}.')
    if pages: w,h=(length(pages[page-1].get(k)) for k in ('width','height'))
    else:
        w,h=(length(root.get(k)) for k in ('width','height'))
        if w is None or h is None:
            viewbox=re.split(r'[\s,]+',root.get('viewBox','').strip())
            if len(viewbox)==4:
                try:w,h=float(viewbox[2]),float(viewbox[3])
                except ValueError:pass
    if not all(v is not None and math.isfinite(v) and v>0 for v in (w,h)):
        raise ValueError('The page must have a finite, positive width and height.')
    return (w,h),bool(pages)


def inkscape_executable():
    configured=os.environ.get('INKSCAPE_COMMAND')
    if configured and (p:=shutil.which(configured)):return p
    for name in ('inkscape.exe','inkscape'):
        if p:=shutil.which(name):return p
    if sys.platform=='win32':
        for parent in Path(sys.executable).parents:
            p=parent/'inkscape.exe'
            if p.is_file():return str(p)
    raise ValueError('Inkscape CLI not found. Install the standard Inkscape desktop release.')


def render_page(svg_path,png_path,page,bbox,longedge,multipage):
    if not all(math.isfinite(v) and v>0 for v in bbox):raise ValueError('The page must have a finite, positive width and height.')
    if longedge not in LONGEDGES:raise ValueError('Choose a listed print dimension.')
    w,h=bbox
    # Respect the existing browser editor's documented input limits.
    desired=min(longedge,round(min(longedge,math.sqrt(MAX_PIXELS*max(w,h)/min(w,h)))))
    while desired*math.ceil(desired*min(w,h)/max(w,h))>MAX_PIXELS:desired-=1
    if round(desired*min(w,h)/max(w,h))<1:raise ValueError('This page has an extreme aspect ratio. Adjust the page boundary first.')
    command=[inkscape_executable(),str(svg_path),'--export-type=png','--export-filename='+str(png_path),'--export-area-page','--export-background=#ffffff','--export-background-opacity=1',('--export-width=' if w>=h else '--export-height=')+str(desired)]
    if multipage:command.append('--export-page='+str(page))
    # The original SVG is read locally by Inkscape's own renderer, including linked local resources.
    result=subprocess.run(command,capture_output=True,timeout=120,check=False,env={**os.environ,'SELF_CALL':'true'})
    if result.returncode!=0:raise ValueError('Inkscape could not render the page. Save your document, embed linked images and try again.')
    width,height=read_png(png_path)
    if width*height>MAX_PIXELS or width<1 or height<1:raise ValueError('The artwork exceeds the editor’s 45 megapixel limit. Choose a smaller dimension.')
    if png_path.stat().st_size>MAX_BYTES:raise ValueError('This PNG exceeds 24 MB. Choose a smaller maximum print dimension.')
    return width,height


def run(argv=None,launch=None):
    p=argparse.ArgumentParser();p.add_argument('--page',type=int,default=1);p.add_argument('--longedge',type=int,default=4800);p.add_argument('--id',action='append');p.add_argument('--selected-nodes',action='append');p.add_argument('--output');p.add_argument('input_file',type=Path);args=p.parse_args(argv)
    original=args.input_file.read_bytes()
    dims,multipage=page_dimensions(original,args.page)
    workdir=Path(tempfile.mkdtemp(prefix='ayla-frame-'));png=workdir/'artwork.png'
    try:
        width,height=render_page(args.input_file,png,args.page,dims,args.longedge,multipage)
        helper=Path(__file__).resolve().with_name('local_preview.py')
        command=[sys.executable,str(helper),str(png),str(width),str(height)]
        kwargs={'stdin':subprocess.DEVNULL,'stdout':subprocess.DEVNULL,'stderr':subprocess.DEVNULL}
        if sys.platform=='win32':kwargs['creationflags']=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP
        else:kwargs['start_new_session']=True
        (launch or subprocess.Popen)(command,**kwargs)
    except Exception:
        shutil.rmtree(workdir,ignore_errors=True);raise
    # No changes: emit the identical SVG, which is what Inkscape's effect runner expects.
    if args.output: Path(args.output).write_bytes(original)
    else: sys.stdout.buffer.write(original)


if __name__=='__main__':
    try:run()
    except (OSError,RuntimeError,ValueError,ET.ParseError,subprocess.TimeoutExpired) as exc:
        print(str(exc),file=sys.stderr);sys.exit(1)
