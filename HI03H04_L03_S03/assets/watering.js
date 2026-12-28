// Optional enhancement. The regular story picture stays in place until the artwork loads.
// Like the other story pages (story-animation.js), it stands still until the sentence is read and then moves
// with the voice: resolves to {play(audio), stop()}; play() runs the scene on audio.currentTime.
window.animateWatering = function (picture) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches ||
      new URLSearchParams(location.search).get('watering') === 'off') return Promise.resolve();
  return new Promise((resolve, reject) => {
  const art = new Image();
  art.onerror = reject;
  art.onload = () => {
    if (!picture.isConnected) return resolve();
    const canvas = document.createElement('canvas');
    canvas.width = 1774;
    canvas.height = 887;
    canvas.className = picture.className;
    canvas.setAttribute('role','img');
    canvas.setAttribute('aria-label','दादाजी गमले में फूलों को पानी दे रहे हैं।');
    const c = canvas.getContext('2d');
    if (!c) return;
    c.scale(2,2);
    const sin = Math.sin;
    // Angles in radians. Rotate around the grip, and around each stem separately.
    const tilt = t => .083 * sin(2.25*t) + .018 * sin(4.5*t);
    function turn(path,x,y,a) {
      c.save();
      c.translate(x,y); c.rotate(a); c.translate(-x,-y);
      c.clip(path);
      const b = path.bounds;
      c.drawImage(art, ...b.map(v=>2*v), ...b);
      c.restore();
    }
    function layer(shape,...bounds) {
      const p = new Path2D(shape);
      p.bounds = bounds;
      return p;
    }
    const can = layer('M311 164 L371 167 L380 149 L396 119 L454 118 L465 139 L460 170 L488 182 L505 225 L505 258 L320 260Z',309,116,200,148);
    const flowers = [[196,234,221,265],[233,204,233,251],[270,238,252,273]].map(([x,y,px,py])=>{
      const p = new Path2D();
      p.ellipse(x,y,29.5,24,0,0,Math.PI*2);
      p.bounds=[x-31,y-26,62,52];
      return {p,px,py};
    });
    function drop(x,y,angle,r) {
      c.save(); c.translate(x,y); c.rotate(angle);
      c.beginPath(); c.ellipse(0,0,r*2.35,r,0,0,Math.PI*2);
      c.fillStyle='#5fc9f3dc'; c.fill();
      c.lineWidth=.9; c.strokeStyle='#238cc8'; c.stroke();
      c.fillStyle='#e5fbff'; c.fillRect(-r,-r*.55,r*1.4,r*.52);
      c.restore();
    }
    function rain(t) {
      for (let j=0;j<5;j++) {
        const flight=.41+.042*j;
        for (let k=0;k<8;k++) {
          // Each droplet keeps its launch velocity even while the spout moves.
          const age=((t+10+k*flight/8+j*.057)%flight);
          const a=tilt(t-age), dx=-139, dy=17+j*5;
          const x=474+dx*Math.cos(a)-dy*sin(a);
          const y=183+dx*sin(a)+dy*Math.cos(a);
          const vx=-185+24*j+340*a, vy=-66+22*j-125*a;
          const X=x+vx*age,Y=y+vy*age+352*age*age;
          if(Y<326 && !(X<286 && Y>242) && !(X<298 && Y>268))
            drop(X,Y,Math.atan2(vy+704*age,vx),1.65+.32*sin(k*24+j));
        }
      }
      for(let i=0;i<6;i++){
        const u=(t*2.6+i/6)%1;
        drop(289+u*(i%2?18:-14),267-43*u*(1-u),u*3,1.45*(1-u));
      }
    }
    let voice=null, raf=0;
    function frame() {
      if (!canvas.isConnected) return;
      const t=voice?.currentTime || 0;
      c.drawImage(art,0,0,887,443.5);
      turn(can,474,183,tilt(t));
      flowers.forEach(({p,px,py},i)=>{
        const beat=t*7-i*1.3;
        turn(p,px,py,(.048+.011*i)*sin(beat)*(.65+.35*sin(t*2.25-1)));
      });
      rain(t);
      if (voice && !voice.ended && !voice.error) raf=requestAnimationFrame(frame);
    }
    picture.replaceWith(canvas);
    frame();
    resolve({
      play(audio){ this.stop(); if(!audio || !canvas.isConnected) return; voice=audio; frame(); },
      stop(){ cancelAnimationFrame(raf); voice=null; }
    });
  };
  art.src='assets/Images/watering-dry.webp';
  });
};
