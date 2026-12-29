// The two station menus. Shares colours, tiles and cards with the arsenal's menu_spec.js; drawn in Figma and as pictures.
const fs=require('fs'),path=require('path');
const base=fs.readFileSync(process.env.HZ_BASE||path.join(__dirname,'../arsenal/menu_spec.js'),'utf8').split('const SL=')[0];
module.exports=new Function(base+`
const head=(who,what)=>box('Top bar',0,0,1672,62,'#0B0C0C',{op:.94},()=>{txt(48,9,200,'HOTZONE',24,{wt:700,ls:4});txt(48,37,200,'SECTOR 7',11,{col:C.org,ls:14});
  box('Tab '+who,214,0,250,62,C.tab,{},()=>{txt(0,20,250,who,20,{al:'CENTER',col:'#F1EFE8',wt:700});box('Marker',0,59,250,3,C.text)});txt(488,21,400,what,18,{col:C.mute});
  ico(1488,20,22,'coins',C.org);txt(1518,17,120,'12,480',23,{wt:700,ls:3})});
const say=(who,s)=>box('Speech',544,782,584,76,'#0E0F0F',{st:C.line,sw:1,op:.92},()=>{txt(20,12,300,who,15,{col:C.org,wt:700,ls:5});txt(20,36,544,s,19,{wt:500,ls:1})});
const grid=(n,y0)=>{for(let i=0;i<n;i++)box('Empty tile',16+(i%3)*139,y0+Math.floor(i/3)*152,132,144,C.slot,{st:C.line,sw:2})};
const it=(i,name,src,rar,note,o={})=>tile(i,{y0:166,name,src,rar,note,nc:C.org,...o});
const right=(title,band,f)=>box('Panel '+title,1180,84,444,778,C.panel,{st:C.line,sw:2,op:.96},()=>{box('Title',0,0,444,50,C.head,{st:C.line,sw:2},()=>txt(0,11,444,title,25,{al:'CENTER',wt:700,ls:4}));
  box('Band',2,52,440,40,'#1B1610',{},()=>{hatch(10,13,78,C.org);txt(0,9,440,band,19,{al:'CENTER',col:C.org});hatch(352,13,78,C.org)});f()});
const row=(i,src,name,sub,price,rar,wide)=>box('Row '+name,16,106+i*76,412,68,C.slot,{st:RAR[rar],sw:2},()=>{wide?img(4,18,74,31,src):img(10,5,58,58,src);txt(84,12,190,name,18,{wt:700,ls:1});txt(84,37,190,sub,14,{col:C.mute,ls:1});txt(230,22,120,price,20,{al:'RIGHT',wt:700});box('Remove',366,17,34,34,C.head,{st:C.line,sw:1},()=>ico(8,8,18,'x',C.mute))});
const sum=(y,a,b,col,size)=>{txt(20,y,220,a,16,{col:C.mute});txt(200,y-(size?5:1),224,b,size||18,{al:'RIGHT',col:col||C.text,wt:700})};
const big=(y,label,k,fillw,col,bg)=>box('Button '+label,16,y,412,62,C.head,{st:col,sw:2},()=>{if(fillw)box('Hold progress',2,2,fillw,58,bg,{});box('Key '+k,92,17,28,28,'#0B0C0C',{st:C.hi,sw:1},w=>txt(0,5,w,k,15,{al:'CENTER',ls:0}));txt(20,17,412,label,24,{al:'CENTER',wt:700,ls:5,col:'#F1EFE8'})});
const list=(y,L)=>L.forEach((s,i)=>{ico(20,y+i*24,15,s[0],s[2]||C.mute);txt(43,y-1+i*24,385,s[1],14,{col:s[2]||C.mute,wt:500,ls:1})});
const msg=(t,s,i)=>box('Message',1182,330,440,186,'#0E0F0F',{st:C.hi,sw:2,op:.95},()=>{ico(202,20,36,i,C.org);txt(0,68,440,t,24,{al:'CENTER',wt:700});txt(30,106,380,s,16,{al:'CENTER',col:C.mute,wt:500,ls:1,h:66})});
return [
screen('1 Sell: put loot on the tray','sell',()=>{head('SELL TO MAGPIE','Buys anything you carry');
 panel('YOUR BACKPACK','STASH ITEMS ARE NOT SHOWN',['ALL','LOOT','GEAR','SUPPLIES'],'ALL',()=>{txt(0,140,444,'CLICK TO PUT ON THE TRAY',15,{al:'CENTER',ls:6});grid(12,166);
  it(0,'GOLD ICON','GoldIcon','Legendary','1,500');it(1,'SERVICE PISTOL','ServicePistol','Uncommon','120',{wide:1});it(2,'TOOLSET','Toolset','Uncommon','95');it(3,'MEDKIT  x2','Medkit','Uncommon','70 EACH');it(4,'RAD-AWAY  x3','RadAway','Common','25 EACH');it(5,'BANDAGE  x4','Bandage','Common','12 EACH')});
 right('ON THE TRAY','4 ITEMS',()=>{row(0,'SealedDossier','SEALED DOSSIER','1 x 420','420','Rare');row(1,'SilverWatch','SILVER WATCH','2 x 130','260','Uncommon');row(2,'OldBanknotes','OLD BANKNOTES','6 x 35','210','Common');row(3,'ScrapMetal','SCRAP METAL','4 x 18','72','Common');
  list(438,[['triangle-alert','1 rare item is on the tray',C.org],['info','Nothing is sold until you hold the button']]);
  box('Line',16,506,412,1,C.line,{});sum(524,'YOU GET','+ 962',C.grn,28);sum(566,'MONEY AFTER','13,442');
  box('Clear',16,612,412,40,C.head,{st:C.hi,sw:1},()=>{ico(100,11,17,'undo-2',C.text);txt(16,10,412,'TAKE EVERYTHING BACK',17,{al:'CENTER'})});big(672,'HOLD TO SELL','E',236,C.grn,'#2C4A24')});
 say('MAGPIE','"A sealed one? Do not tell me where you found it."');foot()}),
screen('2 Sell: nothing in the backpack','sell',()=>{head('SELL TO MAGPIE','Buys anything you carry');
 panel('YOUR BACKPACK','NOTHING TO SELL',['ALL','LOOT','GEAR','SUPPLIES'],'ALL',()=>grid(12,166));
 msg('YOUR BACKPACK IS EMPTY','Go to the lockers, move what you want to sell from your stash into your backpack, then come back.','backpack');say('MAGPIE','"Empty hands? Come back when they are full."');foot()}),
screen('3 Buy: equipment','buy',()=>{head('BUY FROM ANVIL','Weapons, armour and supplies');
 panel('EQUIPMENT','16 ITEMS IN STOCK',['ALL','GUNS','MELEE','WEAR','MEDS'],'ALL',()=>{txt(0,140,444,'CLICK TO ADD TO YOUR ORDER',15,{al:'CENTER',ls:6});
  [['BOLT RIFLE','BoltRifle','Uncommon','450',1],['DOUBLE-BARREL','DoubleBarrel','Uncommon','420',1],['REVOLVER','Revolver','Uncommon','380',1],['SERVICE PISTOL','ServicePistol','Uncommon','300',1],['AMMUNITION','Ammo','Common','3 EACH'],['PADDED VEST','VestLight','Uncommon','400'],['DUST MASK','MaskT1','Uncommon','220'],['FIELD PACK','BackpackT1','Uncommon','350'],['FIRE AXE','Axe','Uncommon','240',1],['MEDKIT','Medkit','Uncommon','170'],['MASK FILTER','Filter','Common','75'],["DOCTOR'S KIT",'DoctorsKit','Rare','950']].forEach((t,i)=>it(i,t[0],t[1],t[2],t[3],{wide:t[4],sel:i==0}))});
 right('YOUR ORDER','3 ITEMS',()=>{row(0,'BoltRifle','BOLT RIFLE','1 x 450','450','Uncommon',1);row(1,'Ammo','AMMUNITION','60 x 3','180','Common');row(2,'Medkit','MEDKIT','2 x 170','340','Uncommon');
  list(438,[['package-check','Goes into your stash'],['wrench','Weapon parts are at the arsenal workbench']]);
  box('Line',16,506,412,1,C.line,{});sum(524,'YOU PAY','- 970',C.org,28);sum(566,'MONEY AFTER','11,510');
  box('Clear',16,612,412,40,C.head,{st:C.hi,sw:1},()=>{ico(122,11,17,'undo-2',C.text);txt(16,10,412,'CLEAR THE ORDER',17,{al:'CENTER'})});big(672,'BUY','E',0,C.text,'')});
 say('ANVIL','"Bolt rifle. Slow, honest, never let me down."');foot()}),
screen('4 Hub: walk up to a trader','angle',()=>{
 const pr=(x,y,t,s)=>box('Prompt '+t,x,y,300,64,'#0E0F0F',{st:C.hi,sw:2,op:.95},()=>{box('Key E',12,11,42,42,C.tab,{st:C.text,sw:2},w=>txt(0,8,w,'E',23,{al:'CENTER',wt:700,ls:0}));txt(68,11,230,t,19,{wt:700});txt(68,36,230,s,14,{col:C.mute,wt:500,ls:1})});
 pr(PX,PY,'SELL TO MAGPIE','Sells only what you carry')}),
];`.replace('PX',process.env.PX||'430').replace('PY',process.env.PY||'640'))();
