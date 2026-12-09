import base64, json, glob, os, html
D = json.load(open("html/data.json"))
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
OUT = "/home/claude/html_out"; os.makedirs(OUT, exist_ok=True)
CSS = """<style>
:root{--bg:#120c0d;--card:#1d1416;--red:#e8343a;--txt:#f3eee8;--mut:#a89c98}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
h1{font-weight:900;letter-spacing:.5px;margin:0 0 6px}h1 span{color:var(--red)}.sub{color:var(--mut);margin:0 0 28px}
.wrap{max-width:1200px;margin:0 auto;padding:32px 20px 60px}
a.btn,button.btn{display:inline-block;background:var(--red);color:#fff;border:0;border-radius:999px;padding:10px 18px;font-weight:800;text-decoration:none;cursor:pointer;font-size:14px}
</style>"""
DESC = {
 "hook1":"Хук: ночная сторожка, дверь открывается, дед выходит на снег и уходит в лес с фонарём.",
 "hook2":"Хук: резкий переход на красную рацию с помехами; на «рации» — вспышка монстра.",
 "ext":"Общий план сторожки в тайге, снег, северное сияние.",
 "ded":"Комната: дед в ватнике с рацией, внук. На «Пойду в обход» дед говорит (рот) и уходит из кадра.",
 "note":"Наезд камеры на записку с правилами на столе.",
 "slam":"Дверь захлопывается: тряска камеры, затемнение, внук вздрагивает.",
 "alone":"Внук один в комнате, огонь в печи.",
 "cat":"Наезд на кота, спящего на печи (дышит, «z»).",
 "rule1":"Правило 1: жетон-щит с номером, полоска с рукописным текстом, карточки НЕЛЬЗЯ/МОЖНО на ниточках.",
 "night":"Полночь: комната в синем, угли, внук в одеяле дрожит, пар изо рта, плашка 00:00.",
 "radio":"03:00: крупно рация, свечение, помехи.",
 "radio_red":"Голос из рации шёпотом, красный свет, тряска.",
 "rule2":"Правило 2: «Не отвечать по рации… Даже если это я».",
 "window":"Окно: наезд на свет фонаря между ёлками, силуэт, следы к дому.",
 "bed":"Спальня: дед храпит в своей кровати, лунный свет.",
 "radio2":"Рация снова шипит.",
 "monster":"Вспышка: монстр в окне, челюсть двигается в такт «открой».",
 "choice":"Экран выбора: «Выйти к тому, кто в лесу» или «Остаться с тем, кто спит». Пиши в комментариях."}
plates = sorted(glob.glob("html/plates/*.jpg"))
fmt = lambda s: f"{int(s//60)}:{s%60:04.1f}"

# 1. video page
vid = b64("html/v8_small.mp4")
open(f"{OUT}/storozhka_video.html", "w").write(f"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Сторожка лесника — серия 1</title>{CSS}
<style>.v{{display:flex;flex-direction:column;align-items:center;gap:18px}}video{{height:min(86vh,1000px);aspect-ratio:9/16;border-radius:22px;background:#000;box-shadow:0 20px 60px #0009}}</style></head>
<body><div class="wrap v"><div style="text-align:center"><h1>СТОРОЖКА <span>ЛЕСНИКА</span></h1><p class="sub">Серия 1 · 1:24 · 1080×1920</p></div>
<video controls playsinline preload="metadata" src="data:video/mp4;base64,{vid}"></video>
<a class="btn" id="dl" download="Storozhka_lesnika_seriya_1.mp4" href="#">Скачать mp4</a></div>
<script>document.getElementById('dl').onclick=e=>{{e.currentTarget.href=document.querySelector('video').src}}</script></body></html>""")

# 2. storyboard
rows = ""
for sc, p in zip(D["scenes"], plates):
    txt = " ".join(s["text"] for s in D["sents"] if s["scene"] == sc["name"] and sc["a"] - 0.3 <= s["start"] < sc["b"])
    rows += f"""<div class="sc"><img src="data:image/jpeg;base64,{b64(p)}"><div class="meta"><div class="tc">{sc['i']+1:02d} · {fmt(sc['a'])} – {fmt(sc['b'])} <b>{sc['b']-sc['a']:.1f} с</b></div>
<div class="nm">{html.escape(sc['name'])}</div><p class="d">{html.escape(DESC.get(sc['name'],''))}</p><p class="vo">«{html.escape(txt)}»</p></div></div>"""
open(f"{OUT}/storozhka_raskadrovka.html", "w").write(f"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Раскадровка — Сторожка лесника</title>{CSS}
<style>.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:18px}}.sc{{background:var(--card);border-radius:18px;overflow:hidden;border:1px solid #2c2124}}
.sc img{{width:100%;aspect-ratio:9/16;object-fit:cover;display:block}}.meta{{padding:14px 16px 18px}}.tc{{color:var(--mut);font-size:13px;font-variant-numeric:tabular-nums}}.tc b{{color:var(--red)}}
.nm{{font-weight:900;text-transform:uppercase;letter-spacing:1px;margin:6px 0}}.d{{color:#d9d0cb;font-size:14px;line-height:1.45;margin:0 0 8px}}.vo{{font-style:italic;color:#fff;font-size:14px;line-height:1.45;margin:0;border-left:3px solid var(--red);padding-left:10px}}</style></head>
<body><div class="wrap"><h1>РАСКАДРОВКА · <span>СТОРОЖКА ЛЕСНИКА</span></h1><p class="sub">Серия 1 · {len(D['scenes'])} сцен · {fmt(D['total'])}</p><div class="grid">{rows}</div></div></body></html>""")

# 3. assets
groups = [("Персонажи · Сторожка лесника", ["out2/01_ded_lesnik.svg", "out2/02_ded_dvoynik_noch.svg", "out2/03_vnuk.svg", "out2/03_vnuk_spokoen.svg", "out2/04_ded_spit.svg", "out2/05_raciya.svg"]),
          ("Фоны · Сторожка лесника", ["bg2/01_storozhka_snaruzhi.svg", "bg2/02_komnata_pech_raciya.svg", "bg2/03_okno_svet_v_lesu.svg", "bg2/04_spalnya_deda.svg"]),
          ("Персонажи · первая серия (бабушка)", sorted(glob.glob("out/*.svg")))]
sec = ""
for title, files in groups:
    cards = ""
    for f in files:
        d = b64(f); nm = os.path.basename(f)
        cards += f"""<div class="a"><div class="pv"><img src="data:image/svg+xml;base64,{d}"></div><div class="an">{nm}</div><a class="btn" download="{nm}" href="data:image/svg+xml;base64,{d}">Скачать SVG</a></div>"""
    sec += f"<h2>{title}</h2><div class='ag'>{cards}</div>"
open(f"{OUT}/storozhka_personazhi_i_fony.html", "w").write(f"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Персонажи и фоны — Сторожка лесника</title>{CSS}
<style>h2{{margin:40px 0 16px;font-weight:900}}.ag{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}}.a{{background:var(--card);border-radius:18px;padding:14px;border:1px solid #2c2124;display:flex;flex-direction:column;gap:10px;align-items:flex-start}}
.pv{{width:100%;aspect-ratio:3/4;background:repeating-conic-gradient(#2a2023 0 25%,#231a1c 0 50%) 0 0/24px 24px;border-radius:12px;display:flex;align-items:center;justify-content:center;overflow:hidden}}.pv img{{max-width:92%;max-height:92%}}.an{{font-size:13px;color:var(--mut)}}</style></head>
<body><div class="wrap"><h1>ПЕРСОНАЖИ И ФОНЫ · <span>СТОРОЖКА ЛЕСНИКА</span></h1><p class="sub">Векторные файлы SVG — масштабируются без потери качества.</p>{sec}</div></body></html>""")

# 4. browser animation
imgs = {f"p{sc['i']}": b64(p) for sc, p in zip(D["scenes"], plates)}
aud = b64("html/audio.mp3")
js_imgs = ",".join(f'"{k}":"data:image/jpeg;base64,{v}"' for k, v in imgs.items())
data = json.dumps({"scenes": D["scenes"], "words": D["words"], "chunks": D["chunks"], "total": D["total"]}, ensure_ascii=False)
open(f"{OUT}/storozhka_animaciya.html", "w").write("""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Сторожка лесника — анимация</title>""" + CSS + """
<style>.st{display:flex;flex-direction:column;align-items:center;gap:14px}canvas{height:min(84vh,980px);aspect-ratio:9/16;border-radius:22px;background:#000;box-shadow:0 20px 60px #0009}
.ctl{display:flex;gap:10px;align-items:center}input[type=range]{width:min(60vw,420px);accent-color:var(--red)}.t{font-variant-numeric:tabular-nums;color:var(--mut);font-size:14px}</style></head>
<body><div class="wrap st"><h1 style="text-align:center">СТОРОЖКА <span>ЛЕСНИКА</span> · анимация</h1>
<canvas id="c" width="1080" height="1920"></canvas>
<div class="ctl"><button class="btn" id="pl">▶ Смотреть</button><input type="range" id="sk" min="0" max="1000" value="0"><span class="t" id="tm">0:00</span></div>
<audio id="au" src="data:audio/mpeg;base64,""" + aud + """"></audio></div>
<script>
const IM={""" + js_imgs + """};const D=""" + data + """;
const c=document.getElementById('c'),x=c.getContext('2d'),au=document.getElementById('au'),pl=document.getElementById('pl'),sk=document.getElementById('sk'),tm=document.getElementById('tm');
const imgs={};let loaded=0;for(const k in IM){const i=new Image();i.onload=()=>{loaded++;if(loaded===Object.keys(IM).length)draw(0)};i.src=IM[k];imgs[k]=i}
const flakes=[...Array(120)].map(()=>[Math.random()*1080,Math.random()*1920,2+Math.random()*4,60+Math.random()*100,Math.random()*6]);
const snowy=new Set(['hook1','ext','window']);
function ease(v){v=Math.max(0,Math.min(1,v));return v*v*(3-2*v)}
function draw(t){
 let si=D.scenes.findIndex(s=>t>=s.a&&t<s.b);if(si<0)si=D.scenes.length-1;const s=D.scenes[si],p=(t-s.a)/(s.b-s.a);
 x.fillStyle='#000';x.fillRect(0,0,1080,1920);
 const z=1+0.06*ease(p),sh=(s.name==='slam'||s.name==='monster')&&t-s.a<0.6?(1-(t-s.a)/0.6)*18:0;
 x.save();x.translate(540+Math.sin(t*90)*sh,960+Math.cos(t*70)*sh);x.scale(z,z);x.drawImage(imgs['p'+s.i],-540,-960,1080,1920);x.restore();
 if(snowy.has(s.name)){x.fillStyle='rgba(255,255,255,.8)';for(const f of flakes){const yy=(f[1]+f[3]*t)%1920,xx=(f[0]+Math.sin(t+f[4])*20+1080)%1080;x.beginPath();x.arc(xx,yy,f[2],0,7);x.fill()}}
 if(s.name==='monster'&&t-s.a<0.6){x.fillStyle=`rgba(170,0,0,${0.5*(1-(t-s.a)/0.6)})`;x.fillRect(0,0,1080,1920)}
 const fi=t-s.a;if(fi<0.18&&si>0){x.fillStyle=`rgba(0,0,0,${1-fi/0.18})`;x.fillRect(0,0,1080,1920)}
 // subtitles
 const ch=D.chunks.find(k=>t>=k.a&&t<k.b);
 if(ch&&!['choice'].includes(s.name)){const y={rule1:1480,rule2:1480,bed:820,radio:1430,radio_red:1430,radio2:1430,hook2:1430,monster:1480}[s.name]||1250;
  x.font='900 88px Inter,Arial Black,sans-serif';x.textBaseline='top';x.lineJoin='round';
  const ws=ch.idx.map(i=>D.words[i]);let lines=[[]],lw=0;const sp=x.measureText(' ').width;
  for(const w of ws){const m=x.measureText(w.w.toUpperCase()).width;if(lines.at(-1).length&&lw+sp+m>960){lines.push([]);lw=0}lines.at(-1).push(w);lw+=(lw?sp:0)+m}
  lines.forEach((ln,li)=>{const tw=ln.reduce((a,w)=>a+x.measureText(w.w.toUpperCase()).width,0)+sp*(ln.length-1);let xx=540-tw/2;
   for(const w of ln){const W=w.w.toUpperCase();x.lineWidth=18;x.strokeStyle='#2b2420';x.strokeText(W,xx,y+li*104);x.fillStyle=t+0.03>=w.s?(w.red?'#ee3030':'#fff'):'#9696a5';x.fillText(W,xx,y+li*104);xx+=x.measureText(W).width+sp}})}
 sk.value=t/D.total*1000;tm.textContent=Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
}
function loop(){draw(au.currentTime);if(!au.paused)requestAnimationFrame(loop)}
pl.onclick=()=>{if(au.paused){au.play();pl.textContent='❚❚ Пауза';loop()}else{au.pause();pl.textContent='▶ Смотреть'}};
sk.oninput=()=>{au.currentTime=sk.value/1000*D.total;draw(au.currentTime)};au.onended=()=>{pl.textContent='▶ Смотреть'};
</script></body></html>""")
for f in sorted(os.listdir(OUT)): print(f, round(os.path.getsize(f"{OUT}/{f}")/1e6,1), "MB")
