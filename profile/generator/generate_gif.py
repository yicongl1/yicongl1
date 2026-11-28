from PIL import Image, ImageDraw, ImageFilter, ImageFont
import json, math, os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
with open(os.path.join(ROOT,"data.json"),encoding="utf-8") as f: data=json.load(f)
W,H,N=720,390,240
duration=max(80,int(float(data.get("animation",{}).get("orbit_seconds",24))*1000/N))
def ft(size,bold=False):
 paths=(["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
 for p in paths:
  if os.path.exists(p): return ImageFont.truetype(p,size)
 return ImageFont.load_default()
base=Image.new("RGBA",(W,H)); px=base.load()
for y in range(H):
 for x in range(W):
  glow=max(0,1-math.sqrt(((x-535)/330)**2+((y-180)/260)**2))
  px[x,y]=(3, int(9+18*glow), int(7+11*glow),255)
grid=Image.new("RGBA",(W,H)); gd=ImageDraw.Draw(grid)
for x in range(0,W,22): gd.line((x,0,x,H),fill=(76,255,154,10))
for y in range(0,H,22): gd.line((0,y,W,y),fill=(76,255,154,10))
base=Image.alpha_composite(base,grid); frames=[]
stars=[(438,54),(626,78),(650,290),(454,315),(580,330),(395,160),(680,150),(490,115)]
for k in range(N):
 a=2*math.pi*k/N; frame=base.copy()
 halo=Image.new("RGBA",(W,H)); hd=ImageDraw.Draw(halo); r=118+5*math.sin(a)
 hd.ellipse((535-r,180-r,535+r,180+r),fill=(0,230,118,19))
 frame=Image.alpha_composite(frame,halo.filter(ImageFilter.GaussianBlur(30)))
 orb=Image.new("RGBA",(W,H)); od=ImageDraw.Draw(orb)
 od.ellipse((420,65,650,295),outline=(27,142,86,65)); od.ellipse((390,35,680,325),outline=(27,142,86,35))
 cx,cy=535,180
 for tilt,alpha in [(-.48,115),(.84,82),(1.88,62)]:
  pts=[]
  for j in range(181):
   q=2*math.pi*j/180; x=150*math.cos(q); y=55*math.sin(q)
   xr=x*math.cos(tilt)-y*math.sin(tilt); yr=x*math.sin(tilt)+y*math.cos(tilt)
   pts.append((cx+xr*math.cos(a)+yr*math.sin(a),cy-xr*math.sin(a)+yr*math.cos(a)))
  od.line(pts,fill=(57,232,138,alpha),width=2)
 for phase,rad in [(0,145),(2.2,120),(4.4,100)]:
  q=a+phase; x=cx+rad*math.cos(q); y=cy+.37*rad*math.sin(q)
  od.ellipse((x-3,y-3,x+3,y+3),fill=(109,255,174,235))
 frame=Image.alpha_composite(frame,orb); d=ImageDraw.Draw(frame)
 for i,(x,y) in enumerate(stars):
  al=int(45+120*(.5+.5*math.sin(a*2+i*1.4))); d.ellipse((x-1,y-1,x+1,y+1),fill=(80,239,154,al))
 white=(233,255,241,255); green=(112,230,162,255); muted=(179,217,193,255); dim=(57,125,88,255)
 d.line((42,42,678,42),fill=(60,190,120,110)); d.text((46,57),data["identity"]["eyebrow"],font=ft(9),fill=green)
 d.text((44,142),data["identity"]["name"],font=ft(49,True),fill=white); d.line((48,190,360,190),fill=(85,244,154,190),width=2)
 d.text((48,211),data["identity"]["headline"],font=ft(11),fill=(114,239,168,255))
 statement=data.get("about",{}).get("en",data.get("statement","")); words=statement.split(); lines=[]; line=""
 for word in words:
  cand=(line+" "+word).strip()
  if d.textlength(cand,font=ft(11))>340 and line: lines.append(line); line=word
  else: line=cand
 if line: lines.append(line)
 for i,line in enumerate(lines[:2]): d.text((48,239+i*18),line,font=ft(11),fill=muted)
 d.text((48,335),data["identity"]["signature"],font=ft(8),fill=(85,201,135,255))
 d.text((48,366),"PERSONAL PROFILE INTERFACE",font=ft(7),fill=dim); d.text((545,366),"BUILD · EXPLORE · CONNECT",font=ft(7),fill=dim)
 frames.append(frame.convert("RGB"))
out=os.path.join(ROOT,"profile-animated.gif")
palette=frames[0].convert("P",palette=Image.Palette.ADAPTIVE,colors=96)\nframes=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]\nframes[0].save(out,save_all=True,append_images=frames[1:],duration=duration,loop=0,optimize=True,disposal=2)
print(f"Generated {out} ({os.path.getsize(out)} bytes, {N} frames)")
