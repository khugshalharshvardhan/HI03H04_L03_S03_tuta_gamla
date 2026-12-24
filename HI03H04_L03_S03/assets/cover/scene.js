(async()=>{
const c=document.querySelector('canvas').getContext('2d'), start=document.querySelector('#play'), mute=document.querySelector('#mute');
const [yard,aman,riya,pot,cover]=await Promise.all(['yard','aman','riya','pot','ball'].map(async key=>{
 const i=new Image();i.src=key==='ball'?'assets/Images/title_page.webp':'assets/cover/'+key+'.png';await i.decode();return i;
}));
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
 c.drawImage(yard,0,0,1600,800);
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
let ac,gain,off=false;
mute.onclick=()=>{off=!off;mute.setAttribute('aria-pressed',off);mute.setAttribute('aria-label',off?'आवाज़ चालू करें':'आवाज़ बंद करें');if(gain)gain.gain.value=off?0:.5};
function sound(){
 const now=ac.currentTime;
 function note(at,hz,end,duration,volume,noise=false){
  let time=now+at,g=ac.createGain(),src;
  if(noise){
   let b=ac.createBuffer(1,Math.ceil(ac.sampleRate*duration),ac.sampleRate),d=b.getChannelData(0);
   for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
   src=ac.createBufferSource();src.buffer=b;let f=ac.createBiquadFilter();f.type='bandpass';f.frequency.setValueAtTime(hz,time);f.frequency.exponentialRampToValueAtTime(end,time+duration);src.connect(f);f.connect(g)
  }else{src=ac.createOscillator();src.frequency.setValueAtTime(hz,time);src.frequency.exponentialRampToValueAtTime(end,time+duration);src.connect(g)}
  g.gain.setValueAtTime(.0001,time);g.gain.linearRampToValueAtTime(volume,time+(noise&&at<2?.14:.004));g.gain.exponentialRampToValueAtTime(.0001,time+duration);
  g.connect(gain);src.start(time);src.stop(time+duration)
 }
 note(1.23,420,2200,.74,.68,true);note(1.92,1650,300,.59,.4,true);
 note(2.65,205,53,.23,.88);note(2.65,2800,580,.5,.9,true);
 for(let i=0;i<19;i++){let f=590+i*827%2700;note(2.65+.002*i*i,f,f*.91,.08+.025*(i%5),.26/(1+i*.14))}
 ;[3.15,3.48,3.68].forEach((a,i)=>note(a,235+i*46,82,.14,.43/(i+1)))
}
draw(0);start.hidden=false;
start.onclick=()=>{
 start.hidden=true;
 if(window.AudioContext){
 if(!ac){ac=new AudioContext();gain=ac.createGain();gain.connect(ac.destination)}
 gain.gain.value=off?0:.5;ac.resume();sound()
 }
 const begin=performance.now();
 function tick(now){let t=(now-begin)/1000;draw(t);if(t<5)requestAnimationFrame(tick);else{
 start.querySelector('path').setAttribute('d','M12 3a9 9 0 1 1-9 10h3a6 6 0 1 0 6-7v4L5 5l7-5Z');start.setAttribute('aria-label','फिर से देखें');start.hidden=false}}
 requestAnimationFrame(tick)
};
})();
