function koi(x,y,s,rot,cols,d=1){at(x,y,rot,s,()=>{c.scale(1,d);const k='#241008';
 for(const[a,q]of[[-1,1],[1,1]])curve([[14,a*7],[8,a*19],[-2,a*24],[2,a*13],[4,a*7]],true),fs(lin(0,0,0,a*24,[[0,cols[1]],[1,'rgba(255,245,230,.85)']]),k,.6);
 curve([[-40,0],[-58,14],[-76,17],[-64,3],[-78,-13],[-58,-10]],true);fs(lin(-40,0,-76,0,[[0,cols[1]],[1,'rgba(255,245,230,.8)']]),k,.7);for(let i=-3;i<4;i++){c.beginPath();c.moveTo(-46,i*.7);c.lineTo(-68,i*3.4);c.strokeStyle='rgba(60,20,10,.45)';c.lineWidth=.5;c.stroke()}
 const body=()=>curve([[40,0],[34,7],[18,11.5],[-6,10],[-30,5],[-46,1.6],[-46,-1.6],[-30,-5],[-6,-10],[18,-11.5],[34,-7]],true);body();fs(cols[0],k,1);c.save();body();c.clip();
 for(const[a,b,r,q]of[[24,3,13,9],[-4,-4,12,8],[-28,2,9,5]])curve([[a+r,b],[a+r*.4,b+q],[a-r*.5,b+q*.8],[a-r,b-q*.2],[a-r*.3,b-q],[a+r*.6,b-q*.7]],true),fs(cols[1]);if(cols[2])for(const[a,b]of[[8,7],[-16,-5],[30,-6]])ell(a,b,5,3,20,cols[2]);
 c.strokeStyle='rgba(60,20,10,.35)';c.lineWidth=.4;for(let i=-9;i<4;i++)for(let j=-3;j<4;j++){c.beginPath();c.arc(i*4+(j%2)*2+2,j*3.6,2.6,-1.2,1.2);c.stroke()}ell(4,7,26,3,-2,'rgba(255,255,255,.3)');c.restore();
 for(const a of[-1,1])circ(33,a*4.6,1.7,'#120806'),circ(33.6,a*4.6+.5,.6,'#fff'),brush([[39,a*2],[45,a*5],[47,a*9]],t=>1.2*(1-t)+.2,cols[1],k,.2);curve([[-16,0],[-2,3],[12,0],[-2,-1]],true);fs('rgba(255,250,240,.9)',k,.5)})}
function lily(x,y,r,rot,fl){at(x,y,rot,1,()=>{c.beginPath();c.moveTo(0,0);c.arc(0,0,r,.25,TAU-.2);c.closePath();fs(rad(0,0,0,r,[[0,'#8ccf5a'],[.7,'#3f9a4d'],[1,'#1f6a44']]),'#0c3a2c',.7);for(let i=1;i<10;i++){const a=.25+i*.6;c.beginPath();c.moveTo(0,0);c.lineTo(Math.cos(a)*r*.9,Math.sin(a)*r*.9);c.strokeStyle='rgba(220,255,190,.45)';c.lineWidth=.45;c.stroke()}});if(fl)bloom(x+r*.2,y+r*.2,r*.72,{cols:['#ff9ec4','#ffc6dc','#ffe7f0'],deep:'#e0407f',tip:'#fff',ink:'#7a1a44',iw:.35,n:8,heart:'#ffd23f'})}
ART.BR_KoiPond=()=>{
 lily(-275,8,17,20);lily(-215,-52,18,200,1);lily(-150,14,13,90,1);lily(-30,6,12,40);lily(60,14,13,250,1);lily(250,26,12,60,1);lily(360,24,11,120);lily(500,34,11,20,1);lily(150,-24,13,140);lily(-300,-80,18,60);
 koi(-232,-14,1.02,14,['#fff6ea','#f0521c','#1b1412']);koi(-110,2,.72,186,['#ffb52e','#ff7a12',null],-1);koi(8,10,.62,6,['#fbf2ea','#d81f26','#1b1412']);koi(152,14,.72,8,['#f7a11c','#e8480f',null]);koi(306,28,.58,190,['#fff6ea','#e8360f','#15110f'],-1);koi(436,32,.56,8,['#ffc23f','#ff8412',null]);
 for(let i=0;i<34;i++){const x=rr(-300,540),y=(x<-60?rr(-60,25):rr(0,45));at(x,y,rr(0,360),1,()=>{petal(5,2.6,.6);fs('#ffc0d6','#a03a64',.25)})}};
ART.BR_KoiRipples=()=>{for(const[x,y,q]of[[-190,-40,34],[-80,10,24],[90,20,26],[210,22,28],[390,34,26],[-280,-30,30],[520,40,20],[150,50,24]])for(let i=1;i<5;i++)circ(x,y,q*i/4,null,'#fff',.7)};
function pine(x,y,h,f){c.beginPath();c.moveTo(x,y+h);for(let i=1;i<=6;i++){const w=h*.052*i*rr(.85,1.15);c.lineTo(x+w,y+h*(1-i/6.4));c.lineTo(x+w*.45,y+h*(1-i/6.4)+h*.02)}c.lineTo(x+h*.03,y);c.lineTo(x-h*.03,y);for(let i=6;i>=1;i--){const w=h*.052*i*rr(.85,1.15);c.lineTo(x-w*.45,y+h*(1-i/6.4)+h*.02);c.lineTo(x-w,y+h*(1-i/6.4))}c.closePath();fs(f)}
ART.BR_Aurora=()=>{ // the lower edge of the stock drops towards the butt, the forest follows it
 const low=x=>x<-60?-98+(x+306)*.31:x<200?-20+(x+60)*.045:-8+(x-200)*.075,hi=x=>x<-60?130:x<200?64:60;
 for(let i=0;i<9;i++){const x=-320+i*120;poly([[x,low(x)-10],[x+45,low(x+45)+rr(26,40)*(x<-60?1.3:.7)],[x+70,low(x+70)+16],[x+100,low(x+100)+rr(22,34)*(x<-60?1.2:.6)],[x+150,low(x+150)-10]]);fs('#123a55')}
 for(let i=0;i<120;i++){const x=rr(-312,560);pine(x,low(x)-6,rr(20,34)*(x<-120?1.35:.72),'#0a2438')}for(let i=0;i<150;i++){const x=rr(-312,560);pine(x,low(x)-9,rr(14,26)*(x<-120?1.35:.72),'#04101c')}
 // a small hut with light, a deer
 at(-196,low(-196)+8,14,1,()=>{rect(-9,0,9,9,'#120c0a');poly([[-12,8],[0,18],[12,8]]);fs('#e6eef5');rect(-3,2,1,6,'#ffc34d')})};
ART.BR_AuroraStars=()=>{for(let i=0;i<520;i++)circ(rr(F[0],F[1]),rr(F[2],F[3]),Math.pow(rnd(),4)*1.1+.22,'#fff');rect(-199,low2(-196)+10,-195,low2(-196)+14,'#fff');function low2(x){return -98+(x+306)*.31}};
ART.BR_Wyrmgold=()=>{const k='#1c1206',f=lin(0,70,0,-100,[[0,'#ffe08a'],[.45,'#e79a2c'],[1,'#9c3d14']]),belly='#ffedc0';
 const dragon=(P,w)=>{const Q=brush(P,t=>w*(.35+.75*Math.sin(Math.PI*Math.min(1,t*1.15+.05)))*(t>.8?(1-t)/.2*.9+.1:1),f,k,1.3);
  for(let i=2;i<Q.length-2;i++){const t=i/Q.length,q=w*(.35+.75*Math.sin(Math.PI*Math.min(1,t*1.15+.05)))*(t>.8?(1-t)/.2*.9+.1:1),a=Q[i-1],b=Q[i+1],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,n=[-(b[1]-a[1])/l,(b[0]-a[0])/l],an=Math.atan2(b[1]-a[1],b[0]-a[0]);
   for(let j=-1;j<3;j++){c.beginPath();c.arc(Q[i][0]+n[0]*q*(j*.17-.02),Q[i][1]+n[1]*q*(j*.17-.02),q*.13,an-1.9,an+1.9);c.strokeStyle='rgba(70,24,4,.65)';c.lineWidth=.55;c.stroke()}
   if(i%2==0){c.beginPath();c.moveTo(Q[i][0]-n[0]*q*.5,Q[i][1]-n[1]*q*.5);c.lineTo(Q[i][0]-n[0]*q*.24,Q[i][1]-n[1]*q*.24);c.strokeStyle=belly;c.lineWidth=2.2;c.stroke()}
   if(i%3==0&&q>4){const u=[Math.cos(an),Math.sin(an)];poly([[Q[i][0]+n[0]*q*.46-u[0]*q*.16,Q[i][1]+n[1]*q*.46-u[1]*q*.16],[Q[i][0]+n[0]*q*.86+u[0]*q*-.2,Q[i][1]+n[1]*q*.86+u[1]*q*-.2],[Q[i][0]+n[0]*q*.46+u[0]*q*.16,Q[i][1]+n[1]*q*.46+u[1]*q*.16]]);fs('#c23c14',k,.5)}}return Q};
 // wing
 const wing=(x,y,s,d)=>at(x,y,0,s,()=>{c.scale(d,1);const T=[[-78,8],[-70,-20],[-48,-36],[-22,-38]];curve([[0,0],[-14,26],[-40,34],[-78,8],[-66,-2],[-70,-20],[-54,-20],[-48,-36],[-34,-26],[-22,-38],[-10,-16]],true);fs(lin(0,30,-60,-36,[[0,'#d9531e'],[1,'#6e1710']]),k,1.2);for(const p of T)brush([[-16,26],[(p[0]-16)/2,(p[1]+30)/2],p],t=>3.4*(1-t)+.7,f,k,.6);brush([[0,0],[-8,18],[-16,27]],5,f,k,.9)});
 wing(-120,8,1.12,1);wing(150,18,.5,1);
 dragon([[88,18],[60,10],[20,18],[-20,8],[-60,14],[-110,-6],[-160,-24],[-210,-14],[-240,-40],[-270,-66],[-296,-50],[-290,-20],[-262,-6]],30);
 dragon([[70,16],[120,4],[180,22],[240,14],[300,34],[360,26],[420,42],[470,36],[540,42]],17);
 // claws
 for(const[x,y]of[[-64,-2],[-180,-34],[18,2]])for(let i=0;i<3;i++)brush([[x,y],[x+6+i*3,y-7+i*2],[x+13+i*3,y-10+i*4]],t=>3.4*(1-t)+.4,'#fff1cf',k,.5);
 // head
 at(98,14,4,1,()=>{for(const[a,b,e]of[[10,20,-34],[4,13,-28],[14,26,-20]])brush([[-2,a*.5],[-14,a],[e,b]],t=>5*(1-t)+.5,'#fff1cf',k,.6);curve([[-12,-9],[-14,8],[2,14],[16,10],[30,9],[42,5],[45,0],[34,-1],[20,-3],[34,-6],[40,-10],[28,-14],[8,-14]],true);fs(f,k,1.2);curve([[14,-3],[34,-1],[44,0],[34,-6],[20,-7]],true);fs('#5e0d0a',k,.6);for(let i=0;i<6;i++)poly([[19+i*4,-1.4+i*.2],[22+i*4,-1.2+i*.2],[20.6+i*4,-5.2]]),fs('#fff',k,.3);curve([[8,4],[14,8],[19,5],[13,3]],true);fs('#ffe61a',k,.6);ell(14,5.3,.9,2.3,0,'#120604');circ(39,4,1.1,k);brush([[42,4],[52,8],[60,3],[68,9]],t=>1.6*(1-t)+.3,f,k,.3)});
 // breath
 for(let i=0;i<16;i++)brush([[140,14],[165+i*3,10+Math.sin(i)*8],[196+i*7,16+Math.cos(i*1.7)*11]],t=>rr(4,8)*(1-t)*t*3.4+.2,['#ffdf5a','#ff8a14','#e2340f','#fff3b0'][i%4],null);
};
ART.BR_Tsunami=()=>{const K1='#0f2747',B='#1f5c99',L='#5aa0cf',P='#f3ead2';
 // sun over the action, wave after wave rising to the butt
 circ(150,46,30,'#d8321f');
 const wave=(x,y,s,d=1)=>at(x,y,0,s,()=>{c.scale(d,1);curve([[-60,-46],[-46,-8],[-22,22],[8,34],[34,24],[42,6],[34,8],[24,14],[8,10],[0,-8],[8,-28],[30,-46]],true);fs(B,K1,1.4);for(let i=0;i<6;i++){curve([[-50+i*7,-46],[-37+i*6,-10],[-15+i*4.5,17-i*2.6],[8+i*1.6,29-i*4]]);fs(null,i%2?L:'#cfe3ee',2.4)}
  const foam=[[8,34],[22,33],[34,26],[42,14],[44,4],[34,8],[24,14]];for(const[a,b]of foam)for(let j=0;j<4;j++)circ(a+rr(-5,5),b+rr(-5,5),rr(2.4,4.6),P,K1,.7);for(let i=0;i<9;i++){const a=rr(10,46),b=rr(-4,20);brush([[a,b+4],[a+4,b-1],[a+2,b-6]],t=>2.8*(1-t)+.4,P,K1,.5)}for(let i=0;i<16;i++)circ(rr(26,66),rr(6,44),rr(.6,1.5),P,K1,.3)});
 for(const[x,y,s]of[[-196,-28,1.12],[-262,-34,.9],[-96,2,.74],[-22,-2,.62],[60,8,.62],[176,8,.62],[268,16,.56],[340,20,.52],[420,26,.5],[486,30,.46],[150,-34,.6],[-128,-34,.66]])wave(x,y,s);
 for(const[x,y]of[[-150,22],[96,54],[330,56],[230,54]]){c.save();c.lineCap='round';for(let i=0;i<4;i++){c.beginPath();c.moveTo(x+i*4,y-i*2.6);c.lineTo(x+32-i*2,y-i*2.6);c.strokeStyle='#c9a86a';c.lineWidth=1.3;c.stroke()}c.restore()}
 // seal
 at(-252,16,0,1,()=>{rect(-7,-9,7,9,'#c8281c');text('七',0,-5,12,P,{align:'center',font:'"MS Mincho","Yu Mincho",serif'})})};
