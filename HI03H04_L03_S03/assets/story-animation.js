(() => {
let artwork;
function loadArt(){
 return artwork ??= Promise.all(['yard','aman','riya','pot','ball'].map(async key=>{
 const i=new Image();i.src=key==='ball'?'assets/Images/title_page.webp':'assets/cover/'+key+'.png';await i.decode();return i;
}));
}
// Story illustrations 05–10 correspond to lesson pages 6–11.
async function prepareCharacterScene(pic,page){
 const im=new Image();
 im.src=window.offlineStoryArt?.[page] || pic.currentSrc || pic.src;
 let voice=null, raf=0;
 await im.decode();
 if(!pic.isConnected)return;
 const cv=document.createElement('canvas');
 cv.width=1464;cv.height=732;cv.className=pic.className;
 cv.setAttribute('role','img');cv.setAttribute('aria-label',pic.alt||'कहानी का चित्र');
 const g=cv.getContext('2d');
 if(!g)return;
 g.scale(2.4,2.4);
 cv.style.backgroundImage='url("'+im.src+'")';
 cv.style.backgroundSize='cover';
 cv.style.backgroundPosition='center';
 cv.addEventListener('contextlost',()=>cv.replaceWith(pic),{once:true});
 const {PI,sin,cos}=Math, tau=2*PI;
 const clamp=x=>Math.max(0,Math.min(1,x));
 const ease=x=>.5-.5*cos(PI*clamp(x));
 const pulse=(t,start,len)=>sin(PI*clamp((t-start)/len))**2;
 function ink(points,opacity,color='#59476d',width=1.65){
   g.save();g.globalAlpha=clamp(opacity);g.lineCap='round';g.strokeStyle=color;g.lineWidth=width;
   g.beginPath();g.moveTo(points[0],points[1]);g.quadraticCurveTo(...points.slice(2));g.stroke();g.restore()
 }
 function spark(x,y,t,delay,r){
   let u=clamp((t-delay)/.82);if(u===0||u===1)return;
   g.save();g.translate(x,y-10*u);g.rotate(.4*u);g.globalAlpha=sin(PI*u);
   let k=r*sin(PI*u);g.beginPath();g.moveTo(0,-k);
   for(let i=0;i<4;i++){g.quadraticCurveTo(0,0,k,0);g.rotate(PI/2)}
   g.fillStyle='#ffb11e';g.fill();g.strokeStyle='#fff7c5';g.lineWidth=1;g.stroke();g.restore()
 }
 // Skin the painted joints with continuous weights, keeping the surrounding artwork fixed.
 function smooth(lo,hi,x){const s=clamp((x-lo)/(hi-lo));return s*s*(3-2*s)}
 function bone(x,y,px,py,a,w,dx=0,dy=0){
   const ca=cos(a)-1,sa=sin(a);
   return [w*((x-px)*ca-(y-py)*sa+dx),w*((y-py)*ca+(x-px)*sa+dy)];
 }
 function skin(left,top,right,bottom,weights){
   const scale=2.4,w=Math.ceil((right-left)*scale),h=Math.ceil((bottom-top)*scale);
   const x0=Math.round(left*scale),y0=Math.round(top*scale);
   const base=document.createElement('canvas');base.width=w;base.height=h;
   const ctx=base.getContext('2d');
   ctx.drawImage(im,-x0,-y0,cv.width,cv.height);
   const src=ctx.getImageData(0,0,w,h),dst=ctx.createImageData(w,h);
   const pixels=src.data, out=dst.data;
   const map=[];
   for(let y=0;y<h;y++)for(let x=0;x<w;x++){
     const a=weights((x+x0)/scale,(y+y0)/scale);
     if(a.some(v=>Math.abs(v)>.0001))map.push(y*w+x,...a.map(v=>scale*v));
   }
   const m=new Float32Array(map);
   return function(a,b=0){
     if(!a&&!b)return;
     out.set(pixels);
     for(let i=0;i<m.length;i+=5){
       const idx=m[i],dx=-m[i+1]*a-m[i+3]*b,dy=-m[i+2]*a-m[i+4]*b;
       const u=Math.floor(dx),v=Math.floor(dy),fx=dx-u,fy=dy-v;
       const p=(idx+v*w+u)*4,q=p+w*4;
       for(let j=0;j<3;j++){
         const k=p+j,l=q+j;
         out[4*idx+j]=(1-fy)*(pixels[k]+fx*(pixels[k+4]-pixels[k]))+fy*(pixels[l]+fx*(pixels[l+4]-pixels[l]));
       }
     }
     g.putImageData(dst,x0,y0);
   }
 }
 const fade=(x,a,b,c,d)=>smooth(a,b,x)*(1-smooth(c,d,x));
 let pose;
 if(page===6)pose=skin(75,28,222,162,(x,y)=>{
   const w=fade(x,79,121,202,220)*fade(y,31,55,104,151)*smooth(146,170,x+.67*y)*(1-smooth(108,125,y)*smooth(165,194,x));
   return [...bone(x,y,163,121,.046,w,1.65),0,0];
 });
 // Riya's near hand leads the gesture. The far hand rests beside Aman's fingers.
 if(page===7)pose=skin(107,0,485,227,(x,y)=>{
   const reach=fade(x,111,155,190,204)*fade(y,150,173,195,217);
   const listen=fade(x,339,368,444,476)*fade(y,4,24,91,147);
   return [...bone(x,y,133,171,.069,reach,.9),...bone(x,y,422,84,-.053,listen,0,1.1)];
 });
 // A contact pat presses the crown softly. Nothing is lifted off the hairline.
 if(page===9)pose=skin(196,0,455,150,(x,y)=>{
   const hand=fade(x,316,368,411,434)*fade(y,40,50,65,85);
   const smile=fade(x,201,229,304,340)*fade(y,1,14,74,127);
   return [...bone(x,y,337,84,.061,hand,.14),...bone(x,y,270,84,.04,smile)];
 });
 if(page===8)pose=skin(155,0,465,230,(x,y)=>{
   const bow=fade(x,161,193,325,389)*fade(y,12,53,160,222)*(1-smooth(318,347,x)*(1-smooth(67,98,y)));
   const nod=fade(x,326,351,425,461)*fade(y,2,15,76,123);
   return [...bone(x,y,214,191,-.064,bow), ...bone(x,y,407,78,-.054,nod,0,.8)];
 });
 if(page===10)pose=skin(157,93,414,227,(x,y)=>{
   const bloom=fade(x,214,232,298,313)*fade(y,105,121,170,199)*smooth(215,228,x);
   const line=smooth(174,195,y)*(1-smooth(207,219,y));
   const left=fade(x,161,196,246,267)*line;
   const center=fade(x,277,291,309,330)*fade(y,162,188,202,215);
   const right=fade(x,308,333,378,412)*line;
   return [left*1.6-center*.85-right*1.4,1.95*left+2.45*center+1.65*right,...bone(x,y,268,199,.031,bloom)];
 });
 // Arm silhouettes traced at twice the scene's design resolution.
 const arm=page===5?new Path2D('M590 224 Q608 219 625 217 L678 213 Q685 204 694 202 Q703 201 709 192 Q717 186 717 195 Q717 200 706 208 L707 210 Q716 214 737 220 Q745 224 742 230 Q749 237 742 239 Q741 244 731 244 Q729 248 715 246 Q695 245 678 237 Q649 242 625 248 L591 253 Q586 238 590 224Z'):
 new Path2D('M401 247 Q423 245 468 242 L473 202 Q475 194 481 199 L482 190 Q485 180 491 185 Q496 175 501 188 Q508 184 508 197 L504 227 Q514 212 519 222 Q520 227 510 239 Q503 257 495 259 Q489 264 480 264 Q422 283 391 279 Q390 260 401 247Z');
 const boy=page===5;
 // The sill lies above the hand. Keep the window edge on the stationary layer.
 const cleared=new Path2D(boy?
   'M592 222L644 210L681 207L691 213L749 214L750 252L603 260L598 252L592 251Z':
   'M399 247L417 241L460 237L463 172L525 172L525 261L421 287L401 283L395 278Z');
 // Feather the texture on the stationary wall, away from the cuff and window.
 const patch=document.createElement('canvas');
 const ox=boy?585:384,oy=160;
 if(page===5||page===6){
   patch.width=240;patch.height=180;
   const brush=patch.getContext('2d');
   brush.scale(1.2,1.2);brush.translate(-ox,-oy);
   brush.fill(cleared);
   brush.filter='blur(5px)';brush.lineWidth=13;brush.stroke(cleared);
   brush.filter='none';brush.globalCompositeOperation='source-in';
   brush.drawImage(im,(boy?760:536)*1774/1220,(boy?oy+65:oy)*887/610,200*1774/1220,150*887/610,ox,oy,200,150);
 }
 function raise(angle){
   g.save();g.scale(.5,.5);
   g.save();
   g.clip(new Path2D(boy?'M591 224L622 193L682 193L690 214H778V278H613L598 252H591Z':'M401 247L433 229L449 161H555V280L419 300L395 278Z'));
   g.drawImage(patch,ox,oy,200,150);
   g.restore();
   if(boy){
     g.drawImage(im,736*1774/1220,184*887/610,38*1774/1220,30*887/610,689,184,38,30);
   }
   const x=boy?592:397,y=boy?238:264;
   g.translate(x,y);g.rotate(angle);g.translate(-x,-y);
   g.clip(arm);g.drawImage(im,0,0,1220,610);g.restore();
 }
 function bead(t,x,y){
   const u=clamp(t/1.18);if(!u||u===1)return;
   g.save();g.translate(x+4*u,y+23*u*u);g.rotate(-.2);g.globalAlpha=sin(PI*u);
   g.beginPath();g.moveTo(0,-8);g.bezierCurveTo(1,-3,9,4,2,6);g.bezierCurveTo(-5,8,-6,1,0,-8);
   g.fillStyle='#6fd6ec';g.fill();g.strokeStyle='#3389b1';g.stroke();
   g.fillStyle='white';g.beginPath();g.arc(-1,1,1.4,0,tau);g.fill();g.restore()
 }
 function talk(x,y,t,a){
   for(let j=0;j<2;j++){
     const d=5*j+sin(12*t);ink([x+d,y-5-j*3,x+d+5,y,x+d,y+5+j*3],a*.52,'#ac5841',1.4)
   }
 }
 const art={
  5(t){
   raise(-.116*ease((t-1.85)/.88));
   bead(t-.28,280,69);bead(t-.76,291,64);
  },
  6(t){
   const no=pulse(t,.45,2.35),a=sin((t-.45)*8)*no;
   pose(a);
   const lift=ease((t-.48)/.72)-.42*ease((t-2.4)/.8);
   raise(-.177*lift+.009*sin(t*6)*lift);
   ink([264,69,270,77,270,87],no*.7);
   ink([270,65,278,75,277,85],no*.47);
   talk(211,99,t,pulse(t,2.4,2.45));
   bead(t-.03,502,84);
  },
  7(t){
   const gesture=pulse(t,1.72,1.6)+.7*pulse(t,3.45,1.4);
   const nod=pulse(t,3.6,1.1)+.72*pulse(t,4.72,.95);
   pose(gesture,nod);
   talk(200,107,t,pulse(t,1.9,3.25));
  },
  8(t){
   const bow=ease((t-.22)/1.04)-.28*ease((t-3.35)/1.1);
   pose(1-bow,pulse(t,3.22,1.18));
   ink([236,64,226,70,225,82],.55*pulse(t,.16,1.2));
  },
  9(t,d){
   const praise=clamp((t-d+2.15)/1.68);
   const pat=sin(praise*tau)**2;
   pose(pat,.8*pulse(t,.22,1.4)+pulse(t,2.65,1.4));
   spark(455,87,t,d-1.45,10);spark(146,103,t,d-1.18,9);spark(444,60,t,d-.97,7);
  },
  10(t,d){
   const press=pulse(t,.14,1.14)+pulse(t,1.49,1.18);
   pose(press,sin(t*4.45)*(.55+.45*pulse(t,1.75,1.8)));
   for(const [x,y,i] of [[218,126,0],[285,110,1],[307,132,2],[245,99,3]])spark(x,y,t,d-1.72+i*.21,8+i%2*3);
  }
 };
 function paint(){
   if(!pic.isConnected && !cv.isConnected)return;
   try {
     g.drawImage(im,0,0,610,305);
     art[page](voice?.currentTime || 0,voice?.duration || 5);
     if(pic.isConnected)pic.replaceWith(cv);
     if(voice && !voice.ended && !voice.error) raf=requestAnimationFrame(paint);
   } catch(error) {
     if(cv.isConnected)cv.replaceWith(pic);
     console.warn('Showing the story picture instead',error);
   }
 }
 paint();
 return {
   play(audio){
     this.stop();
     if(!audio || !cv.isConnected)return;
     voice=audio;
     paint();
   },
   stop(){
     cancelAnimationFrame(raf);
     voice=null;
   }
 };
}

window.prepareStoryAnimation = async function(pic,page){
 if (!pic || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
 if (page>=5 && page<=10) return prepareCharacterScene(pic,page);
 if (![1,3,4].includes(page)) return;
 const [yard,aman,riya,pot,cover]=await loadArt();
 if(!pic.isConnected)return;
 const cv=document.createElement('canvas');cv.width=1600;cv.height=800;cv.className=pic.className;
 const c=cv.getContext('2d');
 if (!c) return;
 cv.setAttribute('role','img');
 cv.setAttribute('aria-label',pic.alt || ['','रिया और अमन गेंद खेल रहे हैं।','','रिया गेंद पकड़ नहीं पाई।','गमला टूट गया।'][page]);
 const bg=document.createElement('canvas');bg.width=1600;bg.height=800;
 const b=bg.getContext('2d');b.drawImage(yard,0,0,1600,800);
 // Fill the lettering area with a continuous section of the courtyard wall.
 b.save();b.translate(0,500);b.scale(1,-1);b.drawImage(yard,445,277,925,279,401,250,834,252);b.restore();
 function courtyard(){c.drawImage(bg,0,0)}
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>.5-.5*Math.cos(Math.PI*clamp(x)),tau=2*Math.PI;
function shade(x,y,w,a=.24){
 c.save();c.translate(x,y);c.scale(w,16);
 let g=c.createRadialGradient(0,0,0,0,0,1);g.addColorStop(0,'rgba(70,36,75,'+a+')');g.addColorStop(1,'rgba(70,36,75,0)');
 c.fillStyle=g;c.fillRect(-1,-1,2,2);c.restore()
}
function child(img,f,x,y,size){
 shade(x,753,196);
 c.drawImage(img,f%2*627,(f>>1)*627,627,627,x-size/2,y-size,size,size)
}
function ball(x,y,spin){
 shade(x,750,58,.12+.24*y/750);c.save();c.translate(x,y);c.rotate(spin);
 c.beginPath();c.arc(0,0,40,0,tau);c.clip();c.drawImage(cover,792,294,102,100,-42,-42,84,84);c.restore()
}
const debris=Array.from({length:64},(_,i)=>({vx:Math.sin(i*91)*310-20,vy:90+i*81%345,r:2+i%6}));
function flower(t){
 shade(182,749,120);
 if(t<=0){c.drawImage(pot,66,390,240,360);return}
 const fall=ease(t/.55);
 c.save();c.translate(186+34*fall,606+118*fall);c.rotate(-1.14*fall);
 c.drawImage(pot,0,0,1024,890,-120,-216,240,209);c.restore();
 const parts=[[[46,0],[126,0],[94,55],[60,82]],[[126,0],[201,0],[175,69],[128,49],[94,55]],[[60,82],[94,55],[119,144],[65,144]],[[94,55],[128,49],[175,69],[165,144],[119,144]]];
 parts.forEach((p,i)=>{
  const a=[.63,.72,.48,.56][i],u=clamp(t/a),x=[-55,108,-27,42][i]*u;
  c.save();c.translate(186+x,675+u*[43,53,22,25][i]-4*u*(1-u)*[60,79,16,23][i]);c.rotate([-1.1,1.65,-.48,.95][i]*u);
  c.beginPath();p.forEach(([x,y])=>c.lineTo(x-120,y-69));c.closePath();c.clip();c.drawImage(pot,-120,-285,240,360);c.restore();
 });
 debris.forEach(({vx,vy,r},i)=>{
  let dur=(vy+Math.sqrt(vy*vy+2*1700*(110+i%25)))/1700,u=Math.min(t,dur);
  c.fillStyle=['#743c21','#bb5622','#e47b32','#55301e'][i%4];
  c.beginPath();c.ellipse(185+vx*u,620-vy*u+850*u*u,r,r*.62,u*12,0,tau);c.fill()
 })
}
function draw(t){
 courtyard();
 const throwTime=t-1.35,hit=t-2.65,prep=ease((t-.62)/.29),send=ease((t-1.10)/.25);
 const reach=ease((t-1.46)/.35),miss=ease((t-2.25)/.36),back=ease((t-2.73)/.45);
 child(aman,t<.77?0:t<1.23?1:t<2.66?2:3,1190+30*prep-55*send+25*back,775+8*prep-13*send+10*back,570);
 child(riya,t<1.59?0:t<2.15?1:t<2.86?2:3,580+78*reach+72*ease((t-1.82)/.24)-70*miss-45*back,775-9*reach+10*miss,524);
 flower(hit);
 if(throwTime<0)ball(1066+290*prep-395*send,373-65*prep+2*send-89*Math.sin(Math.PI*prep)-50*Math.sin(Math.PI*send),-send*3);
 else if(hit<0){
  let u=throwTime/1.30;
  ball(961-694*u,310-670*u+1005*u*u,-3-u*13)
 }else{
  let u=clamp(hit/1.55),v=Math.min(hit,.5),h=hit<.5?4*v*(.5-v)*245:hit<.83?4*(hit-.5)*(.83-hit)*270:hit<1.03?4*(hit-.83)*(1.03-hit)*210:0;
  ball(267+220*u*(2-u),645+72*v*2-h,19*u)
 }
}

 const fx=new Audio(page===4?'assets/cover/intro.mp4':'assets/SFX/sfx_whoosh.ogg');
 fx.volume=page===4?.36:.15;
 let cue=-1, voice=null, raf=0;
 function effect(id,offset=0){
   if(id===cue)return;cue=id;fx.currentTime=offset;fx.play().catch(()=>{});
 }
 function frame(){
   if(!cv.isConnected){fx.pause();return}
   const t=voice?.currentTime || 0;
   if(page===1){
     courtyard();
     const k=Math.floor(t/1.55),p=t/1.55-k,u=clamp((p-.15)/.70);
     const x=k%2?u:1-u,catching=Math.sin(Math.PI*u);
     const stretch=18*catching;
     child(aman,0,1190-stretch,776-7*catching,570);
     child(riya,0,540+stretch,772-10*catching,540);
     flower(-1);
     ball(681+385*x,374+18*(1-x)-570*u*(1-u),8*x);
     if(p>.15 && p<.35)effect(k);
   }else if(page===3){
     const f=clamp((t-1.55)/2.05);
     draw(t<1.55?t*.87:1.3485+1.17*(1-(1-f)**1.35));
     if(t>1.22)effect(1);
   }else{
     const hit=t-1.18;
     c.save();c.scale(1.65,1.65);c.translate(87,-321);c.save();c.scale(-1,1);courtyard();c.restore();
     courtyard();flower(hit);
     if(hit<0){
       const u=clamp(t/1.18);
       ball(784-517*u,345+300*u*u,-u*12);
     }else{
       const u=clamp(hit/1.55),v=Math.min(hit,.5);
       const bounce=hit<.5?4*v*(.5-v)*245:hit<.83?4*(hit-.5)*(.83-hit)*270:hit<1.03?4*(hit-.83)*(1.03-hit)*210:0;
       ball(267+435*u*(2-u),645+144*v-bounce,22*u);
     }
     c.restore();
     if(t>.08)effect(1,1.47+t);
   }
   if (voice && !voice.ended && !voice.error) raf=requestAnimationFrame(frame);
   else fx.pause();
 }
 pic.replaceWith(cv);
 frame();
 return {
   play(audio){
     this.stop();
     if(!audio || !cv.isConnected) return;
     voice=audio;
     cue=-1;
     frame();
   },
   stop(){
     cancelAnimationFrame(raf);
     fx.pause();
     voice=null;
   }
 };
};
})();
