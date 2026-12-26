from pathlib import Path
import hashlib,csv,fitz,zipfile,re
root=Path(__file__).parent
with (root/'data/evidence-manifest.tsv').open() as f:
 rows=list(csv.DictReader(f,delimiter='\t'))
 for r in rows:
  b=(root/'data'/r['file']).read_bytes()
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'],r
print(len(rows),'source Git blob checks: PASS')
for lang in ['EN','JA']:
 stem=f'Whitechain_Round1_v2_{lang}'
 d=fitz.open(root/(stem+'.pdf'))
 with zipfile.ZipFile(root/(stem+'.pptx')) as z:
  assert z.testzip() is None
  assert len([x for x in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',x)])==36
 assert len(d)==36
 for i,p in enumerate(d):
  assert (p.rect.width,p.rect.height)==(960,540)
  assert len(p.get_text())>100 and '\ufffd' not in p.get_text(),(lang,i+1)
  p.get_pixmap(matrix=fitz.Matrix(.5,.5),alpha=False)
  for b in p.get_text('dict')['blocks']:
   for l in b.get('lines',[]):
    x0,y0,x1,y1=l['bbox']; assert 0<=x0<=x1<=960 and 0<=y0<=y1<=540,(lang,i+1,l['bbox'])
 alltext='\n'.join(p.get_text() for p in d)
 for v in ['6.64','89.08%','80.16%','95.05%','20.35%','0/28','10,000','11,100','102,250','85.56%','15.75','0/66','$130k','$250k']:
  assert v in alltext,(lang,v)
 print(lang,'36 pages, 960x540, text bounds, key values, rasterization, PPTX ZIP/slide count: PASS')
 lo=root/'.build/lo'/(stem+'.pdf')
 if lo.exists():
  o=fitz.open(lo);assert len(o)==36
  assert all(len(p.get_text())>100 for p in o)
  print(lang,'LibreOffice re-export: 36 pages with extractable text: PASS')
