// Drawing in millimetres over the side view of a weapon: x towards the muzzle, y up.
let c,K,F,rnd,MIR=false;   // MIR: writing drawn mirrored in place, for the left side of the gun
const TAU=Math.PI*2,R=Math.PI/180;
function seed(n){rnd=()=>{n|=0;n=n+0x6D2B79F5|0;let t=Math.imul(n^n>>>15,1|n);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const rr=(a,b)=>a+rnd()*(b-a),pick=a=>a[Math.floor(rnd()*a.length)];
function at(x,y,rot,s,f,flipY){c.save();c.translate(x,y);c.rotate((rot||0)*R);c.scale(s||1,(flipY?-1:1)*(s||1));f();c.restore()}
// smooth curve through points
function curve(P,close){c.beginPath();const n=P.length,g=i=>close?P[(i+n)%n]:P[Math.max(0,Math.min(n-1,i))];c.moveTo(...P[0]);
 for(let i=0;i<(close?n:n-1);i++){const a=g(i-1),b=g(i),d=g(i+1),e=g(i+2);c.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}if(close)c.closePath()}
function poly(P){c.beginPath();P.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.closePath()}
function fs(fill,stroke,w){if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=w;c.stroke()}}
function circ(x,y,r,f,s,w){c.beginPath();c.arc(x,y,r,0,TAU);fs(f,s,w)}
function ell(x,y,a,b,rot,f,s,w){c.beginPath();c.ellipse(x,y,a,b,(rot||0)*R,0,TAU);fs(f,s,w)}
function lin(x0,y0,x1,y1,S){const g=c.createLinearGradient(x0,y0,x1,y1);S.forEach(([p,k])=>g.addColorStop(p,k));return g}
function rad(x,y,r0,r1,S){const g=c.createRadialGradient(x,y,r0,x,y,r1);S.forEach(([p,k])=>g.addColorStop(p,k));return g}
function rect(x0,y0,x1,y1,f){c.fillStyle=f;c.fillRect(x0,y0,x1-x0,y1-y0)}
function all(f){rect(F[0],F[2],F[1],F[3],f)}
function text(t,x,y,h,f,o={}){c.save();c.translate(x,y);c.rotate((o.rot||0)*R);c.scale((o.wide||1)*(o.mirror?-1:1),-1);c.font=`${o.style||'900'} ${h}px ${o.font||'"Arial Black",Impact,sans-serif'}`;c.textAlign=o.align||'left';c.textBaseline=o.base||'alphabetic';if(o.space)c.letterSpacing=o.space+'px';if(MIR){const w=c.measureText(t).width,m=c.textAlign=='center'?0:c.textAlign=='right'?-w/2:w/2;c.translate(m,0);c.scale(-1,1);c.translate(-m,0)}
 if(o.stroke){c.strokeStyle=o.stroke;c.lineWidth=o.sw||h*.1;c.lineJoin='round';c.strokeText(t,0,0)}if(f){c.fillStyle=f;c.fillText(t,0,0)}c.restore()}
// a stroke that swells and tapers: points, width function of t
function brush(P,w,f,edge,ew){const Q=[];for(let i=0;i<P.length-1;i++){const g=j=>P[Math.max(0,Math.min(P.length-1,j))],a=g(i-1),b=g(i),d=g(i+1),e=g(i+2);for(let s=0;s<12;s++){const t=s/12,t2=t*t,t3=t2*t;Q.push([0,1].map(k=>.5*(2*b[k]+(d[k]-a[k])*t+(2*a[k]-5*b[k]+4*d[k]-e[k])*t2+(3*b[k]-a[k]-3*d[k]+e[k])*t3)))}}Q.push(P[P.length-1]);
 const L=[],M=[];Q.forEach((p,i)=>{const a=Q[Math.max(0,i-1)],b=Q[Math.min(Q.length-1,i+1)],d=Math.hypot(b[0]-a[0],b[1]-a[1])||1,q=(typeof w=='function'?w(i/(Q.length-1)):w)/2;L.push([p[0]-(b[1]-a[1])/d*q,p[1]+(b[0]-a[0])/d*q]);M.push([p[0]+(b[1]-a[1])/d*q,p[1]-(b[0]-a[0])/d*q])});
 poly(L.concat(M.reverse()));fs(f,edge,ew);return Q}
const taper=(w,a=.15)=>t=>w*Math.min(1,t/a)*Math.pow(1-t,.6)+.05;
// acanthus scroll: a spiral with leaves
function scroll(x,y,r,rot,dir,o){const n=26,P=[];for(let i=0;i<=n;i++){const t=i/n,a=(rot+dir*t*(o.turns||1.35)*360)*R,q=r*Math.pow(1-t,.85)+r*.04;P.push([x+Math.cos(a)*q,y+Math.sin(a)*q])}
 for(let i=2;i<n-7;i+=3){const p=P[i],a=Math.atan2(P[i+1][1]-p[1],P[i+1][0]-p[0])/R,s=r*(.62-.4*i/n);at(p[0],p[1],a-dir*42,1,()=>{c.scale(1,dir);curve([[0,0],[s*.35,-s*.32],[s,-s*.12],[s*1.12,s*.12],[s*.7,s*.04],[s*.35,s*.14]],true);fs(o.leaf||o.fill,o.ink,o.iw||.25)})}
 brush(P,t=>r*(.17-.11*t)*(o.w||1),o.fill,o.ink,o.iw||.25);circ(P[n][0],P[n][1],r*.13,o.fill,o.ink,o.iw||.25)}
function petal(l,w,tip=0){c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-w*1.1,l*.25,-w,l*.95,-tip,l);c.bezierCurveTo(0,l*.9,0,l*.9,tip,l);c.bezierCurveTo(w,l*.95,w*1.1,l*.25,0,0);c.closePath()}
// layered bloom; cols from the outside in
function bloom(x,y,r,o){at(x,y,o.rot||0,1,()=>{const L=o.layers||3,n=o.n||7;for(let k=0;k<L;k++){const q=r*(1-k/L*.75);for(let i=0;i<n;i++){c.save();c.rotate((i+k*.5)*TAU/n+rr(-.06,.06));petal(q,q*(o.fat||.36),q*.1);const g=c.createLinearGradient(0,0,0,q);g.addColorStop(0,o.deep);g.addColorStop(.55,o.cols[k%o.cols.length]);g.addColorStop(1,o.tip||o.cols[k%o.cols.length]);fs(g,o.ink,o.iw||.3);if(o.vein)for(const d of[-.4,0,.4]){c.beginPath();c.moveTo(0,q*.25);c.quadraticCurveTo(d*q*.3,q*.5,d*q*.45,q*.8);c.strokeStyle=o.vein;c.lineWidth=(o.iw||.3)*.7;c.stroke()}c.restore()}}
 for(let i=0;i<14;i++){const a=rr(0,TAU),q=rr(0,r*.14);circ(Math.cos(a)*q,Math.sin(a)*q,r*.035,o.heart||o.ink)}})}
function leaf(x,y,l,w,rot,f,ink,iw=.25){at(x,y,rot,1,()=>{c.beginPath();c.moveTo(0,0);c.bezierCurveTo(l*.3,w,l*.7,w*.8,l,0);c.bezierCurveTo(l*.7,-w*.8,l*.3,-w,0,0);c.closePath();fs(f,ink,iw);c.beginPath();c.moveTo(0,0);c.lineTo(l*.9,0);for(let i=1;i<5;i++){c.moveTo(l*i*.18,0);c.lineTo(l*(i*.18+.14),w*.5);c.moveTo(l*i*.18,0);c.lineTo(l*(i*.18+.14),-w*.5)}c.strokeStyle=ink;c.lineWidth=iw*.7;c.stroke()})}
const GOLD=(x0,y0,x1,y1)=>lin(x0,y0,x1,y1,[[0,'#7a4a12'],[.2,'#d9a23a'],[.42,'#fff0b0'],[.55,'#e0a83c'],[.8,'#a8691c'],[1,'#f2cf74']]);
function trefoil(x,y,r,f,rot=0){at(x,y,rot,1,()=>{for(let i=0;i<3;i++){c.beginPath();c.arc(0,0,r,(i*120+60)*R,(i*120+120)*R);c.arc(0,0,r*.3,(i*120+120)*R,(i*120+60)*R,true);c.closePath();fs(f)}circ(0,0,r*.2,f)})}
function hex(x,y,r,f,s,w){c.beginPath();for(let i=0;i<6;i++)c.lineTo(x+r*Math.cos(i*60*R),y+r*Math.sin(i*60*R));c.closePath();fs(f,s,w)}
function dots(x0,y0,x1,y1,step,size,f){c.fillStyle=f;let row=0;for(let y=y0;y<y1;y+=step*.866,row++)for(let x=x0+(row%2)*step/2;x<x1;x+=step){const q=typeof size=='function'?size(x,y):size;if(q>0){c.beginPath();c.arc(x,y,q,0,TAU);c.fill()}}}
function glow(col,blur,f){c.save();c.shadowColor=col;c.shadowBlur=blur*K;f();c.restore()}
const ART={};
function go(key,frame,k){MIR=key.endsWith('@L');F=frame;K=k;const v=document.getElementById('v');v.width=Math.round((F[1]-F[0])*K);v.height=Math.round((F[3]-F[2])*K);c=v.getContext('2d');c.setTransform(K,0,0,-K,-F[0]*K,F[3]*K);c.lineJoin='round';c.lineCap='round';key=key.split('@')[0];seed(key.length*977+key.charCodeAt(4));ART[key.split('@')[0]]()}
