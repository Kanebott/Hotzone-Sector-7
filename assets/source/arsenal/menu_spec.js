// One description of the arsenal menus; drawn both in Figma and as pictures.
const C={bg:'#0B0C0C',panel:'#121313',head:'#171818',slot:'#151616',line:'#2E302F',hi:'#5A5C59',text:'#D6D4CD',mute:'#86867F',tab:'#4A4B48',red:'#C8453F',dred:'#2E1214',org:'#D9902F',grn:'#76B35E',dgrn:'#152517',blue:'#4896D6'};
const RAR={Common:'#9A9C8C',Uncommon:C.grn,Rare:C.blue,Legendary:C.org};
let ops,stack;
const P=()=>stack[stack.length-1];
const box=(n,x,y,w,h,fill,o={},f)=>{const g={k:'g',n,x,y,w,h,fill,...o,c:[]};P().push(g);if(f){stack.push(g.c);f(w,h);stack.pop()}};
const txt=(x,y,w,s,size,o={})=>P().push({k:'t',n:s,x,y,w,s:String(s),size,wt:o.wt||600,col:o.col||C.text,al:o.al||'LEFT',ls:o.ls??2,h:o.h});
const img=(x,y,w,h,src,o={})=>P().push({k:'i',n:src,x,y,w,h,src,...o});
const ico=(x,y,s,name,col)=>P().push({k:'s',n:name,x,y,w:s,h:s,icon:name,col});
const key=(x,y,k)=>box('Key '+k,x,y,k.length>1?40:26,26,'#0B0C0C',{st:C.hi,sw:1},w=>txt(0,5,w,k,14,{al:'CENTER',ls:0}));
const hatch=(x,y,w,col)=>{for(let i=0;i<w/13;i++)P().push({k:'p',n:'Stripe',x:x+i*13,y,w:12,h:14,col,op:.55})};
function top(active){box('Top bar',0,0,1672,62,'#0B0C0C',{op:.94},()=>{
  txt(48,9,200,'HOTZONE',24,{wt:700,ls:4});txt(48,37,200,'SECTOR 7',11,{col:C.org,ls:14});
  let x=214;for(const [n,w] of [['CUSTOMISE',190],['CRAFT PARTS',200]]){const on=n===active;box('Tab '+n,x,0,w,62,on?C.tab:'none',{},()=>{txt(0,20,w,n,20,{al:'CENTER',col:on?'#F1EFE8':C.mute,wt:on?700:600});if(on)box('Marker',0,59,w,3,C.text)});x+=w+4}
  ico(1488,20,22,'coins',C.org);txt(1518,17,120,'12,480',23,{wt:700,ls:3})});}
const foot=()=>{box('Back to hub',48,881,190,42,C.head,{st:C.hi,sw:2},()=>{key(10,8,'H');txt(48,11,140,'BACK TO HUB',18)});box('Close',1494,881,130,42,C.head,{st:C.hi,sw:2},()=>{key(10,8,'ESC');txt(60,11,64,'CLOSE',18)})};
function panel(title,sub,tabs,on,f){box('Panel '+title,48,84,444,778,C.panel,{st:C.line,sw:2,op:.96},()=>{
  box('Title',0,0,444,50,C.head,{st:C.line,sw:2},()=>txt(0,11,444,title,25,{al:'CENTER',wt:700,ls:4}));
  box('Level band',2,52,440,40,'#1B1610',{},()=>{hatch(10,13,78,C.org);txt(0,9,440,sub,19,{al:'CENTER',col:C.org});hatch(352,13,78,C.org)});
  const w=440/tabs.length;tabs.forEach((t,i)=>box('Tab '+t,2+i*w,94,w,36,t===on?C.tab:C.head,{st:C.line,sw:1},()=>txt(0,9,w,t,15,{al:'CENTER',col:t===on?'#F1EFE8':C.mute})));f()});}
function tile(i,o){const x=16+(i%3)*139,y=o.y0+Math.floor(i/3)*(o.dy||152);box('Tile '+o.name,x,y,132,144,o.bad?C.dred:C.slot,{st:o.sel?C.text:o.bad?'#6A2522':RAR[o.rar]||C.line,sw:o.sel?3:2},()=>{
  o.wide?img(6,32,120,50,o.src,{op:o.bad?.35:1}):img(24,14,84,84,o.src,{op:o.bad?.35:1});
  txt(4,o.bad?92:104,124,o.name,14,{al:'CENTER',col:o.bad?C.red:C.text,ls:1});if(o.bad)txt(4,112,124,o.bad,13,{al:'CENTER',col:C.red,ls:1});else if(o.note)txt(4,122,124,o.note,13,{al:'CENTER',col:o.nc||C.mute,ls:1})})}
function card(x,y,h,o){box('Card '+o.name,x,y,320,h,'#0E0F0F',{st:C.hi,sw:2},()=>{
  box('Kind',0,0,320,34,C.head,{},()=>{txt(12,8,200,o.kind,15,{col:C.mute});txt(168,8,140,o.rar.toUpperCase(),15,{al:'RIGHT',col:RAR[o.rar]})});
  txt(12,42,296,o.name,22,{wt:700,ls:2});txt(12,71,296,o.text,14,{col:C.mute,wt:500,ls:1,h:38});
  o.wide?img(16,114,288,120,o.src):img(100,112,120,120,o.src);
  box('Price and weight',0,240,320,34,C.head,{st:C.line,sw:1},()=>{ico(42,8,18,'coins',C.mute);txt(66,8,90,o.price,17);ico(188,8,18,'weight',C.mute);txt(212,8,100,o.kg,17)});
  let q=286;if(o.slots){ico(12,q+1,16,'locate',C.text);txt(34,q,200,'FREE SLOTS',16,{wt:700});q+=28;o.slots.forEach((s,i)=>box('Slot '+s,12+i*50,q,44,38,C.slot,{st:C.line,sw:1},()=>ico(12,9,20,s,C.mute)));q+=52}
  ico(12,q+1,16,'layers',C.text);txt(34,q,200,o.head||'STATS',16,{wt:700});q+=28;
  for(const [a,b,c,good] of o.stats){txt(12,q,170,a,15,{col:C.mute,ls:1});txt(150,q,158,c?b+'  >  '+c:b,15,{al:'RIGHT',col:c?(good?C.grn:C.red):C.text,ls:1});q+=25}
  if(o.foot)txt(12,h-28,296,o.foot,14,{col:C.org,ls:1})})}
function strip(slots,btn){box('Slot strip',684,752,590,130,'none',{},()=>{slots.forEach((s,i)=>box('Slot '+s.l,i*99,0,92,92,'#0E0F0F',{st:s.on?C.org:C.hi,sw:s.on?3:2,op:.94},()=>{if(s.src)s.wide?img(4,28,84,35,s.src):img(16,6,60,60,s.src);else ico(s.big?28:32,s.big?26:18,s.big?36:28,s.icon,C.mute);if(!s.big)txt(0,70,92,s.l,13,{al:'CENTER',col:s.on?C.org:s.src?C.text:C.mute,ls:1})}));
  box('Button '+btn[1],0,100,587,30,C.head,{st:C.hi,sw:1},()=>{ico(293-btn[1].length*5-12,7,16,btn[0],C.text);txt(0,6,587+24,btn[1],16,{al:'CENTER'})})})}
function side(o){box('Summary',1366,556,258,300,'#0E0F0F',{op:.90,st:C.line,sw:1},()=>{
  txt(0,12,258,o.name,23,{al:'CENTER',wt:700,ls:3});txt(0,46,258,o.l1,14,{al:'CENTER',col:C.mute});
  const n=o.items.length,x0=(258-n*56+6)/2;o.items.forEach((s,i)=>box('Item '+(s.src||s.icon),x0+i*56,70,50,58,C.slot,{st:s.bad?'#6A2522':C.line,sw:2},()=>{s.src?img(5,2,40,40,s.src):ico(14,8,22,s.icon,C.mute);if(s.n)txt(0,41,50,s.n,12,{al:'CENTER',col:s.bad?C.red:C.text,ls:0})}));
  box('Button '+o.b1,16,138,226,32,C.head,{st:C.hi,sw:1},()=>{ico(62,7,17,o.i1,C.text);txt(0,7,250,o.b1,16,{al:'CENTER'})});
  txt(0,182,258,o.l2,14,{al:'CENTER',col:C.mute});ico(82-(o.v2.length>7?10:0),203,19,o.i2,C.text);txt(12,200,258,o.v2,21,{al:'CENTER',wt:700});
  box('Button '+o.b2,16,240,226,46,o.off?C.head:C.tab,{st:o.off?C.line:C.text,sw:2},()=>txt(0,11,226,o.b2,21,{al:'CENTER',wt:700,ls:5,col:o.off?C.mute:'#F1EFE8'}))})}
const screen=(name,bg,f)=>{ops=[];stack=[ops];f();return{name,bg,ops}};
const SL=[['OPTIC','crosshair'],['MUZZLE','volume-2'],['FOREGRIP','grip-vertical'],['TACTICAL','lightbulb'],['MAGAZINE','layers'],['STOCK','move-horizontal']];
const list=(m,on)=>SL.map(([l,icon])=>({l,icon,src:m[l],on:l===on}));
const AR=[['DAMAGE','26'],['FIRE RATE','545 RPM'],['MAGAZINE','30'],['SPREAD','1.4°'],['RELOAD','2.6 S'],['NOISE','80 M']];
module.exports=[
screen('1 Workbench: pick a gun','bgA',()=>{top('CUSTOMISE');
 panel('WEAPON WORKBENCH','2 GUNS IN YOUR BACKPACK',['ALL','RIFLES','PISTOLS','HEAVY'],'ALL',()=>{txt(0,140,444,'IN YOUR BACKPACK',15,{al:'CENTER',ls:6});
  tile(0,{y0:166,name:'ASSAULT RIFLE',src:'AssaultRifle',wide:1,rar:'Rare',sel:1,note:'0 / 6 PARTS'});tile(1,{y0:166,name:'SERVICE PISTOL',src:'ServicePistol',wide:1,rar:'Uncommon',note:'0 / 3 PARTS'});
  box('Button OPEN STASH',92,722,260,38,C.head,{st:C.hi,sw:2},()=>{ico(48,9,19,'package-open',C.text);txt(16,9,260,'OPEN STASH',18,{al:'CENTER'})})});
 card(342,250,552,{name:'ASSAULT RIFLE',kind:'RIFLE',rar:'Rare',text:'Fires fast and hits steady. Loud enough to wake the whole block.',src:'AssaultRifle',wide:1,price:'520',kg:'4.0 KG',slots:SL.map(s=>s[1]),stats:AR});
 strip(list({},''),['trash-2','REMOVE ALL PARTS']);side({name:'ASSAULT RIFLE',l1:'FITTED PARTS',items:[{icon:'plus'},{icon:'plus'},{icon:'plus'}],b1:'BUY PARTS',i1:'store',l2:'WEIGHT',i2:'weight',v2:'4.0 KG',b2:'CHOOSE A SLOT',off:1});foot()}),
screen('2 Workbench: fit a part','bgB',()=>{top('CUSTOMISE');
 panel('ASSAULT RIFLE','MUZZLE',['OPTIC','MUZZLE','GRIP','TAC','MAG','STOCK'],'MUZZLE',()=>{txt(0,140,444,'YOUR MUZZLE PARTS',15,{al:'CENTER',ls:6});
  tile(0,{y0:166,name:'SUPPRESSOR',src:'Suppressor',rar:'Rare',sel:1,note:'FITTED',nc:C.grn});tile(1,{y0:166,name:'OIL-CAN',src:'OilCan',rar:'Common',note:'1 IN BACKPACK'});tile(2,{y0:166,name:'MUZZLE BRAKE',src:'Brake',rar:'Uncommon',note:'1 IN BACKPACK'})});
 card(342,404,440,{name:'SUPPRESSOR',kind:'MUZZLE',rar:'Rare',text:'Swallows most of the bang. Blind Ones have to come much closer to hear you.',src:'Suppressor',price:'380',kg:'0.5 KG',head:'WHAT CHANGES',stats:[['NOISE','80 M','35 M',1],['DAMAGE','26','25',0],['SPREAD','1.4°','1.3°',1],['WEIGHT','4.0 KG','4.5 KG',0]],foot:'Fits rifles and pistols.'});
 strip(list({OPTIC:'RedDot',MUZZLE:'Suppressor',FOREGRIP:'VerticalGrip',MAGAZINE:'LongMagazine'},'MUZZLE'),['trash-2','REMOVE ALL PARTS']);side({name:'ASSAULT RIFLE',l1:'FITTED PARTS',items:['RedDot','Suppressor','VerticalGrip','LongMagazine'].map(src=>({src})),b1:'BUY PARTS',i1:'store',l2:'WEIGHT',i2:'weight',v2:'5.6 KG',b2:'REMOVE PART'});foot()}),
screen('3 Workbench: craft parts','bgA',()=>{top('CRAFT PARTS');
 panel('WEAPON WORKBENCH','LV. 1',['ALL','OPTIC','MUZZLE','GRIP','MAG'],'ALL',()=>{txt(0,140,444,'WEAPON PARTS',15,{al:'CENTER',ls:6});
  const T=[['OIL-CAN','OilCan','Common'],['RECOIL PAD','StockPad','Common'],['TAPE WRAP','Wrap','Common'],['FLASHLIGHT','Flashlight','Uncommon'],['MUZZLE BRAKE','Brake','Uncommon'],['VERTICAL GRIP','VerticalGrip','Uncommon'],['ANGLED GRIP','AngledGrip','Uncommon','NEEDS BLUEPRINT'],['LASER','Laser','Rare','NEEDS BLUEPRINT'],['EXTENDED MAG','LongMagazine','Rare','NEEDS BLUEPRINT'],['RED DOT','RedDot','Rare','NEEDS BLUEPRINT'],['SUPPRESSOR','Suppressor','Rare','NEEDS BLUEPRINT'],['SCOPE 4X','Scope','Rare','NEEDS BLUEPRINT']];
  T.forEach((t,i)=>tile(i,{y0:166,dy:151,name:t[0],src:t[1],rar:t[2],bad:t[3],sel:i==0}))});
 card(342,404,414,{name:'OIL-CAN SUPPRESSOR',kind:'MUZZLE',rar:'Common',text:'An old oil filter, a hose clamp and tape. Crude, but it works.',src:'OilCan',price:'60',kg:'0.8 KG',head:'WHAT CHANGES',stats:[['NOISE','80 M','50 M',1],['SPREAD','1.4°','1.7°',0],['DAMAGE','26','25',0]]});
 strip([{l:'NOW',src:'OilCan',on:1},{icon:'cog',big:1,l:'q2'},{icon:'cog',big:1,l:'q3'},{icon:'cog',big:1,l:'q4'},{icon:'lock',big:1,l:'l5'},{icon:'lock',big:1,l:'l6'}],['download','CLAIM ALL']);
 side({name:'OIL-CAN',l1:'REQUIRED MATERIALS',items:[{icon:'layers',n:'4 / 3'},{icon:'wrench',n:'1 / 1'}],b1:'TRADER',i1:'store',l2:'CRAFT TIME',i2:'clock',v2:'00:02:30',b2:'CRAFT'});foot()}),
screen('4 Workbench: no gun in the backpack','bgC',()=>{top('CUSTOMISE');
 panel('WEAPON WORKBENCH','NO GUNS IN YOUR BACKPACK',['ALL','RIFLES','PISTOLS','HEAVY'],'ALL',()=>{for(let i=0;i<6;i++)box('Empty tile',16+(i%3)*139,150+Math.floor(i/3)*152,132,144,C.slot,{st:C.line,sw:2});
  txt(0,696,444,'Guns in your stash do not show here.',15,{al:'CENTER',col:C.mute,wt:500,ls:1});box('Button OPEN STASH',92,722,260,38,C.tab,{st:C.text,sw:2},()=>{ico(48,9,19,'package-open',C.text);txt(16,9,260,'OPEN STASH',18,{al:'CENTER',wt:700})})});
 box('Message',716,330,440,176,'#0E0F0F',{st:C.hi,sw:2,op:.95},()=>{ico(202,20,36,'backpack',C.org);txt(0,68,440,'TAKE A GUN OUT OF YOUR STASH',24,{al:'CENTER',wt:700});txt(30,106,380,'Put a gun in your backpack at the lockers next door, then bring it to this bench to customise it.',16,{al:'CENTER',col:C.mute,wt:500,ls:1,h:44})});foot()}),
screen('5 Hub: walk up to the bench','hub_inside',()=>{
 box('Prompt',690,560,292,64,'#0E0F0F',{st:C.hi,sw:2,op:.95},()=>{box('Key E',12,11,42,42,C.tab,{st:C.text,sw:2},w=>txt(0,8,w,'E',23,{al:'CENTER',wt:700,ls:0}));txt(68,11,220,'WEAPON WORKBENCH',19,{wt:700});txt(68,36,220,'Customise the guns you carry',14,{col:C.mute,wt:500,ls:1})})}),
];
