"""Palette-aware 480 x 320 raster samples from the H4 0066 host renderer.
No Pillow, native extension, or firmware executable required.
"""
from array import array
from functools import lru_cache
import json
from pathlib import Path
import sys
import zipfile
import tkinter as tk

DATA = Path(__file__).with_name('screens.h4')
with zipfile.ZipFile(DATA) as archive:
    ROLES = json.loads(archive.read('roles'))
INK = ['marker_manual','marker_auto']
KEYS = ROLES + INK
NO_CAL = {'measurements','usb','msc','about','tools','settings','theme','reset','global-sweep'}
NO_BAT = {'usb','msc'}

def rgb(color, quant):
    r,g,b=bytes.fromhex(color[1:])
    if quant:
        return (r//8*255//31,g//4*255//63,b//8*255//31)
    return r,g,b

def ink(color):
    r,g,b=bytes.fromhex(color[1:])
    r,g,b=(r&248)|(r>>5),(g&252)|(g>>6),(b&248)|(b>>5)
    v=0 if 2126*r*r+7152*g*g+722*b*b>=116400000 else 255
    return (v,v,v)

def parts(row):
    return tuple(sorted(((i,w) for i,w in enumerate(row) if w),key=lambda x:-x[1]))

@lru_cache(maxsize=12)
def load(name):
    with zipfile.ZipFile(DATA) as archive:
        raw=archive.read(name)
    count=int.from_bytes(raw[1:3],'little')
    n=len(KEYS)
    stride=n*raw[0]
    table=[]
    for start in range(3,3+count*stride,stride):
        lo=parts(raw[start:start+n])
        hi=parts(raw[start+stride-n:start+stride])
        table.append((lo,hi))
    ids=array('H',raw[3+count*stride:])
    if sys.byteorder!='little':ids.byteswap()
    if len(ids)!=480*320 or max(ids)>=count: raise ValueError(name)
    return ids,table

def mix(parts,colors):
    if not parts:return (0,0,0)
    if len(parts)==1:return colors[parts[0][0]]
    total=sum(w for _,w in parts)
    return tuple((sum(colors[k][i]*w for k,w in parts)+total//2)//total for i in range(3))

@lru_cache(maxsize=12)
def raster(name,colors,opacity):
    ids,table=load(name)
    lut=[]
    for a,b in table:
        lo=mix(a,colors)
        if a!=b:
            hi=mix(b,colors)
            lo=tuple((u*(15-opacity)+v*opacity+7)//15 for u,v in zip(lo,hi))
        lut.append(bytes(lo))
    # Only 480 entries at once, even on 32-bit Windows.
    return b''.join(b''.join(map(lut.__getitem__,ids[i:i+480])) for i in range(0,len(ids),480))

class Preview:
    def __init__(self,name,palette,quant=True,cal='Auto',low=False,bands=()):
        self.name=name
        colors=tuple(rgb(palette[k],quant) for k in ROLES)+tuple(ink(palette[k]) for k in INK)
        self.opacity=(int(palette['overlay_opacity'])*15+50)//100
        self.data=bytearray(raster(name,colors,self.opacity))
        self.tiles=[]
        def patch(src,x,y,w,h):
            other=raster(src,colors,self.opacity)
            self.tiles.append((x,y,x+w,y+h,src))
            for j in range(y,y+h):
                i=(j*480+x)*3
                self.data[i:i+3*w]=other[i:i+3*w]
        if name in NO_CAL and name not in NO_BAT:
            for j in range(4,27):
                i=(j*480+337)*3
                self.data[i:i+210]=bytes(colors[ROLES.index('header')])*70
        elif cal!='Auto' and name not in NO_CAL:
            patch('h-'+cal.lower(),337,4,70,23)
        if low and name not in NO_BAT:patch('h-low',408,4,65,23)
        if name=='bands':
            for j in bands:patch('bands-all',7+j%3*157,41+j//3*70,152,64)
        self.ox=self.oy=0
        self.width,self.height=480,320

    def point(self,x,y):
        return ((x-self.ox)*480//self.width,(y-self.oy)*320//self.height)

    def roles(self,x,y):
        if not (0<=x<480 and 0<=y<320):return []
        if self.name in NO_CAL and self.name not in NO_BAT and 337<=x<407 and 4<=y<27:return ['header']
        name=next((src for l,t,r,b,src in self.tiles if l<=x<r and t<=y<b),self.name)
        ids,table=load(name)
        a,b=table[ids[y*480+x]]
        keys=list(dict.fromkeys(KEYS[i] for i,w in (b if self.opacity>=8 else a)))
        if a!=b:keys=['overlay_opacity']+list(dict.fromkeys(keys+[KEYS[i] for i,w in a+b]))
        return keys

    def ppm(self,w=480,h=320):
        head=f'P6\n{w} {h}\n255\n'.encode()
        if (w,h)==(480,320):return head+bytes(self.data)
        columns=[3*(i*480//w) for i in range(w)]
        rows=[];prev=-1
        for j in range(h):
            y=j*320//h
            if y!=prev:
                line=self.data[y*1440:(y+1)*1440]
                row=b''.join(line[i:i+3] for i in columns)
                prev=y
            rows.append(row)
        return head+b''.join(rows)

    def draw(self,c,zoom):
        cw,ch=c.winfo_width(),c.winfo_height()
        s=min(max(24,cw-16)/480,max(16,ch-16)/320)
        if zoom!='Fit':s=min(s,float(zoom[:-1]))
        self.width,self.height=round(480*s),round(320*s)
        self.ox,self.oy=(cw-self.width)//2,(ch-self.height)//2
        self.photo=tk.PhotoImage(master=c,data=self.ppm(self.width,self.height),format='PPM')
        c.delete('all')
        c.create_image(self.ox,self.oy,image=self.photo,anchor='nw')
