// Writes each menu screen as an SVG with real text and boxes, which Figma imports as editable layers.
// node svg.js <out dir> <dir with bg_sell.jpg, bg_buy.jpg, bg_angle.jpg> <item art dir> <lucide icons dir>
const fs=require('fs'),S=require('./menu_spec.js'),[,,out,bg,art,luc]=process.argv;
const e=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const b64=(f,t)=>`data:image/${t};base64,`+fs.readFileSync(f).toString('base64');
const wrap=(s,w,z)=>{const L=[''];for(const x of s.split(' ')){const l=L[L.length-1];if((l+' '+x).length*z*.44>w&&l)L.push(x);else L[L.length-1]=l?l+' '+x:x}return L};
const h=o=>{
 if(o.k=='g'){const s=o.st?o.sw:0;return `<g id="${e(o.n||'Box')}" transform="translate(${o.x} ${o.y})">${o.fill=='none'&&!s?'':`<rect x="${s/2}" y="${s/2}" width="${o.w-s}" height="${o.h-s}" fill="${o.fill}" opacity="${o.op||1}"${s?` stroke="${o.st}" stroke-width="${s}"`:''}/>`}${o.c.map(h).join('')}</g>`}
 if(o.k=='t'){const a={LEFT:['start',0],CENTER:['middle',o.w/2],RIGHT:['end',o.w]}[o.al],ls=o.size*o.ls/100;
  return (o.h?wrap(o.s,o.w,o.size):[o.s]).map((l,i)=>`<text x="${o.x+a[1]}" y="${(o.y+o.size*(.96+i*1.2)).toFixed(1)}" text-anchor="${a[0]}" font-family="Roboto Condensed" font-weight="${o.wt}" font-size="${o.size}" letter-spacing="${ls.toFixed(2)}" fill="${o.col}">${e(l)}</text>`).join('')}
 if(o.k=='i')return `<image x="${o.x}" y="${o.y}" width="${o.w}" height="${o.h}" opacity="${o.op||1}" href="${b64(`${art}/${o.src}.png`,'png')}"/>`;
 if(o.k=='s'){const s=fs.readFileSync(`${luc}/${o.icon}.svg`,'utf8').replace(/<!--[^]*?-->/,'').replace(/<svg[^>]*>|<\/svg>/g,'');return `<g id="Icon ${o.icon}" transform="translate(${o.x} ${o.y}) scale(${o.w/24} ${o.h/24})" fill="none" stroke="${o.col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${s}</g>`}
 if(o.k=='p')return `<path transform="translate(${o.x} ${o.y})" d="M5 0h7l-5 14h-7z" fill="${o.col}" opacity="${o.op}"/>`;return ''};
S.forEach((s,i)=>fs.writeFileSync(`${out}/screen-${i+1}.svg`,`<svg xmlns="http://www.w3.org/2000/svg" width="1672" height="941" viewBox="0 0 1672 941"><image width="1672" height="941" href="${b64(`${bg}/bg_${s.bg}.jpg`,'jpeg')}"/>${s.ops.map(h).join('')}</svg>`));
