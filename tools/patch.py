#!/usr/bin/env python3
"""Visual upgrade patch for king-of-the-river-3d (r142). Idempotent-ish: fails loudly."""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HERE, "index.html")
s = open(P, encoding="utf-8").read()
orig = s

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, f"NOT FOUND: {old[:90]!r} count={s.count(old)}"
    s = s.replace(old, new, n)

# ---------- 1) atlas textures at end of buildTex ----------
rep("""  TX.tracers=tex(32,32,(g,w,h)=>{
    const gr=g.createLinearGradient(0,0,0,h); gr.addColorStop(0,'rgba(255,255,220,0)'); gr.addColorStop(.5,'rgba(255,250,210,1)'); gr.addColorStop(1,'rgba(255,220,120,0)');
    g.fillStyle=gr; g.fillRect(11,0,10,h);
  });
}""",
"""  TX.tracers=tex(32,32,(g,w,h)=>{
    const gr=g.createLinearGradient(0,0,0,h); gr.addColorStop(0,'rgba(255,255,220,0)'); gr.addColorStop(.5,'rgba(255,250,210,1)'); gr.addColorStop(1,'rgba(255,220,120,0)');
    g.fillStyle=gr; g.fillRect(11,0,10,h);
  });
  /* r142: أطلس مرسوم للشخصيات والمراكب والضفاف — مولّد محلي ببذرة ثابتة،
     مبيستهلكش من تيار عشوائية اللعب فبصمة السلّم ما تتلمسش */
  const ar=mkRng(0xA71A5);
  const speck=(g,w,h,n,cols,a0,a1,sz)=>{ for(let i=0;i<n;i++){ g.fillStyle=cols[(ar()*cols.length)|0];
    g.globalAlpha=a0+ar()*(a1-a0); const r=1+ar()*sz; g.fillRect(ar()*w,ar()*h,r,r); } g.globalAlpha=1; };
  /* وجه على كرة: الوش في نص الأطلس، شعر فوق، ودنين على الجناب */
  TX.face=tex(128,128,(g,w,h)=>{
    const gr=g.createLinearGradient(0,0,0,h); gr.addColorStop(0,'#c98d5f'); gr.addColorStop(.55,'#b87a4e'); gr.addColorStop(1,'#9a6238');
    g.fillStyle=gr; g.fillRect(0,0,w,h);
    speck(g,w,h,260,['#a56c40','#d09a68','#8f5a34'],.12,.3,2);
    g.fillStyle='#2a1c12'; g.fillRect(0,0,w,26);                       /* شعر */
    g.beginPath(); g.ellipse(64,30,34,12,0,0,TAU); g.fill();
    g.fillStyle='#a56c40'; g.beginPath(); g.ellipse(14,64,7,11,0,0,TAU); g.ellipse(114,64,7,11,0,0,TAU); g.fill(); /* ودنين */
    g.fillStyle='#241610';
    g.fillRect(38,50,20,5); g.fillRect(70,50,20,5);                    /* حواجب */
    g.fillStyle='#fff6ea'; g.beginPath(); g.ellipse(48,62,8,5,0,0,TAU); g.ellipse(80,62,8,5,0,0,TAU); g.fill();
    g.fillStyle='#1c1008'; g.beginPath(); g.arc(48,62,3.4,0,TAU); g.arc(80,62,3.4,0,TAU); g.fill();
    g.strokeStyle='rgba(90,50,26,.8)'; g.lineWidth=3;
    g.beginPath(); g.moveTo(64,64); g.lineTo(60,78); g.lineTo(68,80); g.stroke();   /* مناخير */
    g.fillStyle='#2a1c12'; g.beginPath(); g.ellipse(64,90,17,5.5,0,0,TAU); g.fill(); /* شنب */
    g.strokeStyle='#5e3220'; g.lineWidth=3.4;
    g.beginPath(); g.arc(64,94,10,.25*Math.PI,.75*Math.PI); g.stroke();            /* بق */
    g.fillStyle='rgba(120,60,30,.35)'; g.beginPath(); g.ellipse(38,80,9,6,0,0,TAU); g.ellipse(90,80,9,6,0,0,TAU); g.fill();
  });
  /* جلابية: قاعدة فاتحة بتتلون بالخامة، ياقة وزراير وحزام وكنار */
  TX.cloth=tex(128,128,(g,w,h)=>{
    g.fillStyle='#e8e2d4'; g.fillRect(0,0,w,h);
    for(let x=0;x<w;x+=8){ g.fillStyle=(x/8)%2?'rgba(0,0,0,.055)':'rgba(255,255,255,.10)'; g.fillRect(x,0,4,h); }
    speck(g,w,h,180,['#cfc6b2','#f4efe2'],.15,.35,2);
    g.fillStyle='rgba(60,40,20,.55)';
    g.beginPath(); g.moveTo(50,0); g.lineTo(64,26); g.lineTo(78,0); g.lineTo(70,0); g.lineTo(64,15); g.lineTo(58,0); g.closePath(); g.fill();
    g.fillRect(62,24,4,44);
    g.fillStyle='#3a2a18'; for(let y=30;y<66;y+=9){ g.beginPath(); g.arc(64,y,2.2,0,TAU); g.fill(); }
    g.fillStyle='rgba(122,52,32,.85)'; g.fillRect(0,74,w,11);          /* حزام */
    g.fillStyle='rgba(255,214,140,.8)'; for(let x=4;x<w;x+=12) g.fillRect(x,78,6,3);
    g.fillStyle='rgba(60,40,20,.5)'; g.fillRect(0,116,w,4); g.fillRect(0,123,w,3);
    for(let x=2;x<w;x+=10){ g.beginPath(); g.moveTo(x,116); g.lineTo(x+5,108); g.lineTo(x+10,116); g.closePath(); g.fill(); }
  },true);
  TX.skin=tex(64,64,(g,w,h)=>{ g.fillStyle='#b87a4e'; g.fillRect(0,0,w,h);
    speck(g,w,h,160,['#a56c40','#c98d5f','#8f5a34'],.15,.35,2); },true);
  /* خشب مركب: ألواح ومسامير وخط دهان */
  TX.wood=tex(256,128,(g,w,h)=>{
    g.fillStyle='#7a5636'; g.fillRect(0,0,w,h);
    for(let y=0;y<h;y+=21){ g.fillStyle=['#83603c','#71502f','#7d5a38','#684828'][(y/21)%4]; g.fillRect(0,y,w,20);
      g.fillStyle='rgba(30,18,8,.75)'; g.fillRect(0,y+20,w,2);
      for(let i=0;i<26;i++){ g.strokeStyle='rgba(46,28,12,'+(.12+ar()*.25)+')'; g.lineWidth=1;
        const yy=y+2+ar()*17; g.beginPath(); g.moveTo(0,yy);
        g.bezierCurveTo(w*.3,yy+ar()*3-1.5,w*.7,yy+ar()*3-1.5,w,yy); g.stroke(); }
      g.fillStyle='#2e2014'; for(let x=14;x<w;x+=42){ g.beginPath(); g.arc(x+((y/21)%2)*18,y+10,2,0,TAU); g.fill(); } }
    g.fillStyle='rgba(158,42,28,.9)'; g.fillRect(0,0,w,9);
    g.fillStyle='rgba(255,220,170,.55)'; g.fillRect(0,9,w,2);
    speck(g,w,h,240,['#5e4024','#8f6c44'],.1,.28,3);
  },true);
  /* شراع فلوكة: قماش وخياطات ورقعة وشعار */
  TX.sail=tex(256,256,(g,w,h)=>{
    const gr=g.createLinearGradient(0,0,w,h); gr.addColorStop(0,'#f6ecd6'); gr.addColorStop(1,'#e2d2ae');
    g.fillStyle=gr; g.fillRect(0,0,w,h);
    for(let x=0;x<w;x+=36){ g.fillStyle='rgba(120,96,60,.20)'; g.fillRect(x,0,2,h);
      g.fillStyle='rgba(255,255,255,.35)'; g.fillRect(x+2,0,1,h); }
    for(let y=0;y<h;y+=52){ g.fillStyle='rgba(120,96,60,.14)'; g.fillRect(0,y,w,2); }
    speck(g,w,h,420,['#d8c69c','#fff8e6','#c9b384'],.1,.3,3);
    g.fillStyle='rgba(178,150,104,.55)'; g.fillRect(168,150,52,44);
    g.strokeStyle='rgba(90,66,36,.8)'; g.lineWidth=2; g.setLineDash([6,5]); g.strokeRect(168,150,52,44); g.setLineDash([]);
    g.strokeStyle='rgba(158,42,28,.85)'; g.lineWidth=7;
    g.beginPath(); g.arc(96,92,40,0,TAU); g.stroke();
    g.fillStyle='rgba(158,42,28,.85)';
    g.beginPath(); g.moveTo(96,62); g.lineTo(122,112); g.lineTo(70,112); g.closePath(); g.fill();
    g.fillStyle='#f6ecd6'; g.beginPath(); g.arc(96,96,9,0,TAU); g.fill();
    g.strokeStyle='rgba(90,66,36,.65)'; g.lineWidth=9; g.strokeRect(0,0,w,h);
  });
  /* ضفاف: رمل وحشيش وأسفلت وحجر كورنيش */
  TX.sand=tex(128,128,(g,w,h)=>{ g.fillStyle='#9a7c52'; g.fillRect(0,0,w,h);
    speck(g,w,h,900,['#b08e5e','#86683f','#c2a06c','#75582f'],.2,.5,2);
    for(let i=0;i<22;i++){ g.strokeStyle='rgba(70,50,26,.25)'; g.beginPath();
      const y=ar()*h; g.moveTo(0,y); g.bezierCurveTo(w*.3,y+6,w*.7,y-6,w,y+3); g.stroke(); } },true);
  TX.grass=tex(128,128,(g,w,h)=>{ g.fillStyle='#39512c'; g.fillRect(0,0,w,h);
    speck(g,w,h,700,['#2c4222','#4a6636','#5d7a40','#243619'],.25,.55,3);
    for(let i=0;i<260;i++){ g.strokeStyle=['#55763c','#6b8c4a','#334d26'][(ar()*3)|0]; g.lineWidth=1.4;
      const x=ar()*w,y=ar()*h; g.beginPath(); g.moveTo(x,y); g.lineTo(x+ar()*4-2,y-4-ar()*6); g.stroke(); } },true);
  TX.asphalt=tex(128,128,(g,w,h)=>{ g.fillStyle='#33343a'; g.fillRect(0,0,w,h);
    speck(g,w,h,800,['#26272c','#43444c','#55565e'],.2,.45,2);
    g.fillStyle='rgba(240,220,160,.85)'; g.fillRect(60,6,8,44); g.fillRect(60,78,8,44);
    g.fillStyle='rgba(220,225,230,.5)'; g.fillRect(3,0,4,h); g.fillRect(w-7,0,4,h); },true);
  TX.stone=tex(128,128,(g,w,h)=>{ g.fillStyle='#6e6252'; g.fillRect(0,0,w,h);
    for(let y=0;y<h;y+=32) for(let x=-32;x<w;x+=42){ const ox=x+((y/32)%2)*21;
      g.fillStyle=['#7a6d5a','#655847','#83755f'][(ar()*3)|0]; g.fillRect(ox+2,y+2,38,28);
      g.fillStyle='rgba(255,235,200,.14)'; g.fillRect(ox+2,y+2,38,3); }
    speck(g,w,h,500,['#54493a','#8d7f68'],.15,.4,2);
    g.fillStyle='rgba(40,60,50,.35)'; g.fillRect(0,h-18,w,18); },true);
  TX.reed=tex(128,128,(g,w,h)=>{ g.clearRect(0,0,w,h);
    for(let i=0;i<34;i++){ const x=6+ar()*(w-12), sway=ar()*22-11, top=8+ar()*38;
      g.strokeStyle=['#3f6b34','#557f3e','#2e5428','#7a8c46'][(ar()*4)|0]; g.lineWidth=2.6+ar()*2;
      g.beginPath(); g.moveTo(x,h); g.quadraticCurveTo(x+sway*.4,h*.55,x+sway,top); g.stroke();
      if(ar()<.4){ g.fillStyle='#6b4a26'; g.beginPath(); g.ellipse(x+sway,top+6,3.4,10,sway*.02,0,TAU); g.fill(); } } });
  TX.balloon=tex(256,128,(g,w,h)=>{ const cols=['#b83a2a','#e8c07a','#2e6b7a','#e8e0cc','#b83a2a','#d98a3a','#2e6b7a','#e8c07a'];
    for(let i=0;i<8;i++){ g.fillStyle=cols[i]; g.fillRect(i*w/8,0,w/8,h);
      const gr=g.createLinearGradient(i*w/8,0,(i+1)*w/8,0);
      gr.addColorStop(0,'rgba(0,0,0,.34)'); gr.addColorStop(.5,'rgba(255,255,255,.16)'); gr.addColorStop(1,'rgba(0,0,0,.34)');
      g.fillStyle=gr; g.fillRect(i*w/8,0,w/8,h); }
    g.fillStyle='rgba(60,30,16,.5)'; g.fillRect(0,h-14,w,14); g.fillRect(0,0,w,8); },true);
  TX.basket=tex(128,128,(g,w,h)=>{ g.fillStyle='#8a6238'; g.fillRect(0,0,w,h);
    for(let y=0;y<h;y+=16) for(let x=0;x<w;x+=16){
      g.fillStyle=((x+y)/16)%2?'#75502c':'#9a7042'; g.fillRect(x+1,y+1,14,14); }
    speck(g,w,h,220,['#5e4024','#b08a54'],.15,.35,2); },true);
  TX.crate=tex(128,128,(g,w,h)=>{ g.fillStyle='#8a6a42'; g.fillRect(0,0,w,h);
    for(let y=0;y<h;y+=26){ g.fillStyle=['#94744a','#7d5f38'][(y/26)%2]; g.fillRect(0,y,w,24);
      g.fillStyle='rgba(40,26,12,.7)'; g.fillRect(0,y+24,w,2); }
    g.strokeStyle='#5e4426'; g.lineWidth=13; g.strokeRect(6,6,w-12,h-12);
    g.beginPath(); g.moveTo(8,8); g.lineTo(w-8,h-8); g.moveTo(w-8,8); g.lineTo(8,h-8); g.stroke(); },true);
}""")

# ---------- 2) person system + crew instancing (insert before makeFelucca) ----------
rep("function makeFelucca(){",
"""/* r142: شخصية مفصلية بأطلس مرسوم — جذع/رأس/عمّة/ذراعان (عضد+ساعد)/ساقان (فخذ+ساق)
   ellipsoid لا مكعبات، والمفصل بيدور من نقطة الكتف/الكوع/الورك/الركبة.
   نسختين: مجموعة عادية (طيار/راكب/عدو) ونسخة Instanced لطاقم المراكب المحيطة
   (١١ سحبة إجمالًا مهما كان عدد المراكب — أداء A16). */
const PGEO={};
function personGeo(){
  if(PGEO.torso)return PGEO;
  const sph=(r,ws,hs)=>new THREE.SphereGeometry(r,ws||12,hs||9);
  const limb=(r0,r1,len)=>{ const g=new THREE.CylinderGeometry(r1,r0,len,8); g.translate(0,-len/2,0); return g; };
  PGEO.torso=sph(.62,14,11); PGEO.head=sph(.42,14,11);
  PGEO.hat=new THREE.TorusGeometry(.34,.17,7,14); PGEO.hatTop=sph(.36,10,7);
  PGEO.upper=limb(.17,.14,.78); PGEO.fore=limb(.13,.10,.72);
  PGEO.thigh=limb(.20,.15,.85); PGEO.shin=limb(.14,.10,.82);
  PGEO.hand=sph(.13,8,6); PGEO.foot=new THREE.BoxGeometry(.20,.12,.42);
  return PGEO;
}
const PMAT={};
function personMats(){
  if(PMAT.cloth)return PMAT;
  PMAT.cloth=new THREE.MeshLambertMaterial({map:TX.cloth,emissive:0x35302a});
  PMAT.face=new THREE.MeshLambertMaterial({map:TX.face,emissive:0x2e2018});
  PMAT.skin=new THREE.MeshLambertMaterial({map:TX.skin,emissive:0x2e2018});
  PMAT.hat=new THREE.MeshLambertMaterial({map:TX.cloth,color:0xf2ead6,emissive:0x3a362c});
  return PMAT;
}
/* هيكل مفاصل مشترك: بيرجع جذر + مفاصل + قائمة أجزاء (هندسة/خامة/لون) */
function personRig(clothHex,hatHex){
  const G=personGeo(), M=personMats();
  const root=new THREE.Group(), parts=[];
  const add=(parent,geo,mat,hex,x,y,z,sx,sy,sz)=>{
    const m=new THREE.Mesh(geo,mat); m.position.set(x,y,z);
    if(sx)m.scale.set(sx,sy,sz); parent.add(m);
    parts.push({o:m,geo:geo,mat:mat,hex:hex}); return m; };
  const hips=new THREE.Group(); hips.position.y=1.62; root.add(hips);
  add(hips,G.torso,M.cloth,clothHex,0,.52,0,1,1.28,.78);
  const headG=new THREE.Group(); headG.position.y=1.42; hips.add(headG);
  const head=add(headG,G.head,M.face,0xffffff,0,.30,0,.92,1.05,.98);
  head.rotation.y=Math.PI;   /* وش الأطلس في نص الكرة الخلفي — بنلفه لقدام */
  const hat=add(headG,G.hat,M.hat,hatHex||0xf2ead6,0,.58,0,1,.72,1); hat.rotation.x=Math.PI/2;
  add(headG,G.hatTop,M.hat,hatHex||0xf2ead6,0,.62,0,1,.62,1);
  const mkArm=s=>{ const sh=new THREE.Group(); sh.position.set(s*.62,1.02,0); hips.add(sh);
    add(sh,G.upper,M.cloth,clothHex,0,0,0);
    const el=new THREE.Group(); el.position.y=-.78; sh.add(el);
    add(el,G.fore,M.skin,0xffffff,0,0,0);
    add(el,G.hand,M.skin,0xffffff,0,-.78,0);
    return {sh:sh,el:el}; };
  const mkLeg=s=>{ const hp=new THREE.Group(); hp.position.set(s*.26,-.05,0); hips.add(hp);
    add(hp,G.thigh,M.cloth,clothHex,0,0,0);
    const kn=new THREE.Group(); kn.position.y=-.85; hp.add(kn);
    add(kn,G.shin,M.skin,0xffffff,0,0,0);
    add(kn,G.foot,M.skin,0x6b4a2f,0,-.86,.10);
    return {hp:hp,kn:kn}; };
  const aL=mkArm(-1),aR=mkArm(1),lL=mkLeg(-1),lR=mkLeg(1);
  return {root:root,hips:hips,headG:headG,head:head,parts:parts,
    shL:aL.sh,elL:aL.el,shR:aR.sh,elR:aR.el,hpL:lL.hp,knL:lL.kn,hpR:lR.hp,knR:lR.kn};
}
function makePerson(clothHex,hatHex,scale){
  const r=personRig(clothHex,hatHex);
  r.parts.forEach(p=>{ if(p.hex!==0xffffff&&p.mat===personMats().cloth){
    p.o.material=p.mat.clone(); p.o.material.color.setHex(p.hex); }
    else if(p.hex!==0xffffff&&p.mat===personMats().hat){
    p.o.material=p.mat.clone(); p.o.material.color.setHex(p.hex); } });
  if(scale)r.root.scale.setScalar(scale);
  return r;
}
/* حركات: تجديف/قيادة/تلويح/وقوف/جلوس — أطوار متقابلة وانحناء جذع */
function posePerson(r,mode,t,ph){
  const s=Math.sin(t*2.1+ph), c=Math.cos(t*2.1+ph);
  r.hips.rotation.set(0,0,0); r.headG.rotation.set(0,Math.sin(t*.6+ph)*.22,0);
  if(mode==='row'){
    r.hips.rotation.x=.30+s*.22;
    r.shL.rotation.x=-1.05+s*.55; r.shR.rotation.x=-1.05+s*.55;
    r.shL.rotation.z=.28; r.shR.rotation.z=-.28;
    r.elL.rotation.x=-.5-c*.35; r.elR.rotation.x=-.5-c*.35;
    r.hpL.rotation.x=-1.45; r.hpR.rotation.x=-1.45; r.knL.rotation.x=1.25; r.knR.rotation.x=1.25;
  }else if(mode==='steer'){
    r.hips.rotation.x=.10+Math.sin(t*1.3+ph)*.04; r.hips.rotation.z=Math.sin(t*.9+ph)*.05;
    r.shL.rotation.x=-.92; r.shR.rotation.x=-.92; r.shL.rotation.z=.34; r.shR.rotation.z=-.34;
    r.elL.rotation.x=-.38+Math.sin(t*1.7+ph)*.10; r.elR.rotation.x=-.38-Math.sin(t*1.7+ph)*.10;
    r.hpL.rotation.x=-1.35; r.hpR.rotation.x=-1.35; r.knL.rotation.x=1.35; r.knR.rotation.x=1.35;
  }else if(mode==='wave'){
    r.hips.rotation.z=Math.sin(t*1.8+ph)*.06;
    r.shR.rotation.z=-2.55+Math.sin(t*5.2+ph)*.42; r.shR.rotation.x=0; r.elR.rotation.x=-.25+Math.cos(t*5.2+ph)*.3;
    r.shL.rotation.z=.30+Math.sin(t*1.8+ph)*.12; r.shL.rotation.x=-.15; r.elL.rotation.x=-.4;
    r.hpL.rotation.x=.08; r.hpR.rotation.x=-.08; r.knL.rotation.x=.10; r.knR.rotation.x=.16;
  }else if(mode==='sit'){
    r.hips.rotation.x=.06+Math.sin(t*1.1+ph)*.03;
    r.shL.rotation.x=-.45+s*.10; r.shR.rotation.x=-.45-s*.10;
    r.shL.rotation.z=.24; r.shR.rotation.z=-.24; r.elL.rotation.x=-.75; r.elR.rotation.x=-.75;
    r.hpL.rotation.x=-1.5; r.hpR.rotation.x=-1.5; r.knL.rotation.x=1.45; r.knR.rotation.x=1.45;
  }else{ /* stand: ماسك حبل/درابزين وبيتمايل مع المركب */
    r.hips.rotation.z=Math.sin(t*1.15+ph)*.07; r.hips.rotation.x=.05;
    r.shR.rotation.x=-1.25+Math.sin(t*1.15+ph)*.10; r.shR.rotation.z=-.18; r.elR.rotation.x=-.30;
    r.shL.rotation.x=-.25-s*.14; r.shL.rotation.z=.26; r.elL.rotation.x=-.55;
    r.hpL.rotation.x=.14; r.hpR.rotation.x=-.14; r.knL.rotation.x=.18; r.knR.rotation.x=.12;
  }
}
/* طاقم المراكب المحيطة: تسجيل + حزم Instanced */
let CREW=[], CREW_IM=[];
function addCrew(boat,x,y,z,faceY,mode,clothHex,hatHex,scale){
  const r=personRig(clothHex,hatHex);
  r.root.position.set(x,y,z); r.root.rotation.y=faceY;
  if(scale)r.root.scale.setScalar(scale);
  CREW.push({boat:boat,rig:r,mode:mode,ph:CREW.length*1.37});
  return r;
}
function buildCrewPacks(){
  CREW_IM=[];
  if(!CREW.length)return;
  const nPart=CREW[0].rig.parts.length, col=new THREE.Color();
  for(let j=0;j<nPart;j++){
    const f=CREW[0].rig.parts[j];
    const im=new THREE.InstancedMesh(f.geo,f.mat,CREW.length);
    im.name='crew'+j; im.frustumCulled=false;
    im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    for(let i=0;i<CREW.length;i++) im.setColorAt(i,col.setHex(CREW[i].rig.parts[j].hex));
    if(im.instanceColor)im.instanceColor.needsUpdate=true;
    im.count=0; worldRoot.add(im); CREW_IM.push(im);
  }
  window.__crew={crews:CREW.length,parts:nPart,draws:CREW_IM.length};
}
const _cm=new THREE.Matrix4();
function syncCrew(t){
  if(!CREW_IM.length)return;
  let n=0;
  for(let i=0;i<CREW.length;i++){
    const c=CREW[i], b=c.boat;
    if(!b.visible)continue;
    const dz=b.position.z-PL.z; if(dz>320||dz<-60)continue;
    posePerson(c.rig,c.mode,t,c.ph);
    b.updateMatrix();
    c.rig.root.updateMatrix();
    _cm.multiplyMatrices(b.matrix,c.rig.root.matrix);
    c.rig.root.matrixWorld.copy(_cm);
    (function walk(o){ o.children.forEach(ch=>{ ch.updateMatrix();
      ch.matrixWorld.multiplyMatrices(o.matrixWorld,ch.matrix); walk(ch); }); })(c.rig.root);
    for(let j=0;j<CREW_IM.length;j++)
      CREW_IM[j].setMatrixAt(n,c.rig.parts[j].o.matrixWorld);
    n++;
  }
  for(let j=0;j<CREW_IM.length;j++){ CREW_IM[j].count=n; CREW_IM[j].instanceMatrix.needsUpdate=true; }
}
/* هيكل مركب مدبب من صندوق مقسّم: المقدمة تضيق وتطلع، والمؤخرة أعرض */
function hullGeo(len,wid,dep,bowUp){
  const g=new THREE.BoxGeometry(len,dep,wid,8,1,2), p=g.attributes.position;
  for(let i=0;i<p.count;i++){
    const x=p.getX(i), u=(x+len/2)/len;           /* 0 مؤخرة .. 1 مقدمة */
    const taper=u>.55?Math.max(.06,1-Math.pow((u-.55)/.45,1.6)*.94):(.82+.18*(u/.55));
    p.setZ(i,p.getZ(i)*taper);
    if(p.getY(i)>0)p.setY(i,p.getY(i)+Math.pow(Math.max(0,u-.6)/.4,2)*(bowUp||1.1)
      +Math.pow(Math.max(0,.18-u)/.18,2)*.45);
    else p.setY(i,p.getY(i)+Math.pow(Math.max(0,u-.7)/.3,2)*dep*.55);
  }
  g.computeVertexNormals(); return g;
}
function makeFelucca(){""")

open(P, "w", encoding="utf-8").write(s)
print("part1 ok, delta", len(s)-len(orig))

# ---------- 3) boat makers: tapered textured hulls + crew ----------
s = open(P, encoding="utf-8").read()
import re
def rep2(old, new, n=1):
    global s
    assert s.count(old) >= n, f"NOT FOUND2: {old[:90]!r} count={s.count(old)}"
    s = s.replace(old, new, n)

old_felucca = s[s.index("function makeFelucca(){"):s.index("function makeMotorBoat(){")]
rep2(old_felucca, """function makeFelucca(){
  const g=new THREE.Group();
  const wood=new THREE.MeshLambertMaterial({map:TX.wood,emissive:0x2a1c10});
  const dark=new THREE.MeshLambertMaterial({color:0x4a3420,emissive:0x1e140a});
  /* نفس البصمة الأفقية القديمة بالحرف (x من -4.5 لـ8) عشان نصف قطر الخبطة ما يتغيرش */
  const hull=new THREE.Mesh(hullGeo(12.5,3.4,2.2,1.5),wood); hull.position.set(1.75,.6,0); g.add(hull);
  const rim=new THREE.Mesh(new THREE.BoxGeometry(9.6,.30,3.55),dark); rim.position.set(.4,1.78,0); g.add(rim);
  const deck=new THREE.Mesh(new THREE.BoxGeometry(8.6,.22,2.9),new THREE.MeshLambertMaterial({map:TX.wood,color:0xcbb astonishing})); deck.position.set(.2,1.72,0); g.add(deck);
  [-2.6,.4,3.2].forEach(x=>{ const bench=new THREE.Mesh(new THREE.BoxGeometry(.7,.22,2.7),dark);
    bench.position.set(x,2.05,0); g.add(bench); });
  const mast=new THREE.Mesh(new THREE.CylinderGeometry(.16,.24,13,7),dark); mast.position.set(-.6,7,0); g.add(mast);
  const yard=new THREE.Mesh(new THREE.CylinderGeometry(.13,.17,11.6,7),dark); yard.position.set(2.4,8.3,0); yard.rotation.z=2.64; g.add(yard);
  const sg=new THREE.BufferGeometry();
  sg.setAttribute('position',new THREE.BufferAttribute(new Float32Array([8.6,5.2,0, -2.9,11.4,0, -1.2,2.2,0]),3));
  sg.setAttribute('uv',new THREE.BufferAttribute(new Float32Array([1,.28, 0,1, .12,0]),2));
  sg.computeVertexNormals();
  const sail=new THREE.Mesh(sg,new THREE.MeshLambertMaterial({map:TX.sail,side:THREE.DoubleSide,emissive:0x8a7d6a}));
  g.add(sail);
  /* جرار وصندوق وفانوس على السطح */
  const jarGeo=new THREE.LatheGeometry([new THREE.Vector2(.02,0),new THREE.Vector2(.42,.18),
    new THREE.Vector2(.52,.62),new THREE.Vector2(.30,1.05),new THREE.Vector2(.34,1.22)],9);
  const jarMat=new THREE.MeshLambertMaterial({color:0xa06844,emissive:0x38220f});
  [[-3.6,.75],[-3.6,-.75],[4.6,.7]].forEach(([x,z])=>{ const j=new THREE.Mesh(jarGeo,jarMat);
    j.position.set(x,1.85,z); g.add(j); });
  const crate=new THREE.Mesh(new THREE.BoxGeometry(1.25,1.05,1.25),
    new THREE.MeshLambertMaterial({map:TX.crate,emissive:0x2a1e10}));
  crate.position.set(5.4,2.35,-.6); crate.rotation.y=.4; g.add(crate);
  const lamp=new THREE.Mesh(new THREE.BoxGeometry(.42,.55,.42),
    new THREE.MeshBasicMaterial({color:0xffc27a}));
  lamp.position.set(-4.1,3.1,0); g.add(lamp);
  const lampPost=new THREE.Mesh(new THREE.CylinderGeometry(.07,.09,1.5,5),dark);
  lampPost.position.set(-4.1,2.3,0); g.add(lampPost);
  addCrew(g,-2.6,1.55,0,Math.PI/2,'row',0x3a5a7a,0xf2ead6,.92);
  addCrew(g,2.2,1.85,.55,Math.PI/2,'stand',0xe6ddc8,0xb83a2a,.95);
  return mergeGroup(g);
}
""".replace("0xcbb astonishing","0xcbb490"))

old_motor = s[s.index("function makeMotorBoat(){"):s.index("function makeBarge(){")]
rep2(old_motor, """function makeMotorBoat(){
  const g=new THREE.Group();
  const hull=new THREE.Mesh(hullGeo(13,3.7,2.0,1.0),
    new THREE.MeshLambertMaterial({map:TX.wood,color:0x9fb4c4,emissive:0x1a2430}));
  hull.position.set(.5,.7,0); g.add(hull);
  const rim=new THREE.Mesh(new THREE.BoxGeometry(10.5,.28,3.85),
    new THREE.MeshLambertMaterial({color:0x24384c,emissive:0x101a24}));
  rim.position.set(-.2,1.78,0); g.add(rim);
  const cab=new THREE.Mesh(new THREE.BoxGeometry(4,2.4,3),
    new THREE.MeshLambertMaterial({color:0xd8e4ee,emissive:0x3a424c}));
  cab.position.set(-1,2.9,0); g.add(cab);
  const win=new THREE.Mesh(new THREE.BoxGeometry(4.1,1.05,3.1),new THREE.MeshBasicMaterial({color:0x6fb8d8}));
  win.position.set(-1,3.25,0); g.add(win);
  const roof=new THREE.Mesh(new THREE.BoxGeometry(4.7,.28,3.7),
    new THREE.MeshLambertMaterial({map:TX.cloth,color:0xb83a2a,emissive:0x38120c}));
  roof.position.set(-1,4.28,0); g.add(roof);
  const motor=new THREE.Mesh(new THREE.BoxGeometry(1.1,1.9,1.0),
    new THREE.MeshLambertMaterial({color:0x2b2f36,emissive:0x0e1013}));
  motor.position.set(-6.2,1.6,0); g.add(motor);
  const crate=new THREE.Mesh(new THREE.BoxGeometry(1.4,1.1,1.4),
    new THREE.MeshLambertMaterial({map:TX.crate,emissive:0x2a1e10}));
  crate.position.set(3.9,2.4,.7); crate.rotation.y=-.3; g.add(crate);
  const wake=new THREE.Mesh(new THREE.PlaneGeometry(16,5),new THREE.MeshBasicMaterial({map:TX.glow,color:0xffffff,transparent:true,opacity:.35,depthWrite:false}));
  wake.rotation.x=-Math.PI/2; wake.position.set(-10,.35,0); g.add(wake);
  addCrew(g,1.9,1.55,-.5,Math.PI/2,'steer',0x2e6b7a,0xe8c07a,.92);
  addCrew(g,-4.3,1.55,.6,-Math.PI/2,'wave',0xd98a3a,0xf2ead6,.9);
  return mergeGroup(g);
}
""")

old_barge = s[s.index("function makeBarge(){"):s.index("function buildLandmarks(L){")]
rep2(old_barge, """function makeBarge(){
  const g=new THREE.Group();
  const hull=new THREE.Mesh(hullGeo(30,8,3.0,1.6),
    new THREE.MeshLambertMaterial({map:TX.wood,color:0xb99a72,emissive:0x2b2014}));
  hull.position.set(2,1,0); g.add(hull);
  const rim=new THREE.Mesh(new THREE.BoxGeometry(24,.4,8.3),
    new THREE.MeshLambertMaterial({color:0x54402a,emissive:0x1e150c}));
  rim.position.set(-1,2.62,0); g.add(rim);
  /* حمولة: صناديق وبراميل بدل كتلة واحدة */
  const crateMat=new THREE.MeshLambertMaterial({map:TX.crate,emissive:0x2a1e10});
  [[-4,-1.8,0],[ -4,1.8,.2],[-.5,-1.9,-.15],[-.5,1.7,.1],[3,-1.7,.3],[3,1.9,-.2],[-2.2,0,.5]].forEach(([x,z,r],i)=>{
    const c=new THREE.Mesh(new THREE.BoxGeometry(3.1,2.3,3.1),crateMat);
    c.position.set(x,3.95+(i===6?2.3:0),z); c.rotation.y=r; g.add(c); });
  const barrelMat=new THREE.MeshLambertMaterial({map:TX.wood,color:0x7a9a8c,emissive:0x1c2622});
  [[6.4,-2.2],[6.4,0],[6.4,2.2],[8.6,-1.1],[8.6,1.1]].forEach(([x,z])=>{
    const b=new THREE.Mesh(new THREE.CylinderGeometry(1.05,1.05,2.5,10),barrelMat);
    b.position.set(x,4.05,z); g.add(b); });
  const house=new THREE.Mesh(new THREE.BoxGeometry(4,2.6,4.6),
    new THREE.MeshLambertMaterial({color:0xd8e4ee,emissive:0x3a424c}));
  house.position.set(-10,4.1,0); g.add(house);
  const hwin=new THREE.Mesh(new THREE.BoxGeometry(4.1,1.0,4.7),new THREE.MeshBasicMaterial({color:0x8fd8ff}));
  hwin.position.set(-10,4.55,0); g.add(hwin);
  const hroof=new THREE.Mesh(new THREE.BoxGeometry(4.8,.3,5.4),
    new THREE.MeshLambertMaterial({map:TX.cloth,color:0x2e6b7a,emissive:0x10262c}));
  hroof.position.set(-10,5.55,0); g.add(hroof);
  const light=new THREE.Mesh(new THREE.BoxGeometry(.8,.8,.8),new THREE.MeshBasicMaterial({color:0xff6a4a}));
  light.position.set(-14,3,0); g.add(light);
  const wake=new THREE.Mesh(new THREE.PlaneGeometry(46,14),new THREE.MeshBasicMaterial({map:TX.glow,color:0xdff2ff,transparent:true,opacity:.30,depthWrite:false}));
  wake.rotation.x=-Math.PI/2; wake.position.set(-26,.35,0); g.add(wake);
  addCrew(g,11.5,2.8,1.4,Math.PI/2,'stand',0x6b4a7a,0xf2ead6,1.0);
  addCrew(g,-6.8,2.8,-2.4,-Math.PI/2,'wave',0x3a7a4a,0xe8c07a,.95);
  return mergeGroup(g);
}

""")

# ---------- 4) banks: textured + props ----------
old_banks = s[s.index("function buildBanks(L){"):s.index("function buildCity(L){")]
rep2(old_banks, """function buildBanks(L){
  const g=new THREE.Group();
  /* r142: ضفاف بملمس مرسوم (حشيش/رمل/أسفلت بخطوط/حجر كورنيش) ودعائم Instanced.
     عشوائية محلية بس — تيار اللعب ما يتلمسش. */
  const repTex=(t,rx,ry)=>{ const c=t.clone(); c.needsUpdate=true; c.repeat.set(rx,ry); return c; };
  const bankMat=new THREE.MeshLambertMaterial({map:repTex(TX.grass,10,260),emissive:0x141c10});
  const sandMat=new THREE.MeshLambertMaterial({map:repTex(TX.sand,3,300),emissive:0x241a0e});
  const roadMat=new THREE.MeshLambertMaterial({map:repTex(TX.asphalt,1,340),emissive:0x0c0d10});
  const stoneMat=new THREE.MeshLambertMaterial({map:repTex(TX.stone,300,1),emissive:0x1c1712});
  const greenMat=new THREE.MeshLambertMaterial({map:repTex(TX.grass,4,300),color:0xb8d8a8,emissive:0x16220f});
  [-1,1].forEach(sd=>{
    const bank=new THREE.Mesh(new THREE.BoxGeometry(360,10,9000),bankMat);
    bank.position.set(sd*250,-4.2,4500); g.add(bank);
    const sand=new THREE.Mesh(new THREE.BoxGeometry(14,7,9000),sandMat);
    sand.position.set(sd*66,-2.4,4500); g.add(sand);
    const wall=new THREE.Mesh(new THREE.BoxGeometry(2.2,5.2,9000),stoneMat);
    wall.position.set(sd*59.5,-.6,4500); g.add(wall);
    const green=new THREE.Mesh(new THREE.BoxGeometry(20,1.6,9000),greenMat);
    green.position.set(sd*80,1.9,4500); g.add(green);
    const road=new THREE.Mesh(new THREE.BoxGeometry(30,1.4,9000),roadMat);
    road.position.set(sd*86,1.6,4500); g.add(road);
    const kerb=new THREE.Mesh(new THREE.BoxGeometry(2,2.4,9000),new THREE.MeshBasicMaterial({color:0xffb066}));
    kerb.position.set(sd*71,2.2,4500); g.add(kerb);
  });
  /* دعائم: بوص على خط المية، صخور، أعمدة ربط، صناديق على الكورنيش */
  const pr=mkRng(0xBAA5), d=new THREE.Object3D(), len=(L.len||3000)+700;
  const mkInst=(name,geo,mat,n,place)=>{
    const im=new THREE.InstancedMesh(geo,mat,n); im.name=name;
    for(let i=0;i<n;i++){ place(i); d.updateMatrix(); im.setMatrixAt(i,d.matrix); }
    im.instanceMatrix.needsUpdate=true; g.add(im); return im; };
  mkInst('reed',new THREE.PlaneGeometry(5.5,5),
    new THREE.MeshLambertMaterial({map:TX.reed,transparent:true,alphaTest:.38,side:THREE.DoubleSide,emissive:0x16220f}),
    340,i=>{ const sd=i%2?1:-1;
      d.position.set(sd*(56.5+pr()*3.5),1.6,-160+pr()*len);
      d.rotation.set(0,pr()*TAU,(pr()-.5)*.14);
      const sc=.75+pr()*.9; d.scale.set(sc,sc,sc); });
  mkInst('rock',new THREE.IcosahedronGeometry(1.6,0),
    new THREE.MeshLambertMaterial({color:0x6e6258,flatShading:true,emissive:0x1c1712}),
    130,i=>{ const sd=i%2?1:-1;
      d.position.set(sd*(57.5+pr()*4),-.4+pr()*.9,-160+pr()*len);
      d.rotation.set(pr()*TAU,pr()*TAU,pr()*TAU);
      d.scale.set(.7+pr()*1.6,.55+pr()*.9,.7+pr()*1.4); });
  mkInst('bollard',new THREE.CylinderGeometry(.34,.44,1.7,8),
    new THREE.MeshLambertMaterial({color:0x2e343c,emissive:0x0e1116}),
    150,i=>{ const sd=i%2?1:-1, k=(i/2)|0;
      d.position.set(sd*69.5,3.6,-120+k*46+(pr()-.5)*7);
      d.rotation.set(0,0,0); d.scale.set(1,1,1); });
  mkInst('dockcrate',new THREE.BoxGeometry(2.3,2.3,2.3),
    new THREE.MeshLambertMaterial({map:TX.crate,emissive:0x241a0e}),
    90,i=>{ const sd=i%2?1:-1;
      d.position.set(sd*(74+pr()*7),3.6,-140+pr()*len);
      d.rotation.set(0,pr()*TAU,0);
      const sc=.8+pr()*.8; d.scale.set(sc,sc,sc); });
  return g;
}

""")

# LOD distances for new props + hide props in reflection
rep2("const LODD={win:LOD_FAR,lamp:LOD_FAR,cornice:LOD_FAR,balcony:LOD_DETAIL,sill:LOD_DETAIL,tank:LOD_DETAIL,",
     "const LODD={win:LOD_FAR,lamp:LOD_FAR,cornice:LOD_FAR,balcony:LOD_DETAIL,sill:LOD_DETAIL,tank:LOD_DETAIL,reed:420,rock:420,bollard:380,dockcrate:460,")
rep2("[banks,land,city].forEach(src=>{ const c=src.clone(true); c.traverse(o=>{ if(o.isMesh||o.isInstancedMesh){ o.material=Array.isArray(o.material)?o.material.map(darkM):darkM(o.material); o.castShadow=false; o.receiveShadow=false; } }); refl.add(c); rcl.push(c); });",
     "[banks,land,city].forEach(src=>{ const c=src.clone(true); c.traverse(o=>{ if(o.isMesh||o.isInstancedMesh){ o.material=Array.isArray(o.material)?o.material.map(darkM):darkM(o.material); o.castShadow=false; o.receiveShadow=false; if(o.name==='reed'||o.name==='rock'||o.name==='bollard'||o.name==='dockcrate')o.visible=false; } }); refl.add(c); rcl.push(c); });")

# crew lifecycle in buildWorld + sync in step
rep2("boats=[]; wakes=[]; bows=[]; boatRefl=[]; boatSh=[]; LAMPW.length=0; LODM.length=0;",
     "boats=[]; wakes=[]; bows=[]; boatRefl=[]; boatSh=[]; LAMPW.length=0; LODM.length=0; CREW=[]; CREW_IM=[];")
rep2("  window.__packs=packReport;\n  lodDirty=true;",
     "  window.__packs=packReport;\n  buildCrewPacks();\n  lodDirty=true;")
rep2("    const sf=boatSh[bi]; if(sf){ sf.position.set(b.position.x,0.10,b.position.z); }\n  }",
     "    const sf=boatSh[bi]; if(sf){ sf.position.set(b.position.x,0.10,b.position.z); }\n  }\n  syncCrew(G.time);")

open(P, "w", encoding="utf-8").write(s)
print("part2 ok")

# ---------- 5) rescue person: full articulated ----------
s = open(P, encoding="utf-8").read()
def rep3(old, new, n=1):
    global s
    assert s.count(old) >= n, f"NOT FOUND3: {old[:90]!r} count={s.count(old)}"
    s = s.replace(old, new, n)

rep3("""  const cloth=new THREE.MeshLambertMaterial({color:0xf6efe0,emissive:0x736c5c});
  const body=new THREE.Mesh(new THREE.BoxGeometry(1.15,2.0,.7),cloth); body.position.set(-.5,1.35,0); g.add(body);
  const head=new THREE.Mesh(new THREE.SphereGeometry(.4,10,8),new THREE.MeshLambertMaterial({color:0xc08a5a,emissive:0x6a4526}));
  head.position.set(-.5,2.65,0); g.add(head);
  /* إيدين مرفوعين على شكل V: الشكل اللي يفرّق راكب بيطلب النجدة عن صندوق على الماية */
  const arms=[];
  for(const sgn of [-1,1]){
    const arm=new THREE.Mesh(new THREE.BoxGeometry(.26,1.35,.26),cloth);
    arm.geometry.translate(0,.68,0); arm.position.set(-.5+sgn*.34,2.25,0); arm.rotation.z=sgn*.55; g.add(arm); arms.push(arm);
  }""",
"""  /* r142: راكب مفصلي كامل بجلابية وعمّة — إيدين مرفوعين V وبيتلوّحوا من الكتف والكوع */
  const pers=makePerson(0xf0e6ce,0xb83a2a,.98);
  pers.root.position.set(-.5,.18,0); pers.root.rotation.y=Math.PI; g.add(pers.root);
  const body=pers.root, head=pers.head;
  const arms=[pers.shL,pers.shR];
  pers.shL.rotation.z=-2.45; pers.shR.rotation.z=2.45;
  pers.elL.rotation.x=-.3; pers.elR.rotation.x=-.3;""")
# raft planks textured + barrel
rep3("""  const woodA=new THREE.MeshLambertMaterial({color:0x6b4a2f,emissive:0x3a2718});
  const woodB=new THREE.MeshLambertMaterial({color:0x8a6238,emissive:0x46301c});""",
"""  const woodA=new THREE.MeshLambertMaterial({map:TX.wood,emissive:0x3a2718});
  const woodB=new THREE.MeshLambertMaterial({map:TX.wood,color:0xd8b890,emissive:0x46301c});""")
rep3("  ring.rotation.x=Math.PI/2; ring.position.set(1.7,.52,.3); g.add(ring);",
"""  ring.rotation.x=Math.PI/2; ring.position.set(1.7,.52,.3); g.add(ring);
  const barrel=new THREE.Mesh(new THREE.CylinderGeometry(.62,.62,1.35,10),
    new THREE.MeshLambertMaterial({map:TX.wood,color:0x8fb8c8,emissive:0x24343c}));
  barrel.position.set(2.0,.85,-1.5); g.add(barrel);""")
# rescue wave animation: shoulders already V; updateRescue sets rotation.z=-.55-/+.55 -> adapt
rep3("    r.arms[0].rotation.z=-.55-wv; r.arms[1].rotation.z=.55+wv;",
     "    r.arms[0].rotation.z=-2.45-wv; r.arms[1].rotation.z=2.45+wv;")

# ---------- 6) enemy boat crew + textured hull ----------
rep3("  const hull=new THREE.Mesh(new THREE.BoxGeometry(13,2.6,5),wood); hull.position.y=1; g.add(hull);",
"""  const hull=new THREE.Mesh(hullGeo(15,5,2.8,1.2),
    new THREE.MeshLambertMaterial({map:TX.wood,color:0x8a6a58,emissive:0x241610}));
  hull.rotation.y=Math.PI/2; hull.position.y=1; g.add(hull);""")
rep3("  g.userData.led=led;",
"""  g.userData.led=led;
  /* r142: مدفعجي مفصلي ورا البرج وقبطان عند الكابينة */
  const gunner=makePerson(0x4a3a2e,0x2e2a26,.95);
  gunner.root.position.set(3.4,2.55,1.9); gunner.root.rotation.y=Math.PI; g.add(gunner.root);
  posePerson(gunner,'steer',0,0);
  const capt=makePerson(0x5a2e22,0xe8c07a,.92);
  capt.root.position.set(-3.4,5.45,0); capt.root.rotation.y=Math.PI; g.add(capt.root);
  posePerson(capt,'stand',0,1.3);
  g.userData.crew=[gunner,capt];""")
# animate enemy crew in updateEnemies boat branch
rep3("      e.mesh.rotation.z=Math.sin(e.t*1.2)*.05;",
"""      e.mesh.rotation.z=Math.sin(e.t*1.2)*.05;
      if(e.mesh.userData.crew){ posePerson(e.mesh.userData.crew[0],'steer',e.t*1.4,0);
        posePerson(e.mesh.userData.crew[1],'stand',e.t,1.3); }""")

# ---------- 7) enemy plane pilot + prop ----------
rep3("  const can=new THREE.Mesh(new THREE.SphereGeometry(.8,10,8,0,TAU,0,Math.PI/2),glass); can.position.set(0,.7,-1.4); can.scale.set(.85,.95,1.7); g.add(can);",
"""  const can=new THREE.Mesh(new THREE.SphereGeometry(.8,10,8,0,TAU,0,Math.PI/2),glass); can.position.set(0,.7,-1.4); can.scale.set(.85,.95,1.7); g.add(can);
  const epilot=makePerson(0x3a2e28,0x1d1518,.62);
  epilot.root.position.set(0,-.55,-1.1); epilot.root.rotation.y=Math.PI; g.add(epilot.root);
  posePerson(epilot,'sit',0,.7); g.userData.crew=[epilot];
  const eprop=new THREE.Mesh(new THREE.CircleGeometry(1.9,20),
    new THREE.MeshBasicMaterial({color:0xd8e2ee,transparent:true,opacity:.14,depthWrite:false,side:THREE.DoubleSide,fog:false}));
  eprop.position.z=-6.6; g.add(eprop); g.userData.prop=eprop;""")
rep3("      e.mesh.position.set(e.x,e.y,e.z); e.mesh.rotation.z=Math.sin(e.t*1.9)*.5;",
"""      e.mesh.position.set(e.x,e.y,e.z); e.mesh.rotation.z=Math.sin(e.t*1.9)*.5;
      if(e.mesh.userData.prop)e.mesh.userData.prop.rotation.z=e.t*38;
      if(e.mesh.userData.crew)posePerson(e.mesh.userData.crew[0],'sit',e.t*1.6,.7);""")

# ---------- 8) balloon: striped atlas, basket, pilot ----------
old_bal = s[s.index("function makeBalloon(){"):s.index("function spawnEnemy(kind,opt){")]
rep3(old_bal, """function makeBalloon(){
  const g=new THREE.Group();
  const s=new THREE.Mesh(new THREE.SphereGeometry(4.2,18,13),
    new THREE.MeshLambertMaterial({map:TX.balloon,emissive:0x38241a}));
  s.scale.set(1,1.15,1); s.position.y=5.5; g.add(s);
  const skirt=new THREE.Mesh(new THREE.CylinderGeometry(1.7,2.5,1.6,12,1,true),
    new THREE.MeshLambertMaterial({map:TX.balloon,color:0x9a8a7a,side:THREE.DoubleSide,emissive:0x2a1e14}));
  skirt.position.y=1.55; g.add(skirt);
  const bas=new THREE.Mesh(new THREE.CylinderGeometry(1.55,1.25,1.9,10),
    new THREE.MeshLambertMaterial({map:TX.basket,emissive:0x2e2012}));
  bas.position.y=-.4; g.add(bas);
  const rim=new THREE.Mesh(new THREE.TorusGeometry(1.55,.14,6,14),
    new THREE.MeshLambertMaterial({color:0x5e4426,emissive:0x20140a}));
  rim.rotation.x=Math.PI/2; rim.position.y=.55; g.add(rim);
  for(let i=0;i<4;i++){ const a=i*Math.PI/2+.4;
    const rope=new THREE.Mesh(new THREE.CylinderGeometry(.055,.055,3.4,4),
      new THREE.MeshBasicMaterial({color:0x3a2c1c}));
    rope.position.set(Math.cos(a)*1.45,1.5,Math.sin(a)*1.45);
    rope.rotation.z=Math.cos(a)*.42; rope.rotation.x=-Math.sin(a)*.42; g.add(rope); }
  [-1,1].forEach(sd=>{ const bag=new THREE.Mesh(new THREE.SphereGeometry(.55,8,7),
      new THREE.MeshLambertMaterial({map:TX.cloth,color:0x8a7a5c,emissive:0x2a2114}));
    bag.scale.set(1,1.25,1); bag.position.set(sd*1.75,-.7,0); g.add(bag); });
  const pilot=makePerson(0x2e6b7a,0xe8c07a,.88);
  pilot.root.position.set(0,.1,0); pilot.root.rotation.y=Math.PI; g.add(pilot.root);
  posePerson(pilot,'wave',0,2.1); g.userData.crew=[pilot];
  return g;
}
""")
rep3("      e.mesh.position.set(e.x,e.y+Math.sin(e.t*1.1)*.6,e.z); e.mesh.rotation.y=e.t*.3;",
"""      e.mesh.position.set(e.x,e.y+Math.sin(e.t*1.1)*.6,e.z); e.mesh.rotation.y=e.t*.3;
      if(e.mesh.userData.crew)posePerson(e.mesh.userData.crew[0],'wave',e.t,2.1);""")

# ---------- 9) player pilot in cockpit ----------
rep3("  const frame=new THREE.Mesh(new THREE.TorusGeometry(1.0,.075,5,14,Math.PI),navy); frame.position.set(0,.98,3.05); frame.rotation.y=Math.PI/2; g.add(frame);",
"""  const frame=new THREE.Mesh(new THREE.TorusGeometry(1.0,.075,5,14,Math.PI),navy); frame.position.set(0,.98,3.05); frame.rotation.y=Math.PI/2; g.add(frame);
  /* r142: طيار مفصلي باين من الكاميرا الخلفية — راسه بتلف مع الميل وإيده على العصاية */
  const pilot=makePerson(0x7a4a2e,0xf2ead6,.60);
  pilot.root.position.set(0,.42,2.15); g.add(pilot.root);
  posePerson(pilot,'steer',0,0);
  const scarf=new THREE.Mesh(new THREE.PlaneGeometry(.34,1.5,1,4),
    new THREE.MeshLambertMaterial({map:TX.cloth,color:0xb83a2a,side:THREE.DoubleSide,emissive:0x38120c}));
  scarf.position.set(0,1.72,1.35); scarf.rotation.x=1.15; g.add(scarf);
  PLANE.pilot=pilot; PLANE.scarf=scarf;""")
rep3("  if(PLANE.propG)PLANE.propG.rotation.z=-G.time*46;",
"""  if(PLANE.propG)PLANE.propG.rotation.z=-G.time*46;
  if(PLANE.pilot){ posePerson(PLANE.pilot,'steer',G.time,0);
    PLANE.pilot.headG.rotation.y=clamp(-PL.roll*1.15,-.8,.8);
    PLANE.pilot.headG.rotation.z=clamp(PL.roll*.55,-.45,.45); }
  if(PLANE.scarf){ PLANE.scarf.rotation.x=1.15+Math.sin(G.time*9)*.16;
    PLANE.scarf.rotation.z=Math.sin(G.time*7.3)*.22-PL.roll*.7; }""")

# ---------- 10) boss deck crew silhouettes ----------
rep3("  g.userData={turrets,lamps,flag:null,parts:[]};",
"""  const bcrew=[];
  [[10,5.6,3.4,'stand'],[-16,5.6,-3.2,'wave'],[22,5.6,-2.6,'stand']].forEach(([x,y,z,mode],i)=>{
    const p=makePerson(0x2c343c,0x1a1e24,1.05);
    p.root.position.set(x,y,z); p.root.rotation.y=Math.PI; g.add(p.root);
    posePerson(p,mode,0,i*1.7); bcrew.push({p:p,mode:mode,ph:i*1.7}); });
  g.userData={turrets,lamps,flag:null,parts:[],crew:bcrew};""")

# ---------- 11) lighting: warmer rim + hemi ground bounce ----------
rep3("const rim=new THREE.DirectionalLight(0x5f9bff,0.35);",
     "const rim=new THREE.DirectionalLight(0x5f9bff,0.5);")
rep3("const hemi=new THREE.HemisphereLight(0xffc08a,0x2a1d16,_hi);",
     "const hemi=new THREE.HemisphereLight(0xffc08a,0x3d2c1e,_hi);")

# ---------- 12) BUILD bump + export spawnEnemy for QA staging ----------
rep3("const BUILD='r141 · 17:15';", "const BUILD='r142 · visual';")
rep3('<script src="three.min.js?v=r141-17-15"></script>',
     '<script src="three.min.js?v=r142-visual"></script>')
rep3("window.__api={G,PL,EN,BUL,FX,LEVELS,INPUT,",
     "window.__api={G,PL,EN,BUL,FX,LEVELS,INPUT,spawnEnemy,makePerson,posePerson,")

open(P, "w", encoding="utf-8").write(s)
print("part3 ok")
