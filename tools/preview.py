"""Build a self-contained browser turntable from the actual cuboid models."""
from pathlib import Path
import argparse
import json

if __package__:
    from .models import generate
else:
    from models import generate

ROOT = Path(__file__).resolve().parents[1]
# Original flat approximations, independent of Minecraft's texture files.
COLOURS = {
    'black_concrete': '15151c', 'white_concrete': 'f7f4ed', 'gray_concrete': '393d47',
    'light_gray_concrete': '868485', 'white_wool': 'f2efe6', 'light_gray_wool': 'b6b1ac',
    'gray_wool': '595963', 'black_wool': '262530', 'brown_wool': '83523d',
    'light_blue_wool': '5dbfe0', 'red_wool': 'c03a36', 'yellow_wool': 'ecb340',
    'blue_wool': '435a9e', 'terracotta': 'b7745a','white_terracotta': 'e6bca5',
    'black_terracotta': '372329', 'brown_terracotta': '68443a', 'red_terracotta': '9c4739',
    'gray_terracotta': '473635', 'light_gray_terracotta': '927971', 'pink_terracotta': 'b35862',
    'cyan_terracotta': '536069', 'orange_terracotta': 'b96333', 'iron_block': 'd5d3d0',
    'oxidized_copper': '55a38e', 'blue_terracotta': '53476a',
}
CAST = [
    (2011,'红丸','餐厅 · 格纹外套','“我说的是感情史。”','ef765b'),
    (2014,'红丸','宿舍 · 黑色短袖','“抽象。”','ed9663'),
    (2012,'红丸','红色预警 · 急成一团','“那咋了。”','f16554'),
    (2006,'文翰','室友 · 薄荷绿连帽衫','“谁离红丸近？快把他手机收了！”','66bfae'),
    (2007,'方阳','室友 · 红色棒球帽','“红丸，你自己接的什么任务？”','ebba66'),
    (2008,'子睿','来串门的朋友 · 蓝紫开衫','“就发一句。信我，这把稳了。”','c1a8ed'),
]


def entries():
    files = generate()
    actors = []
    for code, name, suit, line, accent in CAST:
        model = json.loads(files[f'assets/hongwan/models/item/{code}.json'])
        boxes = []
        for element in model['elements']:
            faces = {f['texture'] for f in element['faces'].values()}
            assert len(faces) == 1, 'preview expects solid cuboids'
            texture = model['textures'][faces.pop().lstrip('#')].split('/')[-1]
            boxes.append([*element['from'], *element['to'], int(COLOURS[texture],16)])
        height = max(b[4] for b in boxes)-min(b[1] for b in boxes)
        actors.append(dict(code=code, name=name, look=suit, line=line, accent='#'+accent,
                           height=f'{height/16:.2f}', boxes=boxes))
    return actors


HTML = """<!doctype html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<title>红丸往事 · 角色预览</title>
<style>
:root{--paper:#eee8d9;--muted:#9faeac;--ink:#19312f;--accent:#ef765b}
*{box-sizing:border-box}
body{margin:0;color:var(--paper);background:#112624;font:15px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
button{font:inherit;color:inherit;background:none;border:0;cursor:pointer}
button:focus-visible,canvas:focus-visible{outline:3px solid var(--accent);outline-offset:-3px}
button:active{transform:translateY(1px)}
.shell{max-width:1210px;margin:auto;padding:0 clamp(16px,4vw,62px)}
header,footer,.controls,.plate,.brand,nav{display:flex;align-items:center}
header,footer,.plate{justify-content:space-between}
header{height:clamp(65px,10vh,100px)}
.brand{gap:12px;letter-spacing:2px;font-size:18px;font-weight:700}
.brand svg{flex:none}
.brand small{font-size:13px;font-weight:400;color:var(--muted);border-left:1px solid #50605d;padding-left:14px}
.counter,.code,.position,.label{font:12px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:1px}
.counter{color:#98aaa4}
.counter b{color:var(--paper);font-size:17px}
main{display:grid;grid-template-columns:1.55fr 1fr;min-height:570px;height:min(77vh,790px);border:1px solid #40514c;border-radius:20px;overflow:hidden}
.stage{position:relative;isolation:isolate;background:radial-gradient(ellipse at 50% 38%,#fff9e9 0%,#ede6d6 72%,#d6cdb9);color:var(--ink);overflow:hidden}
.stage:before{content:"";position:absolute;inset:0;z-index:-1;opacity:.28;background-image:linear-gradient(#b7ad9938 1px,transparent 1px),linear-gradient(90deg,#b7ad9938 1px,transparent 1px);background-size:32px 32px}
.plate{position:absolute;left:5%;right:5%;top:4%;pointer-events:none}
.label{font-size:12px;display:flex;align-items:center;gap:9px}
.label:before{content:"";width:9px;height:9px;background:var(--accent)}
.position{font-size:11px;color:#6c7168}
#model{display:block;width:100%;height:100%;touch-action:none;cursor:grab;outline-offset:-5px}
#model:active{cursor:grabbing}
.controls{position:absolute;left:0;right:0;bottom:3.4%;justify-content:center;gap:8px}
.controls button{padding:7px 13px;line-height:1.35;background:#fffaf09c;border:1px solid #b2ad9e;border-radius:7px;font-size:13px}
.controls button:hover{background:#fffdf6}
.controls button[aria-pressed=true]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
aside{background:#1a322f;padding:clamp(21px,3.4vw,46px);display:flex;flex-direction:column;justify-content:space-between;min-width:0;gap:24px}
.code{color:var(--accent)}
h1{font-size:clamp(34px,4.6vw,60px);letter-spacing:.05em;margin:.12em 0 .17em;font-weight:750;line-height:1.25}
.look{font-size:15px;letter-spacing:.07em;color:#c9d2cb}
blockquote{margin:1em 0 0;color:#fcf0d4;font-size:16px;line-height:1.6}
.dim{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid #46625a;border-bottom:1px solid #46625a;padding:14px 0;color:#a8bbb4;font-size:12px}
.dim b{display:block;color:var(--paper);font:23px ui-monospace,SFMono-Regular,Consolas,monospace;margin-top:4px}
.legend{color:#b2c0bc;font-size:13px;margin-bottom:9px}
nav{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px}
nav button{padding:0;min-width:0;border-radius:10px;overflow:hidden;color:#b3c2bc;font-size:12px;border:1px solid transparent}
nav span{display:block;padding:5px 0}
nav canvas{display:block;width:100%;aspect-ratio:1;min-height:0;height:auto;background:#3a504a}
nav button:hover{color:var(--paper);background:#37514a}
nav button[aria-pressed=true]{color:#112624;background:var(--accent);border-color:var(--accent);font-weight:650}
nav button[aria-pressed=true] canvas{background:var(--paper)}
footer{color:#9eaea7;font-size:12px;gap:12px;margin:18px 0 24px}
footer span:last-child{text-align:right}
@media(min-width:791px) and (max-width:930px){nav{gap:3px}nav span{font-size:11px}}
@media(max-width:790px){
 .shell{max-width:590px}
 header{height:62px}.brand{font-size:16px}.counter{font-size:11px}
 main{display:flex;flex-direction:column;height:auto;min-height:0;border-radius:15px}
 .stage{height:clamp(335px,55vh,520px)}
 aside{display:grid;grid-template-columns:auto 1fr;gap:16px;padding:19px 20px}
 h1{font-size:32px}.look{font-size:13px}
 .name{grid-column:1/-1;position:relative;min-height:78px}
 blockquote{position:absolute;right:0;top:0;font-size:14px;width:41%;margin:0}
 .choose{grid-column:1/-1;grid-row:1}
 .legend,.dim{display:none}
 nav button{max-width:75px}
 .controls button{padding:6px 11px}
 footer{align-items:flex-start;flex-direction:column;gap:6px}
}
@media(max-width:380px){.brand small{display:none}nav{gap:3px}nav span{font-size:11px}aside{padding:14px}.look{font-size:12px}}
</style>
</head>
<body>
<div class="shell">
<header><div class="brand"><svg viewBox="0 0 32 32" width="29" height="29" aria-hidden="true"><path fill="#ef765b" d="M8 4h16v4h4v4h3v12h-4v4H5v-4H1V12h3V8h4Z"/><path fill="#a34237" d="M5 23h22v5H5Z"/><path fill="#112624" d="M8 14h6v3H8zm10 0h6v3h-6zM11 1h7v3h4v4h-6V5h-5Z"/></svg>红丸往事<small>角色预览</small></div><div class="counter"><b id="index">01</b> / 06</div></header>
<main>
<section class="stage" aria-label="模型展台">
<canvas id="model" tabindex="0" aria-label="按住拖动旋转模型，也可按方向键调整，双击复位"></canvas>
<div class="plate"><span class="label">307 宿舍</span><span id="angle" class="position"></span></div>
<div class="controls"><button id="front">正面</button><button id="turn">自动旋转</button><button id="reset">复位</button></div>
</section>
<aside>
<div class="name" aria-live="polite"><div class="code" id="code"></div><h1 id="name"></h1><div class="look" id="look"></div><blockquote id="line"></blockquote></div>
<div class="dim"><div>模型高度 · 格<b id="height"></b></div><div>方体数量<b id="count"></b></div></div>
<div class="choose"><div class="legend">切换造型</div><nav id="nav" aria-label="角色造型"></nav></div>
</aside>
</main>
<footer><span>拖动旋转，双击复位。方向键可微调角度。</span><span>离线模型预览，非游戏截图。纯色模拟与游戏内原版材质有差异。</span></footer>
</div>
<script>
'use strict';
const actors=__ACTORS__;
const el=id=>document.getElementById(id);
const main=el('model'), rad=Math.PI/180;
const surfaces=new WeakMap();
let current=0, yaw=20, pitch=8, spin=false, pending=false, last=0, drag=null;

// Orthographic projection with a per-pixel depth buffer. Every face is a
// parallelogram, so inverting two screen axes yields its exact local UV/depth.
function draw(canvas, actor, angle, tilt, tiny=false){
  const ctx=canvas.getContext('2d');
  let w=canvas.width,h=canvas.height;
  const sy=Math.sin(angle*rad),cy=Math.cos(angle*rad),sp=Math.sin(tilt*rad),cp=Math.cos(tilt*rad);
  const boxes=actor.boxes;
  const low=Math.min(...boxes.map(b=>b[1])),high=Math.max(...boxes.map(b=>b[4]));
  const extent=high-low;
  const short=actor.code===2012;
  const scale=tiny ? Math.min(w,h)/(short?15:14) :
    Math.min(w/(short?18:21), h*(short ? .59 : .695)/extent);
  const mid=tiny && !short ? high-5 : (low+high)/2;
  const ox=w*.5,oy=h*(tiny ? .54 : .48);
  let frame=surfaces.get(canvas);
  if(!frame||frame.im.width!==w||frame.im.height!==h){
    frame={im:ctx.createImageData(w,h),zbuff:new Float32Array(w*h)};
    if(!tiny)surfaces.set(canvas,frame);
  }
  const {im,zbuff}=frame, data=im.data;
  data.fill(0);zbuff.fill(-1e5);
  function project(x,y,z){
    x-=8;y-=mid;z-=8;
    const d=-x*sy-z*cy;
    return [ox+(-x*cy+z*sy)*scale,oy+(sp*d-y*cp)*scale,cp*d+sp*y];
  }
  const axes=[[-cy,-sy*sp,-sy*cp],[0,-cp,sp],[sy,-cy*sp,-cy*cp]];
  for(const b of boxes){
    const colour=b[6];
    for(let axis=0;axis<3;axis++){
      const u=(axis+1)%3,v=(axis+2)%3,n=axes[axis];
      if(Math.abs(n[2])<.0001)continue;
      let pos=b.slice(0,3),sign=n[2]>0?1:-1;
      if(sign===1)pos[axis]=b[axis+3];
      let [x,y,d]=project(...pos);
      const a=axes[u],c=axes[v],du=b[u+3]-b[u],dv=b[v+3]-b[v];
      let ax=a[0]*scale*du,ay=a[1]*scale*du,bx=c[0]*scale*dv,by=c[1]*scale*dv;
      const det=ax*by-ay*bx;
      if(Math.abs(det)<1e-6)continue;
      let x0=Math.max(0,Math.floor(x+Math.min(0,ax)+Math.min(0,bx))),
          x1=Math.min(w,Math.ceil(x+Math.max(0,ax)+Math.max(0,bx))),
          y0=Math.max(0,Math.floor(y+Math.min(0,ay)+Math.min(0,by))),
          y1=Math.min(h,Math.ceil(y+Math.max(0,ay)+Math.max(0,by)));
      const light=.72+.36*Math.max(0,sign*(-.46*n[0]-.67*n[1]+.71*n[2]));
      const cool=Math.max(0,n[0]*sign)*8;
      let red=(colour>>16)*light+2,green=((colour>>8)&255)*light+cool*.46,blue=(colour&255)*light+cool;
      for(let j=y0;j<y1;j++)for(let i=x0;i<x1;i++){
        let dx=i+.5-x,dy=j+.5-y;
        const s=(dx*by-dy*bx)/det,t=(dy*ax-dx*ay)/det;
        if(s<0||s>1||t<0||t>1)continue;
        const key=j*w+i,depth=d+s*du*a[2]+t*dv*c[2];
        if(depth<zbuff[key])continue;
        zbuff[key]=depth;
        data[4*key]=red;data[4*key+1]=green;data[4*key+2]=blue;data[4*key+3]=255;
      }
    }
  }
  ctx.putImageData(im,0,0);
  if(!tiny){
    ctx.save();ctx.globalCompositeOperation='destination-over';
    ctx.translate(ox,oy+(mid-low)*cp*scale);
    ctx.scale((short?6:7)*scale,Math.max(.55,1.02+sp*2)*scale);
    const shade=ctx.createRadialGradient(0,0,0,0,0,1);
    shade.addColorStop(0,'rgba(56,43,28,.29)');shade.addColorStop(1,'rgba(56,43,28,0)');
    ctx.fillStyle=shade;ctx.fillRect(-1,-1,2,2);ctx.restore();
  }
}
function redraw(time){
  pending=false;
  if(spin&&!drag){if(last)yaw+=Math.min(70,time-last)*.028;last=time;}
  const rect=main.getBoundingClientRect();
  const dpr=Math.min(devicePixelRatio||1, 2, 1130/Math.max(rect.width,rect.height));
  const width=Math.max(1,Math.round(rect.width*dpr)),height=Math.max(1,Math.round(rect.height*dpr));
  if(width!==main.width || height!==main.height){main.width=width;main.height=height;}
  yaw=(yaw%360+360)%360;
  draw(main,actors[current],yaw,pitch);
  el('angle').textContent='转角 '+(Math.round(yaw)%360)+'°';
  if(spin&&!document.hidden)request();
}
function request(){
  if(pending)return;
  pending=true;
  if(document.hidden)setTimeout(()=>redraw(performance.now()),65);
  else requestAnimationFrame(redraw);
}
function rotate(on){
  spin=on;last=0;el('turn').setAttribute('aria-pressed',String(on));
  el('turn').textContent=on?'暂停旋转':'自动旋转';request();
}
function reset(front=false){yaw=front?0:20;pitch=front?0:8;rotate(false);}
function pick(i){
  current=i;const item=actors[i];
  document.documentElement.style.setProperty('--accent',item.accent);
  el('index').textContent=String(i+1).padStart(2,'0');
  el('code').textContent='NO. '+item.code;
  for(const key of ['name','look','line','height'])el(key).textContent=item[key];
  el('count').textContent=item.boxes.length;
  [...el('nav').children].forEach((b,n)=>b.setAttribute('aria-pressed',String(n===i)));
  request();
}
actors.forEach((item,i)=>{
  let btn=document.createElement('button'),thumb=document.createElement('canvas'),label=document.createElement('span');
  thumb.width=thumb.height=160;thumb.setAttribute('aria-hidden','true');
  label.textContent=['格纹','黑 T','红球'][i] || item.name;
  btn.append(thumb,label);btn.title=item.name+' · '+item.look;
  btn.onclick=()=>pick(i);el('nav').append(btn);
  draw(thumb,item,13,4,true);
});
main.onpointerdown=e=>{if(e.button!==0)return;main.setPointerCapture(e.pointerId);drag=[e.pointerId,e.clientX,e.clientY,yaw,pitch];rotate(false)};
main.onpointermove=e=>{
  if(!drag||drag[0]!==e.pointerId)return;
  yaw=drag[3]+(e.clientX-drag[1])*.46;
  pitch=Math.max(-28,Math.min(40,drag[4]+(e.clientY-drag[2])*.24));
  request();
};
main.onlostpointercapture=()=>{drag=null};
main.ondblclick=()=>reset();
main.onkeydown=e=>{
  if(e.key==='Home'){reset();return}
  const delta={ArrowLeft:[-5,0],ArrowRight:[5,0],ArrowUp:[0,4],ArrowDown:[0,-4]}[e.key];
  if(delta){e.preventDefault();yaw+=delta[0];pitch=Math.max(-28,Math.min(40,pitch+delta[1]));rotate(false);}
};
el('turn').onclick=()=>rotate(!spin);el('reset').onclick=()=>reset();el('front').onclick=()=>reset(true);
document.addEventListener('visibilitychange',()=>{last=0;if(!document.hidden)request()});
window.addEventListener('resize',request);pick(0);rotate(false);redraw(0);
</script></body></html>
"""


def build(target):
    actors=entries()
    target=Path(target)
    target.parent.mkdir(exist_ok=True,parents=True)
    payload=json.dumps(actors,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    target.write_text(HTML.replace('__ACTORS__',payload),encoding='utf8')
    print(f'{target}  {len(actors)} models · {sum(len(a["boxes"]) for a in actors)} cuboids')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'dist'/'角色预览.html')
    build(parser.parse_args().out)
