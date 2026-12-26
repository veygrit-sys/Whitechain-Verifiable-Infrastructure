"""Offline deck integrity, readability and evidence verification."""
from pathlib import Path
import hashlib,csv,fitz
from pptx import Presentation
root=Path(__file__).parent
with (root/'data/evidence-manifest.tsv').open() as f:
 for r in csv.DictReader(f,delimiter='\t'):
  b=(root/'data'/r['file']).read_bytes()
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'],r
for lang in ['EN','JA']:
 d=fitz.open(root/f'Whitechain_Round1_{lang}.pdf')
 pp=Presentation(root/f'Whitechain_Round1_{lang}.pptx')
 assert len(d)==len(pp.slides)==18
 for p in d:
  assert (p.rect.width,p.rect.height)==(960,540)
  assert len(p.get_text())>180 and '\ufffd' not in p.get_text()
  p.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False)
  for b in p.get_text('dict')['blocks']:
   for line in b.get('lines',[]):
    x0,y0,x1,y1=line['bbox'];assert 40<=x0<=x1<=929 and 0<=y0<=y1<=540
 for page,values in [(0,['$250k','$130k']),(1,['140','5,730','80.16%']),(6,['20.35%','10,735','8,550']),(7,['95.05%','80.16%','780','4,950']),(8,['8.99','6.64','1.28']),(9,['89.08%','0/28']),(10,['30.57','32.5','88.45','91.65'])]:
  for expected in values:assert expected in d[page].get_text(),(lang,page,expected)
 print(lang,'18 pages; 960x540; text bounds; key values; PPTX package: PASS')
print('9 source blob integrity checks: PASS')
