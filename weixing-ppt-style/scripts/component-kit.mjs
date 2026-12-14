import fs from 'node:fs';
// Editable construction helpers. Read component-grammar.md before choosing a composition.
// For new slides use pageHeading, flowNode, figure and noteBox with a named profile. Legacy header is weekly.
// Geometry uses CSS px at 1280 x 720. Layout parameters are documented in the skill references.
export const C = {blue:'#1F497D',line:'#4472C4',deep:'#1D438F',light:'#EAF2FA',pale:'#F6F9FC',red:'#C00000',ink:'#202020',muted:'#657183',white:'#FFFFFF'};
export function shape(s,name,x,y,w,h,fill='none',stroke='none',lw=0,geometry='rect',extra={}) {
 return s.shapes.add({name,geometry,position:{left:x,top:y,width:w,height:h},fill,line:{fill:stroke,width:lw,style:'solid'},...extra});
}
export function text(s,str,x,y,w,h,size=24,color=C.ink,bold=false,align='left',extra={}) {
 const a=shape(s,str.slice(0,22),x,y,w,h);
 a.text=str;a.text.style={typeface:'微软雅黑',fontSize:size,color,bold,alignment:align,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:0,...extra};return a;
}
// Color bands are hard stops inside one native shape. Its single silhouette
// gives the band and body identical corners, one outline/shadow, and preserves
// PowerPoint's native connector sites. No rectangle overlays or white masks.
const cornerRadius = (w,h,r) => Math.max(0,Math.min(Number(r)||0,w/2,h/2));
function solidColor(fill) {
 if(fill==='none'||fill==='transparent'||fill?.type==='none')return C.white+'/0';
 if(typeof fill==='string'&&!/^(linear|radial)\(/.test(fill))return fill;
 if(fill?.type==='solid')return fill.color;
 if(fill?.type==='rgb'||fill?.type==='theme')return fill;
 throw new TypeError('Panel and conclusion bands require solid colors.');
}
function bandFill(band,body,fraction,angleDeg) {
 const start=solidColor(band),end=solidColor(body);
 if(fraction<=0)return {type:'solid',color:end};
 if(fraction>=1)return {type:'solid',color:start};
 const cut=Math.max(1,Math.min(99999,Math.round(fraction*100000)));
 return {type:'gradient',gradientKind:'linear',angleDeg,stops:[
  {offset:0,color:start},{offset:cut-1,color:start},
  {offset:cut,color:end},{offset:100000,color:end}]};
}
export function frame(s,name,x,y,w,h,{fill=C.white,stroke=C.line,dash=false,shadow=false,round=8,lw=1.3}={}) {
 const r=cornerRadius(w,h,round);
 return shape(s,name,x,y,w,h,fill,stroke,lw,r?'roundRect':'rect',{
  ...(r?{borderRadius:r}:{}),
  line:{fill:stroke,width:lw,style:dash?'dashDot':'solid'},
  ...(shadow?{shadow:typeof shadow==='string'?shadow:'2px 3px 5px #1F497D/12'}:{})});
}
export function strip(s,label,x,y,w,h=37,{fill=C.blue,size=23,color=C.white}={}) {
 shape(s,label+'条头',x,y,w,h,fill);return text(s,label,x+10,y,w-20,h,size,color,true,'center');
}
export function panel(s,label,x,y,w,h,opts={}) {
 const {headerHeight=38,headerFill=C.blue,headerColor=C.white,size=23,fill=C.white,stroke=C.line,dash=false,shadow=true,round=8,lw=1.3}=opts;
 const hh=Math.max(0,Math.min(h,headerHeight));
 const f=frame(s,label+'图文组合框',x,y,w,h,{fill:bandFill(headerFill,fill,hh/h,90),stroke,lw,dash,shadow,round});
 if(label&&w>20&&hh>0){
   labelShape(shape(s,opts.headingName||label.slice(0,22),x+10,y,w-20,hh),label,{size,color:headerColor,bold:true});
 }
 return f;
}
export function hanging(s,label,x,y,w,h,opts={}) {
 const {tagWidth=250,tagHeight=36,tagColor=C.blue,tagPt=16,tagRadius=6,headingName,...border}=opts;
 const tw=Math.min(w-12,tagWidth);
 if(tw<24||tagHeight<=0||h<tagHeight||w<=0)throw new RangeError('Provide a wider or taller group');
 const f=frame(s,label+'分组',x,y,w,h,{fill:'none',dash:true,lw:2.5,...border});
 const tag=frame(s,headingName||label+'悬挂标签',x+(w-tw)/2,y-tagHeight/2,tw,tagHeight,{fill:tagColor,stroke:'none',lw:0,round:tagRadius});
 labelShape(tag,label,{size:tagPt*4/3,color:C.white,bold:true});return f;
}
export function arrow(s,x,y,w,h,dir='right',color=C.deep){
 return shape(s,'阶段渐变箭头',x,y,w,h,{type:'gradient',gradientKind:'linear',angleDeg:dir==='down'?90:0,stops:[{offset:0,color:color+'/0'},{offset:70000,color},{offset:100000,color}]},'none',0,dir==='down'?'downArrow':'rightArrow');
}
export function connect(s,from,to,{fromSide='right',toSide='left',kind='straight',color=C.line,width=2,end=true,start=false,dashed=false}={}) {
 const line=s.shapes.connect(from,to,{kind,fromSide,toSide,line:{fill:color,width,style:dashed?'dash':'solid'},head:{type:start?'triangle':'none',width:'med',length:'med'},tail:{type:end?'triangle':'none',width:'med',length:'med'}});line.bringToFront();return line;
}
export function node(s,label,x,y,w,h,{fill=C.white,size=22,stroke=C.line,bold=false}={}) {
 const a=frame(s,label,x,y,w,h,{fill,stroke,round:5,lw:1.25});text(s,label,x+7,y+4,w-14,h-8,size,C.ink,bold,'center');return a;
}
export function header(s,title,sub,n,{project="",footer=""}={}){
 s.background.fill=C.white;
 text(s,title,24,13,1030,58,44,C.blue,true,'left',{typeface:'黑体'});
 text(s,project,1065,29,187,30,18,C.blue,true,'right');
 shape(s,'页眉分隔',23,81,1233,2,C.line);
 shape(s,'菱形主题',38,111,14,14,C.deep,'none',0,'diamond');
 text(s,sub,64,94,1180,45,28,C.blue,true);
 text(s,footer,30,687,700,22,15,C.muted);
 text(s,String(n).padStart(2,'0'),1205,682,45,30,20,C.blue,true,'right');
}
export function conclusion(s,label,body,y=627,opts={}){
 const {x=38,w=1204,h=51,labelWidth=131,fill=C.light,stroke='#B6CAE5',round=6,lw=.8,shadow=false,labelFill=C.blue,labelColor=C.white,size=22,bodySize=23,bodyColor=C.blue}=opts;
 const left=Math.max(0,Math.min(w,labelWidth));
 const f=frame(s,'页底结论',x,y,w,h,{fill:bandFill(labelFill,fill,left/w,0),stroke,round,lw,shadow});
 if(label&&left>20)text(s,label,x+10,y,left-20,h,size,labelColor,true,'center');
 if(body&&w-left>38&&h>4)text(s,body,x+left+18,y+2,w-left-38,h-4,bodySize,bodyColor,true);return f;
}
export function image(s,path,x,y,w,h,alt){
 const bytes=fs.readFileSync(path);
 const png=bytes.subarray(0,8).toString('hex')==='89504e470d0a1a0a';
 const jpg=bytes.subarray(0,3).toString('hex')==='ffd8ff';
 if(!png&&!jpg)throw new Error('Expected PNG or JPEG bytes. Inspect or convert the source file before embedding.');
 return s.images.add({blob:new Uint8Array(bytes),contentType:png?'image/png':'image/jpeg',fit:'contain',position:{left:x,top:y,width:w,height:h},alt});
}

// All geometry and numeric type sizes below use CSS pixels on a 1280 x 720 canvas.
export const profiles = {
 weekly:   {blue:'#1F497D',line:'#4472C4',pale:'#EEF4FA',font:'微软雅黑',title:'黑体',pt:33},
 research: {blue:'#1D438F',line:'#1D438F',pale:'#DAEAF7',font:'微软雅黑',title:'微软雅黑',pt:28},
 banner:   {blue:'#003986',line:'#0070C0',pale:'#D6ECFA',font:'微软雅黑',title:'微软雅黑',pt:28},
 classic:  {blue:'#005DA2',line:'#397FAF',pale:'#EAF2F8',font:'微软雅黑',title:'微软雅黑',pt:36}
};
const px = pt => pt*4/3;
function family(id) {
 if(!Object.hasOwn(profiles,id)) throw new Error('Choose a named style family');
 return profiles[id];
}
function labelShape(a,label,{size=20,color=C.ink,bold=false,align='center',font='微软雅黑',insets=0}={}){
 a.text=label;
 a.text.style={typeface:font,fontSize:size,color,bold,alignment:align,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets};
 return a;
}
function gradient(start,end,angleDeg=0){
 return {type:'gradient',gradientKind:'linear',angleDeg,stops:[{offset:0,color:start},{offset:100000,color:end}]};
}
function heading(s,name,label,x,y,w,h,size,color,font) {
 const a=shape(s,name,x,y,w,h);
 return labelShape(a,label,{size,color,font,bold:true,align:'left'});
}
// Returns the available body rectangle. Topic bands are optional and belong to the selected family.
export function pageHeading(s,profile,{title,section='',topic='',index='',titleFont,sectionWidth=366,titlePt,bannerLabelWidth=132}={},slot=null) {
 const p=family(profile),font=titleFont||p.title;
 if(!title) throw new Error('A page heading requires a title');
 if(!slot)s.background.fill=C.white;
 const put=(role,title,text,x,y,w,h,size,color,font,alignment='left')=>{
   if(!slot) return labelShape(shape(s,title,x,y,w,h),String(text),{size,color,font,bold:true,align:alignment});
   return slot(role,{name:title, type:role==='title'?'title':'body',
     position:{left:x,top:y,width:w,height:h},
     style:{typeface:font,fontSize:size,color,bold:true,alignment,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:0}});
 };
 let y=96;
 if(profile==='banner') {
   shape(s,'页眉横幅',0,0,1280,80,gradient('#004D9D','#002657',90));
   shape(s,'横幅下沿',0,80,1280,3,'#1CA6D7');
   put('title','Title',title,40,8,1200,64,px(titlePt||p.pt),C.white,font);
   if(topic) {
     if(bannerLabelWidth<75||bannerLabelWidth>320)throw new RangeError('Adjust the banner label width');
     frame(s,'本页总述',40,104,1200,86,{fill:bandFill('#BF1416','#FFFFFF',bannerLabelWidth/1200,0),stroke:'#C7D2DB',lw:1,round:3,shadow:!slot});
     put('section','总述题签',section||'要点',43,105,bannerLabelWidth-6,84,26,C.white,p.font,'center');
     put('topic','Subtitle',topic,55+bannerLabelWidth,105,1169-bannerLabelWidth,84,px(18),C.ink,p.font);y=211;
   } else {y=107;}
 } else if(profile==='research') {
   let x=42;
   if(section){
     if(sectionWidth<90||sectionWidth>740)throw new RangeError('Adjust the section width');
     shape(s,'章节底',0,0,sectionWidth,75,gradient(C.white,p.pale));
     put('section','章节',section,39,2,sectionWidth-48,70,px(27),p.blue,p.font);
     shape(s,'章节分隔',sectionWidth,0,1.5,76,p.line);
     x=sectionWidth+25;
   }
   put('title','Title',title,x,2,1245-x,70,px(titlePt||p.pt),p.blue,font);
   shape(s,'页眉下沿',0,75,1280,2.5,p.blue);
   if(topic) {
     shape(s,'课题横带',0,78,1280,55,p.blue);
     if(index) {
       shape(s,'课题号底',0,78,214,55,gradient(p.blue,'#0070C0'),'none',0,'homePlate');
       put('index','课题号',index,0,78,190,55,30,C.white,p.font,'center');
     }
     put('topic','Subtitle',topic,index?232:41,78,index?1016:1200,55,px(24),C.white,p.font);
     y=154;
   }
 } else {
   const x=profile==='classic'?48:24;
   put('title','Title',title,x,7,1250-x,66,px(titlePt||p.pt),p.blue,font);
   shape(s,'页眉下沿',x,79,1280-2*x,3,gradient(p.blue,profile==='classic'?'#FFFFFF':'#9AB5D3'));
   if(topic){
     if(profile==='weekly'){
       shape(s,'主题菱形',42,112,16,16,p.blue,'none',0,'diamond');
       put('topic','Subtitle',topic,72,94,1160,52,px(23),p.blue,p.font);
     } else {
       frame(s,'总述托底',48,106,1184,60,{round:1,lw:0.7,fill:'#F7FAFC',stroke:p.line});
       if(section) {
         shape(s,'总述题签底',36,91,186,44,p.blue,'none',0,'parallelogram');
         put('section','总述题签',section,50,91,158,44,23,C.white,p.font,'center');
       }
       put('topic','Subtitle',topic,section?235:62,107,section?980:1150,58,px(18),C.ink,p.font);
     }
     y=profile==='weekly'?163:186;
   }
 }
 const margin=profile==='classic'?48:40;
 return {x:margin,y,w:1280-2*margin,h:684-y};
}

// Optional adapters let the host application use master/layout slots for recurring text.
// Call once per layout. Pass the same heading roles for all slides on that layout.
export function definePageHeading(layout,profile,fields,defineLayoutSlot,{firstIndex=0}={}) {
 if(typeof defineLayoutSlot!=='function')throw new TypeError('Supply the host layout slot function');
 const slots={};
 const B=pageHeading(layout,profile,fields,(key,spec)=>{
   slots[key]=defineLayoutSlot(layout,{...spec,index:firstIndex+Object.keys(slots).length});
 });
 return {B,slots,profile};
}
export function fillPageHeading(slide,shared,values,fillLayoutSlot){
 if(typeof fillLayoutSlot!=='function')throw new TypeError('Supply the host slide slot function');
 const keys=Object.keys(shared.slots);
 for(const key of keys){
   if(values[key]==null || !String(values[key]).trim())throw new Error('Missing heading text: '+key);
 }
 for(const key of keys)fillLayoutSlot(slide,shared.slots[key],String(values[key]));
 return shared.B;
}
export function zone(body,box) {
 const [x,y,w,h]=box;
 if(![x,y,w,h].every(Number.isFinite)||x<0||y<0||w<=0||h<=0||x+w>100||y+h>100)throw new RangeError('Expected content-relative percentages');
 return [body.x+x*body.w/100,body.y+y*body.h/100,w*body.w/100,h*body.h/100];
}
// The image and caption share a frame; return its content rectangle for callouts.
export function figure(s,profile,{name,title='',path,alt,caption='',box,headerHeight=38,captionHeight=35,pad=9}){
 const [x,y,w,h]=box, p=family(profile), light=profile==='classic'||profile==='weekly';
 const hh=title?headerHeight:0, ch=caption?captionHeight:0;
 const area=[x+pad,y+hh+pad,w-2*pad,h-hh-ch-2*pad];
 if(Math.min(area[2],area[3])<=0) throw new RangeError('No room for the figure');
 const wrap=frame(s,name,x,y,w,h,{round:light?5:1,stroke:profile==='weekly'?'#B8C9D7':p.line,
    fill:hh?bandFill(light?p.pale:p.blue,C.white,hh/h,90):C.white,lw:profile==='classic' ? 0.67 : 1,shadow:profile==='weekly'});
 if(title)labelShape(shape(s,'Panel heading',x+6,y,w-12,hh),title,{size:px(16),font:p.font,color:light?p.blue:C.white,bold:true});
 const photo=image(s,path,...area,alt||caption||title||name);
 if(caption)labelShape(shape(s,name+'图注',x+7,y+h-ch-3,w-14,ch),caption,{size:px(14),color:C.ink,font:p.font});
 return {wrap,photo,area};
}
export function noteBox(s,profile,{name,index,title,detail,box,headH=34}) {
 const p=family(profile),[x,y,w,h]=box;
 if(h<headH+18||w<95)throw new RangeError('Note box too small');
 const wrap=frame(s,name,x,y,w,h,{fill:'#FFFFFF',lw:1,stroke:p.line,round:0});
 shape(s,name+'题带',x+1,y+1,w-2,headH,gradient(p.pale,'#FFFFFF'));
 const badge=labelShape(shape(s,name+'序号',x-15,y+1,headH,headH,p.blue,'none',0,'ellipse'),String(index),{color:C.white,size:px(16),bold:true});
 heading(s,'Panel heading',title,x+headH-6,y+1,w-headH,headH,px(16),p.blue,p.font);
 const body=labelShape(shape(s,name+'说明',x+15,y+headH+4,w-25,h-headH-9),detail,{size:px(14),font:p.font,align:'left'});
 return {wrap,badge,body};
}
export function flowNode(s,profile,{name,label,box,kind='step',pt=15}) {
 const p=family(profile),[x,y,w,h]=box;
 const styles={step:['rect','#FFFFFF',C.ink],choice:['diamond',p.pale,p.blue],product:['rect',p.pale,p.blue],primary:['roundRect',p.blue,C.white],data:['can',p.pale,p.blue]};
 if(!Object.hasOwn(styles,kind)) throw new Error('Unknown node type');
 const [geometry,fill,color]=styles[kind];
 const node=shape(s,name,x,y,w,h,fill,p.line,1.2,geometry,geometry==='roundRect'?{borderRadius:6}:{});
 return labelShape(node,label,{size:px(pt),font:p.font,color,bold:kind!=='step',insets:kind==='choice'?0:4});
}
