// receiver x -44..236 z 3..62, stock x -236..-55, grip x -44..30 z -90..12, magazine well x 114..198 z -46..12, magazine down to -170
function hornet(x,y,s,r,k='#141008',Y='#ffc814'){at(x,y,r,s,()=>{for(const d of[1,-1])for(const[l,w,a]of[[34,7,38],[24,5,64]])at(-1,d*4,d*(180-a),1,()=>{ell(l/2,0,l/2,w,0,'rgba(255,246,214,.92)',k,.9);for(let i=0;i<3;i++){c.beginPath();c.moveTo(2,0);c.quadraticCurveTo(l*.5,(i-1)*w*.9,l*.92,(i-1)*w*.35);c.strokeStyle=k;c.lineWidth=.4;c.stroke()}});
 for(const d of[1,-1])for(let i=0;i<3;i++)brush([[2-i*4,d*5],[6-i*8,d*12],[2-i*11,d*17]],t=>1.5*(1-t)+.4,k);
 curve([[-6,0],[-10,6],[-22,8],[-34,4],[-43,0],[-34,-4],[-22,-8],[-10,-6]],true);fs(Y,k,1.4);c.save();c.clip();for(let i=0;i<4;i++){curve([[-14-i*7,-10],[-11-i*7,0],[-14-i*7,10],[-18-i*7,10],[-15.4-i*7,0],[-18-i*7,-10]],true);fs(k)}c.restore();brush([[-42,0],[-50,0]],t=>2*(1-t)+.2,k);
 ell(1,0,8.4,7,0,k);ell(2,2.4,4,1.8,0,'rgba(255,220,120,.35)');curve([[8,-5.5],[16,-7],[20,0],[16,7],[8,5.5]],true);fs(Y,k,1.2);for(const d of[1,-1]){ell(15,d*4.6,4,2.2,d*-28,k);brush([[18,d*2],[25,d*7],[30,d*5]],t=>1.2-t*.6,k);brush([[19.5,d*1.5],[24,d*1.8],[24.5,d*-.4]],t=>1.7*(1-t)+.3,k)}})}
ART.SM_Hornet=()=>{const k='#141008';for(let i=0;i<9;i++){const x=-250+i*70;if(i<3){poly([[x,130],[x+26,130],[x-40,-130],[x-66,-130]]);fs(k)}}
 poly([[176,70],[206,70],[196,40],[214,40],[176,-10],[186,20],[168,20]]);fs(k);poly([[214,70],[240,70],[230,-4],[206,-4]]);fs(k);
 hornet(84,33,.92,0);text('STING',-28,45,10,k,{style:'italic 900',wide:1.25});text('OPERATION',-27,56,3.6,k,{style:'900',space:.6});
 for(let i=0;i<6;i++)poly([[120,-62-i*18],[156,-52-i*18],[192,-62-i*18],[192,-70-i*18],[156,-60-i*18],[120,-70-i*18]]),fs(k);for(let i=0;i<5;i++)hex(152+(i%2)*9-9*(i==4),-6-i*8,5,null,k,1.1)};
function bear(x,y,s,r,f,d){at(x,y,r,s,()=>{const g=(a,b,q,w,t=0)=>ell(a,b,q,w,t,rad(a-q*.3,b+w*.35,0,Math.max(q,w)*1.25,[[0,'rgba(255,255,255,.95)'],[.22,f],[1,d]]));for(const q of[1,-1]){g(q*5,15.5,2.7,2.7);g(q*7.6,3,2.6,4.6,q*-38);g(q*5,-9,3.6,5,q*14)}g(0,-1,7.6,9);g(0,11,6.8,6);for(const q of[1,-1])circ(q*2.4,12,.75,d);ell(0,9.4,2.5,1.8,0,'rgba(255,255,255,.55)');circ(0,10,.7,d);ell(-3,3,1.1,3,-14,'rgba(255,255,255,.75)')})}
ART.SM_GummyPop=()=>{const P=[['#ff4f87','#b80f4c'],['#ffb52e','#d06400'],['#7be04a','#22891e'],['#3cc6ff','#0a68b8'],['#b678ff','#6126b8'],['#ff7a45','#c02d0c']];
 for(let i=0;i<120;i++){const x=rr(-248,317),y=rr(-195,125),r=rr(.8,3.6);circ(x,y,r,'rgba(255,255,255,.22)','rgba(255,255,255,.6)',.35);ell(x-r*.3,y+r*.35,r*.25,r*.16,30,'#fff')}
 [[-20,30,1.35,-12],[22,34,1.5,8],[66,30,1.35,-20],[196,32,1.25,20],[-14,-24,1.1,14],[-22,-58,1.15,-22],[134,-18,1.25,10],[172,-18,1.2,-20],[156,-70,1.1,12],[156,-102,1.1,-14],[154,-134,1.1,10],[-226,20,.66,0],[-226,-20,.66,20],[-226,-56,.6,-14],[-150,8,.55,60],[268,34,.6,90]].forEach((q,i)=>bear(q[0],q[1],q[2]*1.12,q[3],...P[i%6]))};
const PX=3;function spr(x,y,s,rows,pal){rows.forEach((r,j)=>[...r].forEach((q,i)=>{if(pal[q])rect(x+i*s-.04,y-j*s-s-.04,x+i*s+s+.04,y-j*s+.04,pal[q])}))}
const KN=['....rr....','...rrrr...','..ssssss..','..skkkks..','..ssssss.w','.bbbbbbb.w','yybbbbbb.w','yybsbbs.gg','yy.ssss..g','...ss.ss..','..kkk.kkk.'],SL=['...gggg...','..gGgggg..','.gGgggggg.','ggkggggkgg','ggkggggkgg','gggggggggg','gggkkkkggg','.gggggggg.'],CO=['.yyy.','yYyyo','yYyyo','yYyyo','.yoo.'],HE=['.rr.rr.','rRrrrrr','rRrrrrr','.rrrrr.','..rrr..','...r...'],TR=['...gg...','..gGgg..','.gGgggg.','..gggg..','.gGgggg.','gggggggg','...tt...','...tt...'],CH=['.tttttttt.','tTTTTTTTTt','tttttttttt','tTTTyyTTTt','tTTTyyTTTt','tttttttttt'],DG=['......rr....','r....rrkr...','rr..rrrrrr..','rrr.rrr.....','.rrrrrrrr...','..rryyrr....','..rryyrr....','..rr.rrr....','.rr...rr....'];
const PAL={r:'#e8303a',R:'#ffb0b0',s:'#cfd6e2',k:'#1a1430',b:'#2f6bff',y:'#ffc91a',Y:'#fff2a0',o:'#d07a08',w:'#ffffff',g:'#37c24a',G:'#a4f07a',t:'#7a431c',T:'#c07a34'};
ART.SM_PixelQuest=()=>{for(let y=-200;y<130;y+=PX){const t=(y+0)/62;rect(-250,y,320,y+PX+.05,y<3?(Math.floor(y/PX)%2?'#5a3a78':'#4d2f6c'):['#ff9a6a','#ff7aa0','#d25fc4','#8a55e0','#5a4be0','#3a3ab8'][Math.max(0,Math.min(5,Math.floor(t*6)))])}
 const G=x=>Math.round((13+4*Math.sin(x*.045)+3*Math.sin(x*.11+1))/PX)*PX;for(let x=-249;x<320;x+=PX){const h=G(x)+12+Math.round(5*Math.sin(x*.03+2)/PX)*PX;rect(x,3,x+PX+.05,h,'#3a2f9a');rect(x,-6,x+PX+.05,G(x),'#2aa84a');rect(x,G(x)-PX,x+PX+.05,G(x),'#9af06a')}
 for(let y=-198;y<0;y+=12)for(let x=-252+((y/12)%2?6:0);x<320;x+=12){rect(x,y,x+11,y+11,((x*7+y*3)%5|0)?'#6b4590':'#7d55a4');rect(x,y+9.5,x+11,y+11,'#a07ac8');rect(x,y,x+1.4,y+11,'#3d2458')}
 const cl=(x,y)=>{rect(x,y,x+24,y+6,'#fff');rect(x+6,y+6,x+18,y+9,'#fff');rect(x,y,x+24,y+2,'#e8d0ff')};cl(10,48);cl(120,50);cl(-34,46);
 spr(-30,G(-24)+24,2.2,TR,PAL);spr(30,G(38)+26,2.5,KN,PAL);spr(92,G(100)+18,2.2,SL,PAL);spr(200,G(206)+24,2.6,DG,PAL);spr(148,G(154)+13,2.2,CH,PAL);
 spr(-22,-24,3,HE,PAL);spr(-26,-54,3,SL.slice(0),{...PAL,g:'#c04be0',G:'#f0b0ff'});spr(132,-8,3.2,CH,PAL);spr(140,-60,4,HE,PAL);spr(-234,40,2.2,HE,PAL);spr(-234,0,2.2,HE,PAL);spr(-234,-36,2.2,HE,{...PAL,r:'#4a3560',R:'#6a5080'})};
ART.SM_PixelQuestGlow=()=>{for(const[x,y]of[[62,44],[74,48],[86,44],[176,48],[-6,42]])spr(x,y+4,2,CO,PAL);for(let i=0;i<4;i++)spr(142+(i%2)*14,-94-i*17,3,CO,PAL);spr(-12,-70,2.4,CO,PAL);
 const f={font:'"Courier New",monospace',style:'900'};text('LV 07',206,53,8,'#fff6a0',f);text('PRESS START',-150,45,8,'#8af6ff',f);for(let i=0;i<40;i++){const x=Math.round(rr(-240,310)/PX)*PX,y=Math.round(rr(34,62)/PX)*PX;rect(x,y,x+1.4,y+1.4,'#fff')}};
ART.SM_Oni=()=>{const k='#12060a',g=GOLD(-60,70,240,-60);
 // clouds of fire
 for(let i=0;i<13;i++){const x=-240+i*44,y=[14,-6,30][i%3];if(x>96&&x<206)continue;scroll(x,y,rr(17,25),rr(0,360),i%2?1:-1,{fill:g,leaf:g,ink:k,iw:.7,turns:1.2,w:1.1})}
 for(let i=0;i<9;i++)brush([[-44+i*18,64],[-36+i*18+rr(-4,4),50],[-48+i*18,38],[-36+i*18,rr(16,28)]],taper(9),i%2?'#ff7a1a':'#ffc23a',k,.6);for(let i=0;i<8;i++)scroll(-14+(i%2)*14-i*2,-6-i*11,9,i*70,i%2?1:-1,{fill:g,leaf:g,ink:k,iw:.4});
 for(let i=0;i<5;i++)brush([[126+i*13,-172],[134+i*12,-140],[120+i*14,-112],[134+i*11,-70+i%2*10]],taper(11),i%2?'#d61c1c':'#ff7a1a',k,.7);
 // the mask: brow above the slots, chin in the magazine well
 at(155,10,0,1,()=>{for(const d of[-1,1])at(0,0,0,1,()=>{c.scale(d,1);
  for(let i=0;i<7;i++)brush([[34,28-i*8],[50,30-i*9],[58,20-i*9],[74,28-i*11]],taper(10,.1),i%2?'#1c0c12':'#3a1016',g,.5);
  brush([[20,34],[34,42],[40,52],[34,64]],t=>15*(1-t)+1.4,GOLD(20,60,42,30),k,1.2);for(let i=0;i<4;i++)brush([[17+i*4.6,42+i*1.5],[22+i*4,36+i*3],[28+i*3.4,33+i*4]],.8,k)});
  curve([[0,45],[22,42],[38,26],[40,4],[34,-18],[26,-36],[12,-50],[0,-53],[-12,-50],[-26,-36],[-34,-18],[-40,4],[-38,26],[-22,42]],true);fs(rad(-8,22,4,72,[[0,'#ff4a34'],[.5,'#d01420'],[1,'#5a0410']]),k,2);
  for(const d of[-1,1]){c.save();c.scale(d,1);
   curve([[3,10],[10,19],[24,26],[37,30],[36,20],[26,14],[12,7]],true);fs('#1b080c',g,.8);curve([[7,2],[14,10],[26,13],[33,7],[24,2],[14,-1]],true);fs('#160507',k,.6);ell(20,5.6,7.4,5.2,8,'#ffd21a',k,.6);ell(19,5.6,2.1,4.8,0,'#c00a0a');circ(19,5.8,1.3,'#000');circ(17.6,8,1,'#fff');
   for(let i=0;i<3;i++)brush([[24+i*4,-3-i],[20+i*5,-12-i*2],[24+i*4,-22]],1.3,'#5a0410');brush([[4,17],[4,27],[8,36]],1.5,'#6a0812');brush([[10,24],[13,31],[20,36]],1.3,'#6a0812');
   curve([[2,-6],[9,-7],[12,-12],[6,-15],[1,-13]],true);fs('#a30d18',k,.7);ell(6.6,-11.6,2.4,1.5,20,k);c.restore()}
  brush([[0,14],[0,-2],[0,-8]],t=>6+t*4,'#ff5a40');
  curve([[-27,-17],[-14,-20],[0,-18],[14,-20],[27,-17],[24,-33],[12,-41],[0,-42],[-12,-41],[-24,-33]],true);fs('#1a0406',g,1.3);curve([[-9,-34],[0,-30],[9,-34],[6,-41],[-6,-41]],true);fs('#c8203a');
  for(let i=-3;i<4;i++){c.beginPath();c.roundRect(i*6.2-2.8,-26,5.6,7,1.4);fs(g,k,.5);c.beginPath();c.roundRect(i*5.4-2.4,-40.5,4.8,5.4,1.2);fs(g,k,.5)}
  for(const d of[-1,1]){curve([[d*17,-18],[d*25,-18],[d*23,-35],[d*21,-37]],true);fs('#fff4cf',k,.8);curve([[d*13,-41],[d*20,-38],[d*17,-26],[d*15.5,-25]],true);fs('#fff4cf',k,.8)}
  circ(0,33,5,g,k,.9);circ(0,33,2,'#c00a0a')})};
