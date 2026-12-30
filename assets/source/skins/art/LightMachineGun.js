function tentacle(P,w,f,ink,cup,d=1){const Q=brush(P,t=>w*Math.pow(1-t,.75)+.6,f,ink,.9);for(let i=4;i<Q.length-3;i+=3){const t=i/Q.length,q=w*Math.pow(1-t,.75)+.6,a=Q[i-1],b=Q[i+1],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=-(b[1]-a[1])/l*d,ny=(b[0]-a[0])/l*d;if(q<2.2)break;ell(Q[i][0]+nx*q*.27,Q[i][1]+ny*q*.27,q*.17,q*.13,Math.atan2(b[1]-a[1],b[0]-a[0])/R,cup,ink,.45);ell(Q[i][0]+nx*q*.27,Q[i][1]+ny*q*.27,q*.07,q*.05,0,ink)}
 brush(Q.filter((_,i)=>i%6==0).map(p=>[p[0]-w*.12*d,p[1]+w*.12]),t=>w*.10*(1-t),'rgba(255,255,255,.35)')}
ART.LMG_Leviathan=()=>{const k='#04141a',cup='#ffd9b0',f=lin(0,90,0,-90,[[0,'#ff9a5a'],[.5,'#e2502f'],[1,'#8c1f2c']]);
 tentacle([[60,24],[0,34],[-60,26],[-120,34],[-190,10],[-240,-30],[-262,-62],[-240,-80],[-215,-66],[-222,-50]],30,f,k,cup);
 tentacle([[60,40],[10,58],[-20,70],[-34,60]],14,f,k,cup,-1);tentacle([[-60,40],[-140,36],[-220,30],[-272,30],[-282,8],[-262,2]],16,f,k,cup,-1);
 tentacle([[220,28],[270,50],[320,36],[370,60],[402,82],[380,90],[366,76]],24,f,k,cup);tentacle([[230,44],[290,80],[350,78],[390,46],[400,20]],13,f,k,cup,-1);
 tentacle([[60,20],[110,34],[160,22],[215,36],[250,64],[232,84],[216,70]],22,f,k,cup);tentacle([[14,8],[4,-24],[-14,-50],[-10,-80],[6,-76]],16,f,k,cup);
 // the eye on the drum
 circ(148,-62,64,rad(148,-62,10,64,[[0,'#ffb35c'],[.55,'#d8452c'],[1,'#5c1220']]),k,1.5);for(let i=0;i<40;i++){const a=i*9*R,l=rr(40,58);brush([[148+Math.cos(a)*34,-62+Math.sin(a)*34],[148+Math.cos(a+.05)*l,-62+Math.sin(a+.05)*l]],t=>3*(1-t),'#7a1a24')}
 for(let i=0;i<16;i++){const a=i*22.5*R;ell(148+Math.cos(a)*55,-62+Math.sin(a)*55,4,2.8,i*22.5,cup,k,.6)}
 curve([[108,-62],[122,-42],[148,-34],[176,-42],[190,-62],[176,-80],[148,-89],[120,-81]],true);fs('#ffe9a8',k,2);circ(148,-62,26,rad(148,-62,4,26,[[0,'#fff36b'],[.4,'#5fe0b0'],[.8,'#0b7f87'],[1,'#063c4a']]),k,1.2);for(let i=0;i<48;i++){const a=i*7.5*R;c.beginPath();c.moveTo(148+Math.cos(a)*10,-62+Math.sin(a)*10);c.lineTo(148+Math.cos(a)*rr(18,25),-62+Math.sin(a)*rr(18,25));c.strokeStyle=i%2?'rgba(255,255,210,.5)':'rgba(0,40,50,.5)';c.lineWidth=.7;c.stroke()}
 ell(148,-62,22,6,0,'#020608');ell(158,-52,5,3.4,30,'#ffffff')};
ART.LMG_Warbird=()=>{const k='#111417';
 // shark mouth on the fore-end
 curve([[232,60],[262,52],[300,58],[345,64],[398,72],[410,40],[404,4],[360,12],[310,20],[262,30],[238,40]],true);fs('#b3141a',k,2);curve([[250,49],[300,50],[350,48],[412,50],[412,32],[350,28],[300,34],[260,40]],true);fs('#160506');
 for(let i=0;i<13;i++){const x=246+i*12.4,t=i/12;poly([[x,55+t*13],[x+12.4,55.8+t*13],[x+6.6,45+t*6]]);fs('#fbf8ea',k,.9);poly([[x+4,38-t*28],[x+16.4,35.4-t*28],[x+10.6,44-t*11]]);fs('#fbf8ea',k,.9)}
 // eye on the sight block
 curve([[222,66],[236,78],[256,76],[266,66],[246,60]],true);fs('#fff',k,1.4);circ(246,69,5.2,'#b3141a',k,.8);circ(247,69,2.3,k);brush([[218,78],[240,86],[268,72]],t=>3.6*Math.sin(Math.PI*t)+.4,k);
 // star roundel on the drum
 circ(148,-62,58,'#1d3a63',"#e9e6d8",4);c.beginPath();for(let i=0;i<10;i++){const a=(90+i*36)*R,q=i%2?21:54;c.lineTo(148+Math.cos(a)*q,-62+Math.sin(a)*q)}c.closePath();fs('#f3f0e2');circ(148,-62,13,'#b3141a');
 text('LAST CALL',-218,-12,27,'#d8231f',{style:'italic 700',font:'"Brush Script MT","Segoe Script",cursive',rot:9,stroke:'#f6e7c0',sw:3.2});brush([[-216,-22],[-160,-9],[-95,6]],t=>3*Math.sin(Math.PI*t)+.3,'#d8231f','#f6e7c0',.8);
 for(let i=0;i<9;i++)at(-14+i*9.4,40,0,1,()=>{poly([[-2,-4],[2,-4],[2.2,3],[0,6],[-2.2,3]]);fs('#e6b325',k,.5);poly([[-3.4,-7],[3.4,-7],[2,-4],[-2,-4]]);fs('#e6b325',k,.5)});
 for(let i=0;i<5;i++)rect(480+i*17,0,497+i*17,100,i%2?'#f3f0e2':'#17191c');text('S7-1944',112,18.5,7,k,{font:'"Stencil","Arial Black"',style:'700'});
 poly([[-292,60],[-292,-100],[-268,-100],[-268,60]]);fs('#e6b325')};
ART.LMG_Magma=()=>{};
ART.LMG_BigTop=()=>{const r='#c3161c',w='#f6e8c8',g=GOLD(0,90,60,10),k='#2a0d08',b='#174a8c';all(w);
 for(let i=-10;i<34;i++){const x=i*30-20;poly([[x,130],[x+15,130],[x+15-40,-230],[x-40,-230]]);fs(r)}
 // scalloped awning along the top
 for(let i=-3;i<20;i++){const x=i*20;c.beginPath();c.moveTo(x,95);c.lineTo(x,60);c.arc(x+10,60,10,Math.PI,TAU);c.lineTo(x+20,95);c.closePath();fs(i%2?b:'#f2b51c',k,.9)}rect(-60,62,600,65,'#fff3cf');
 // banner with the name
 curve([[-250,8],[-170,24],[-70,32],[-66,8],[-170,-2],[-246,-20]],true);fs(b,k,1.6);text('BIG TOP',-228,-7,22,'#ffd23f',{rot:9.5,font:'"Rockwell Extra Bold","Cooper Black",Georgia',stroke:k,sw:2.6});
 for(const[x,y,q]of[[-265,-52,16],[-205,-38,9],[-262,18,8],[222,34,8],[306,34,11],[384,36,11],[-20,30,8],[458,62,8],[704,70,8]]){c.beginPath();for(let i=0;i<10;i++){const a=(90+i*36)*R,p=i%2?q*.42:q;c.lineTo(x+Math.cos(a)*p,y+Math.sin(a)*p)}c.closePath();fs('#ffd23f',k,1)}
 // wheel of luck
 const C=['#c3161c','#f6e8c8','#174a8c','#f2b51c','#1d7a45','#f6e8c8'];for(let i=0;i<18;i++){c.beginPath();c.moveTo(148,-62);c.arc(148,-62,63,i*20*R,(i+1)*20*R);c.closePath();fs(C[i%6],k,1)}for(let i=0;i<18;i++){const a=(i*20+10)*R;circ(148+Math.cos(a)*56,-62+Math.sin(a)*56,3.4,'#fff6c0',k,.7);at(148+Math.cos(a)*42,-62+Math.sin(a)*42,i*20+100,1,()=>text(['7','★','2','J','5','✖'][i%6],0,-3.5,10,i%6==1||i%6==5?k:'#fff',{align:'center'}))}circ(148,-62,27,g,k,1.5);
 rect(36,17,206,46,b);c.strokeStyle='#ffd23f';c.lineWidth=1.6;c.strokeRect(38,19,166,25);text('STEP RIGHT UP',121,26,13.5,'#ffe9a8',{align:'center',font:'"Rockwell Extra Bold","Cooper Black",Georgia',stroke:k,sw:1.6})};
ART.LMG_BigTopLights=()=>{for(let i=0;i<18;i++){const a=(i*20+10)*R;circ(148+Math.cos(a)*56,-62+Math.sin(a)*56,3.4,'#fff')}for(let i=-3;i<20;i++)circ(i*20+10,54,2.4,'#fff');for(let i=0;i<14;i++)circ(-256+i*13.6,-24+i*2.2,1.8,'#fff')};
ART.LMG_GoldenHoard=()=>{const g=GOLD(-200,80,200,-80),S={fill:g,leaf:g,ink:'#2a1404',iw:.45,turns:1.4,w:1.7};
 const put=(L)=>L.forEach(q=>scroll(...q,S)),vine=P=>brush(P,4.6,g,'#2a1404',.4);
 vine([[-285,24],[-210,8],[-150,24],[-90,26],[-34,36]]);put([[-250,-6,26,90,1],[-205,-34,22,60,-1],[-262,-58,20,20,1],[-196,20,16,200,-1],[-160,6,20,250,1],[-120,34,11,0,-1],[-118,12,13,180,1],[-82,38,9,180,-1],[-78,20,11,90,1],[-50,30,12,0,-1],[-272,30,11,0,-1]]);
 vine([[-28,36],[30,28],[90,38],[150,26],[228,40]]);put([[-14,38,13,180,-1],[20,34,13,0,1],[52,24,9,180,-1],[70,38,11,60,1],[100,26,11,240,-1],[132,30,12,60,1],[166,34,13,180,-1],[198,28,12,0,1],[222,42,11,90,-1],[-8,66,10,0,1],[22,66,10,180,-1],[52,66,9,0,1],[186,66,10,180,-1],[228,68,13,60,1],[258,60,13,200,-1],[282,50,9,30,1]]);
 vine([[292,50],[340,52],[398,46]]);put([[312,38,17,120,1],[344,30,18,300,-1],[378,38,17,60,1],[310,74,11,0,-1],[336,74,12,180,1],[362,74,11,0,-1],[388,72,10,180,1],[458,62,13,90,1],[704,66,13,90,-1],[708,92,6,0,1]]);
 put([[4,-10,12,100,1],[-8,-38,13,300,-1],[-16,-68,14,60,1],[4,-58,7,0,-1]]);
 for(let i=0;i<8;i++){const a=i*45;at(148,-62,a,1,()=>{scroll(44,0,14,150,1,S);scroll(30,12,8,300,-1,S)})}circ(148,-62,61.5,null,g,3.4);circ(148,-62,27,null,g,2.6);
 // lion head in the middle
 at(148,-62,0,.62,()=>{for(let i=0;i<20;i++)at(0,0,i*18,1,()=>{brush([[20,0],[30,4],[41,-2]],t=>9*(1-t)+.5,i%2?'#f4cf6a':'#b87a22','#2a1404',.8)});circ(0,0,23,g,'#2a1404',1.2);for(const d of[-1,1]){curve([[d*4,6],[d*10,9],[d*15,5],[d*9,3]],true);fs('#1a0c04');circ(d*17,19,6,g,'#2a1404',1)}poly([[-6,-1],[6,-1],[0,-8]]);fs('#2a1404');curve([[-10,-12],[0,-8],[10,-12]]);fs(null,'#2a1404',1.6)})};
