// ---- oni on lacquer
function cloud(x,y,s,f,k){at(x,y,0,s,()=>{const B=[[-26,0,9],[-14,6,11],[2,9,13],[17,4,10],[29,0,8]];c.beginPath();for(const[a,b,r]of B){c.moveTo(a+r,b);c.arc(a,b,r,0,TAU)}c.rect(-34,-6,71,8);fs(f);for(const[a,b,r]of B){for(const q of[1,.66,.34]){c.beginPath();c.arc(a,b,r*q,-.3,Math.PI+.4);c.strokeStyle=k;c.lineWidth=.7;c.stroke()}}brush([[-52,-5],[-20,-7],[20,-7],[58,-4]],t=>5*Math.sin(Math.PI*t)+.3,f,k,.5)})}
function oni(x,y,s,red='#d3201a',lo='#7c0a10'){at(x,y,0,s,()=>{const k='#120304',G=GOLD(-20,-20,20,40);
 // mane
 for(const d of[-1,1])for(let i=0;i<13;i++){const a=(62-i*13)*R;brush([[d*Math.cos(a)*19,Math.sin(a)*22],[d*(Math.cos(a)*33+3),Math.sin(a)*32+4],[d*(Math.cos(a)*(44+i%3*5)+2),Math.sin(a)*38+(i%2?9:-3)]],t=>8.5*(1-t)+.3,i%2?'#f4ead6':'#cfc1a6',k,.6)}
 // horns
 for(const d of[-1,1]){brush([[d*10,19],[d*16,33],[d*14,45],[d*7,56]],t=>10.5*(1-t*.96),G,k,.9);for(let i=1;i<5;i++){const q=i*.17;c.beginPath();c.moveTo(d*(10+i*1.9-3.6+q),21+i*5.6);c.lineTo(d*(10+i*1.5+3.2-q*3),23+i*5.2);c.strokeStyle='rgba(60,20,0,.75)';c.lineWidth=.7;c.stroke()}}
 curve([[0,27],[13,25],[23,14],[25,0],[21,-14],[14,-26],[0,-32],[-14,-26],[-21,-14],[-25,0],[-23,14],[-13,25]],true);fs(rad(0,8,3,36,[[0,'#ff4a30'],[.5,red],[1,lo]]),k,1.3);
 for(const d of[-1,1]){// cheek, brow, eye
  curve([[d*8,-6],[d*18,-3],[d*21,-11],[d*14,-16],[d*8,-12]],true);fs('rgba(255,120,80,.35)');
  brush([[d*4,8],[d*10,15],[d*19,16],[d*25,10]],t=>8*Math.sin(Math.PI*(t*.8+.16)),'#1a0507',k,.5);brush([[d*3,14],[d*8,21],[d*17,22]],t=>2.2*Math.sin(Math.PI*t)+.3,'#6d0a0c',null);
  curve([[d*4,2],[d*11,9],[d*20,7],[d*15,0],[d*9,-1]],true);fs('#fff1b8',k,.9);circ(d*11.5,4,3.3,'#e8a312',k,.5);circ(d*11.5,4,1.5,'#0a0202');
  brush([[d*5,-3],[d*13,-5],[d*20,0]],t=>1.6*Math.sin(Math.PI*t)+.2,'#5a060a',null);
  ell(d*25,4,3.2,7,d*8,red,k,.8)}
 curve([[0,7],[4,0],[8,-6],[5,-10],[0,-9],[-5,-10],[-8,-6],[-4,0]],true);fs(lin(0,8,0,-10,[[0,'#ff5a38'],[1,'#96101a']]),k,.8);for(const d of[-1,1])ell(d*3.6,-7.4,1.8,1.2,0,'#1a0204');
 // mouth
 curve([[-17,-12],[-8,-13],[0,-12],[8,-13],[17,-12],[15,-22],[7,-26],[0,-27],[-7,-26],[-15,-22]],true);fs('#1a0204',G,2);
 for(let i=-4;i<=4;i++){if(Math.abs(i)==3)continue;rect(i*3.3-1.5,-16.2,i*3.3+1.5,-13.2,'#fbeecb');rect(i*3-1.4,-25,i*3+1.4,-22,'#fbeecb')}
 for(const d of[-1,1]){poly([[d*8,-13],[d*13,-13],[d*10.6,-22]]);fs('#fff6dc',k,.5);poly([[d*9,-25],[d*14,-23],[d*13.5,-10]]);fs('#fff6dc',k,.5)}
 ell(0,20,3.4,4.4,0,G,k,.6);circ(0,20,1.5,red);
 for(const[a,b]of[[-7,27],[0,29],[7,27]])brush([[a,b-3],[a*1.3,b+4],[a*1.1,b+9]],t=>4*(1-t)+.2,'#1a0507',null)})}
ART.SR_Oni=()=>{const k='#2a0506',G=GOLD(0,0,60,40);
 for(const[x,y,s]of[[318,66,.62],[430,46,.8],[522,70,.6],[372,36,.42],[232,48,.62],[20,18,.7],[-20,46,.55],[-244,42,.62],[-190,-44,.7],[-90,40,.5],[-268,-60,.55]])cloud(x,y,s,lin(0,-8,0,20,[[0,'#9a6416'],[.5,'#e8b64c'],[1,'#fff0ae']]),k);
 oni(150,-6,.98);oni(478,52,.42,'#23252c','#08090c');oni(296,50,.40);oni(-258,-10,.62,'#23252c','#08090c');
 for(let i=0;i<70;i++){const x=rr(-290,560),y=rr(-90,80),a=rr(0,360),s=rr(.6,1.25);at(x,y,a,s,()=>{for(let j=0;j<5;j++){c.save();c.rotate(j*72*R);petal(3.6,1.7,-.5);fs('#ffc9cf','#7a2030',.2);c.restore()}circ(0,0,.8,'#d9405a')})}};
// ---- neon district
ART.SR_NeonDistrict=()=>{const B=(col,win,y0,h0,h1,w0,w1,p)=>{for(let x=-330;x<890;){const w=rr(w0,w1),h=rr(h0,h1);rect(x,-120,x+w,y0+h,col);if(rnd()<.4)rect(x+w*.4,y0+h,x+w*.4+.8,y0+h+rr(4,12),col);if(rnd()<.35)rect(x+w*.2,y0+h,x+w*.8,y0+h+3,col);for(let a=x+2;a<x+w-2.5;a+=3.4)for(let b=-112;b<y0+h-3;b+=4.2)if(rnd()<p)rect(a,b,a+1.9,b+2.2,pick(win));x+=w+rr(0,3)}};
 B('#1d1550',['rgba(160,120,255,.5)','rgba(255,120,220,.4)'],20,18,52,16,34,.25);B('#120c36',['#5e58d8','#c04cc0','#3a6cc8'],-4,20,52,18,40,.32);B('#080616',['#ffcf6a','#ff8fd0','#6ae6ff'],-34,16,46,22,46,.26)};
const SIGNS=[[122,16,16,38,'#ff2f8e',['ZONE']],[179,-30,16,44,'#22e6ff',['BAR']],[124,-28,15,38,'#ffd23a',['RAMEN']],[-10,30,0,0,'#22e6ff',['NIGHT']],[166,34,0,0,'#22e6ff',['MARKET']],[288,35,0,0,'#22e6ff',['HOTEL']],[352,35,0,0,'#ff2f8e',['SECTOR 7']],[425,35,0,0,'#b45cff',['CLUB']],[492,35,0,0,'#ffd23a',['OPEN 24H']],[-250,-34,15,62,'#ff2f8e',['KARAOKE']],[-206,30,0,0,'#22e6ff',['ARCADE']],[-130,30,0,0,'#ffd23a',['NOODLES']]];
ART.SR_NeonGlow=()=>{for(const[x,y,w,h,col,[t]]of SIGNS){const n='"Bahnschrift","Segoe UI",sans-serif';if(w){glow(col,5,()=>{c.beginPath();c.roundRect(x-w/2,y-h/2,w,h,2.5);fs('rgba(10,4,26,.9)',col,1.6)});const q=(h-5)/t.length;for(let i=0;i<t.length;i++)glow(col,3,()=>text(t[i],x,y+h/2-2.5-q*(i+.5),Math.min(q*1.05,w*.9),'#fff',{font:n,align:'center',base:'middle',stroke:col,sw:1.1}))}else glow(col,4,()=>text(t,x,y,11,'#fff',{font:n,align:'center',base:'middle',stroke:col,sw:1.4,space:.6}))}
 for(const[x,y,s,col]of[[216,24,.95,'#ff2f8e'],[30,18,.8,'#b45cff']])glow(col,5,()=>at(x,y,0,s,()=>{for(const[a,b,r]of[[0,0,13]]){circ(a,b,r,null,col,1.5);circ(a,b,r*.75,null,'#fff',.5)}curve([[-8,-2],[-3,5],[4,5],[9,0],[4,-5],[-3,-5]],true);fs(null,'#fff',1.2);poly([[-8,0],[-13,4],[-13,-5]]);fs(null,'#fff',1.2);circ(4.6,1.4,.9,'#fff')}));
 for(let i=0;i<150;i++){const x=rr(-300,560),y=rr(-90,80);c.beginPath();c.moveTo(x,y);c.lineTo(x-1.4,y-rr(4,9));c.strokeStyle='rgba(150,220,255,.5)';c.lineWidth=.3;c.stroke()}};
// ---- heat camera
function man(x,y,s,d,p){at(x,y,0,s,()=>{c.scale(d,1);const w='#fff',L=(P,a,b)=>brush(P,t=>a+(b-a)*t,w,null);L([[0,34],[1,16]],12,9);L([[1,17],[p?9:4,7],[p?5:3,-6]],7,4);L([[0,17],[p?-7:-3,6],[p?-16:-4,-5]],7,4);L([[1,31],[9,25],[20,30]],5,3.5);L([[-1,31],[5,23],[14,28]],5,3.5);circ(2,42,5.2,w);c.beginPath();c.moveTo(8,30);c.lineTo(34,33);c.strokeStyle='rgba(255,255,255,.55)';c.lineWidth=2.4;c.stroke()})}
function hound(x,y,s,d){at(x,y,0,s,()=>{c.scale(d,1);const w='#fff',L=(P,a,b)=>brush(P,t=>a+(b-a)*t,w,null);L([[-20,14],[0,15],[17,17]],13,14);L([[16,18],[26,24],[38,20]],11,4);poly([[24,27],[27,34],[30,26]]);fs(w);L([[-20,12],[-26,3],[-20,-8]],8,3);L([[-14,11],[-14,1],[-8,-8]],7,3);L([[14,12],[20,2],[28,-4]],7,3);L([[9,12],[8,2],[13,-8]],6,3);L([[-24,17],[-34,22],[-42,18]],4,1)})}
ART.SR_ThermalHeat=()=>{c.filter='blur(5px)';man(330,34,.86,1,1);man(424,34,.8,-1,0);man(498,33,.84,-1,1);man(384,38,.5,1,0);hound(82,14,1.05,1);man(196,2,1.0,-1,1);man(146,-52,1.1,1,0);hound(-196,34,.62,-1);hound(-170,-66,.7,1);man(-262,-42,1.1,1,1);c.filter='none'};
ART.SR_Thermal=()=>{const w='#f4fff6',f={font:'Consolas,monospace',style:'700'},bx=(x,y,a,b,t)=>{c.strokeStyle=w;c.lineWidth=.9;for(const i of[-1,1])for(const j of[-1,1]){c.beginPath();c.moveTo(x+i*a,y+j*b-j*b*.45);c.lineTo(x+i*a,y+j*b);c.lineTo(x+i*a-i*a*.45,y+j*b);c.stroke()}text(t,x-a+2,y-b+1.5,5,w,f)};
 bx(334,50,19,24,'T1 36.8C');bx(420,50,17,22,'T2');bx(492,50,20,24,'T3 37.1C');bx(90,30,46,24,'K9');bx(-262,-14,24,38,'');
 const X=(x,y,r)=>{for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){c.beginPath();c.moveTo(x+a*r*.3,y+b*r*.3);c.lineTo(x+a*r,y+b*r);c.strokeStyle=w;c.lineWidth=.8;c.stroke()}circ(x,y,r*.72,null,w,.6);circ(x,y,.8,w)};X(150,-20,24);X(334,58,9);
 text('REC',232,40,6,w,f);circ(228,42,1.6,'#ff3a2a');text('RNG 412m',212,30,5.4,w,f);text('WHT HOT',212,22,5.4,w,f);text('-41C',-66,42,6,w,f);for(let i=0;i<=20;i++)rect(270+i*13,29,270.6+i*13,i%5?31:33.5,w)};
// ---- blueprint
ART.SR_Blueprint=()=>{const w='#eaf4ff',f={font:'"Bahnschrift","Segoe UI",sans-serif',style:'400'},l=(a,b,d,e,q=.6)=>{c.beginPath();c.moveTo(a,b);c.lineTo(d,e);c.strokeStyle=w;c.lineWidth=q;c.stroke()},dim=(a,b,y,t)=>{l(a,y,b,y,.45);for(const[x,d]of[[a,1],[b,-1]]){poly([[x,y],[x+d*4,y+1.2],[x+d*4,y-1.2]]);fs(w);l(x,y-4,x,y+4,.4)}rect((a+b)/2-t.length*1.75,y-2.6,(a+b)/2+t.length*1.75,y+3,'#1c4f9c');text(t,(a+b)/2,y-1.9,5.4,w,{...f,align:'center'})},ctr=(x,y,r)=>{c.setLineDash([5,1.5,1,1.5]);l(x-r,y,x+r,y,.35);l(x,y-r,x,y+r,.35);c.setLineDash([])};
 // gear with its measures on the magazine well
 const gear=(x,y,r,n)=>{const P=[];for(let i=0;i<n*4;i++){const a=i/(n*4)*TAU,q=[0,1].includes(i%4)?r:r*.84;P.push([x+Math.cos(a)*q,y+Math.sin(a)*q])}poly(P);fs(null,w,.8);for(const q of[.66,.3,.22])circ(x,y,r*q,null,w,.55);for(let i=0;i<6;i++)circ(x+Math.cos(i*60*R)*r*.48,y+Math.sin(i*60*R)*r*.48,r*.09,null,w,.5);ctr(x,y,r*1.15)};
 gear(150,-24,29,18);gear(66,26,17,14);gear(-258,-22,28,18);
 // cartridge cut open
 at(310,53,0,1,()=>{poly([[0,-9],[2,-9],[2,-7],[4,-7],[4,-8.6],[52,-8],[60,-5.4],[70,-5.2],[70,5.2],[60,5.4],[52,8],[4,8.6],[4,7],[2,7],[2,9],[0,9]]);fs(null,w,.8);curve([[70,-5],[84,-4.4],[98,-1.4],[102,0],[98,1.4],[84,4.4],[70,5]]);fs(null,w,.8);for(let x=8;x<58;x+=2.6)l(x,-7,x+4,-1.5,.3);c.setLineDash([5,1.5,1,1.5]);l(-6,0,110,0,.35);c.setLineDash([])});
 dim(310,412,37,'99.7');
 // telescope
 at(436,54,0,1,()=>{poly([[0,-11],[22,-11],[32,-6],[72,-6],[80,-8],[100,-8],[100,8],[80,8],[72,6],[32,6],[22,11],[0,11]]);fs(null,w,.8);for(const x of[4,27,66,94])ell(x,0,2.2,x<10?9:x<30?6:5,0,null,w,.5);l(4,8,66,-3,.3);l(4,-8,66,3,.3);l(66,3,94,0,.3);l(66,-3,94,0,.3)});
 dim(436,536,37,'34 MM TUBE');dim(-30,260,46,'SECTION A - A');dim(-272,-62,41,'LENGTH OF PULL');
 for(let i=0;i<7;i++){const x=110+i*11;circ(x+92,16,3.2,null,w,.5);ctr(x+92,16,4.6)}
 text('SR-338',-4,32,9,w,{...f,style:'700'});text('SCALE 1:2',-4,22,4.6,w,f);text('REV C',206,34,7,w,{...f,style:'700'});text('NOT FOR EXPORT',206,26,4.4,w,f);
 c.setLineDash([3,2]);circ(150,-24,40,null,w,.5);circ(66,26,24,null,w,.4);c.setLineDash([]);
 c.beginPath();c.arc(-160,-70,46,.3,2.4);c.strokeStyle=w;c.lineWidth=.5;c.stroke();text('R46',-166,-36,5,w,f)};
