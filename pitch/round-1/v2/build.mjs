import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';
const root=path.dirname(new URL(import.meta.url).pathname);
const k=4/3;
for (const lang of ['EN','JA']) {
 const layout=JSON.parse(await fs.readFile(path.join(root,'layout_'+lang+'.json'),'utf8'));
 const p=Presentation.create({slideSize:{width:1280,height:720}});
 for (let i=0;i<layout.slides.length;i++) {
  const slide=p.slides.add();
  const meta=layout.manifest[i];
  const font=lang==='JA'?'Noto Sans CJK JP':'Inter';
  let j=0;
  for (const a of layout.slides[i]) {
   const position={left:a.x*k, top:a.y*k, width:a.w*k, height:a.h*k};
   if(a.kind==='rect') {
    if(a.w<=0||a.h<=0) continue;
    slide.shapes.add({name:'Editable exhibit '+(++j),geometry:'rect',position,fill:a.fill,line:{style:'solid',fill:a.stroke||'none',width:a.stroke?0.9:0}});
   } else {
    const role=a.y===53?'Title':a.y===132?'Subtitle':'Text '+(++j);
    const s=slide.shapes.add({name:role,geometry:'textbox',position,fill:'none',line:{style:'solid',fill:'none',width:0}});
    s.text=a.s;
    s.text.style={fontSize:a.size+'pt',typeface:font,bold:a.bold,color:a.c,verticalAlignment:'middle',alignment:'left',insets:0,wrap:'none',autoFit:'none'};
   }
  }
  slide.speakerNotes.text=[meta.title,'Sources',meta.source,'Research repository: https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/tree/a705adad6d0d6a8f87766d001fbd290501d7b3a0','Round 1 Notion source: https://app.notion.com/p/442fa69cde54819c8782c7dca69dc7a7'];
 }
 if(p.slides.items.length!==36)throw new Error('count');
 const file=await PresentationFile.exportPptx(p);
 await file.save(path.join(root,'Whitechain_Round1_v2_'+lang+'.pptx'));
 console.log(lang,p.slides.items.length);
}
