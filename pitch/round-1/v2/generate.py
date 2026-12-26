"""Build editable PPTX and vector PDF from one layout and the bundled evidence.
Requires Python 3, PyMuPDF, fonttools; Noto Sans CJK JP and Inter.
"""
from pathlib import Path
import json,csv,statistics,math,re,sys
import fitz
from fontTools.ttLib import TTCollection
from fontTools import subset
ROOT=Path(__file__).resolve().parent
D=ROOT/'data'
OUT=ROOT
W,H=960,540
NAVY='#101F30'; INK='#152B3D'; TEAL='#007C68'; GREEN='#08A687'; MINT='#77E5BD'; PAPER='#F3F7F6'; WHITE='#FFFFFF'; MUTED='#50657A'; LINE='#DCE5E5'; GOLD='#B66B13'; AMBER='#FFF0D9'; SOFT='#DFF4ED'; SLATE='#9AACB9'; MID='#C9DBDD'
R5='research/verification/wc20-r5/'
R6='research/verification/wc20-r6/'
PIN6='65100bf57f0f3d2b4016e41617e83e8434f0abe7'
SDK='sdk/evidence/'
PIN='a705adad6d0d6a8f87766d001fbd290501d7b3a0'
BASE='https://github.com/veygrit-sys/Whitechain-Verifiable-Infrastructure/blob/'+PIN+'/'
raw=[]
for cohort in ['quiet','active']:
 for line in (D/f'r5-{cohort}.jsonl').read_text().splitlines():
  obj=json.loads(line)
  for engine in ['python','rust','fast','fw','fs']:
   t,r=obj['median'][engine];raw.append(dict(cohort=cohort,repeat=obj['repeat'],engine=engine,ms=t,rss_kib=r))
active=[d for d in raw if d['cohort']=='active' and d['repeat']==10]
sdk=json.loads((D/'r5-sdk.json').read_text())
times={e:statistics.median(x['ms'] for x in sdk['times'] if x['engine']==e) for e in ['python','rust','wasm','simd']}
pairs=[]
for line in (D/'r5-pairs.log').read_text().splitlines():
 if line.startswith('1 99 '):
  _,_,n,full,delta,_=map(int,line.split());pairs.append(('quiet',n,full,delta))
for line in (D/'r5-active.log').read_text().splitlines():
 if line.startswith('pairs changed full delta reduction 780 '):
  n,_,full,delta,_=line.split()[-5:];pairs.append(('active',int(n),int(full),int(delta)))
shared=json.loads((D/'alpha-benchmark.json').read_text())['sizes']
fund=[130,50,40,30]
budgets=[45,40,35,40,30,25,20,15]
assert sum(fund)==sum(budgets)==250
# Machine-readable graph data, exact source precision where available.
rows=[]
def record(chart,label,series,value,unit,source,scope='measured'):
 rows.append([chart,label,series,value,unit,R5+source if source.startswith(('bench','active','pairs','sdk.json','long','status','README')) else source,scope])
for d in raw:
 key=f"{d['cohort']} x{d['repeat']}";src='active.jsonl' if d['cohort']=='active' else 'bench.jsonl'
 record('decoder',key,d['engine'],d['ms'],'ms',src);record('rss',key,d['engine'],d['rss_kib'],'KiB',src)
for e,v in times.items():record('sdk','quiet single full packet',e,v,'ms','sdk.json')
for c,n,f,d in pairs:
 for s,v,u in [('pairs',n,'count'),('full',f,'B'),('delta',d,'B'),('reduction',100*(1-d/f),'%')]:record('cross-root',c,s,v,u,'pairs.log' if c=='quiet' else 'active.log')
for s in shared:
 for k in ['shared_bytes','separate_bytes','reduction_pct','accounts','paths']:record('shared',s['network'],k,s[k],'%' if k=='reduction_pct' else 'B' if 'bytes' in k else 'count',SDK+'benchmark.json')
for i,v in enumerate(fund):record('funding',f'M{i+1}','request',v*1000,'USD','Notion Round 1','proposed')
for label,v in zip(['state proofs','recovery','RPC','Rust/WASM/SDK','formal','security','benchmark','documentation'],budgets):record('budget',label,'allocation',v*1000,'USD','Notion Round 1','proposed')
alpha=json.loads((D/'alpha-benchmark.json').read_text())['summary']
for a in alpha:
 for k,u in [('p50_ms','ms'),('p95_ms','ms'),('median_rss_kib','KiB')]:record('alpha-engine',f"repeat {a['repeat']}",a['engine']+' '+k,a[k],u,SDK+'benchmark.json')
for s,v,u in [('pairs',20,'count'),('full',88766,'B'),('delta',11450,'B'),('reduction',100*(1-11450/88766),'%')]:record('cross-root','active immediate subset',s,v,u,'active.log')
for lab,v in [('Node groups pass',12),('direct fault cases rejected',12),('mainnet nonempty subsets',15),('earlier Lean abstract lemmas',20)]:record('alpha-status',lab,'count',v,'count','sdk/AUDIT.md')
for label,v in [('block summaries',1000),('links',999),('quiet roots',100),('active roots',40),('account paths',280),('storage paths',140),('RPC proof responses',280),('full headers',100),('changes in active pairs',776),('distinct active answers',36),('immediate pairs',20),('native simultaneous pass',0),('paired trials per baseline',28),('fee matches',20),('older root checks',10),('Lean declarations',5),('research tasks',600),('coverage rows',86)]:record('corpus',label,'count',v,'count','README.md')
for label in ['valid cache','absent','wrong root','truncated']:record('recovery',label,'cases',2500,'count','README.md')
for line in (D/'r5-long.log').read_text().splitlines():
 p=line.split();record('long','R4' if p[0].startswith('r4') else 'R5','elapsed',float(p[-2])/1000,'s','long.log');record('long','R4' if p[0].startswith('r4') else 'R5','rss',int(p[-1]),'KiB','long.log')
for label,v,unit in [('speed',2,'x'),('RSS reduction',75,'%'),('shared bytes reduction',15,'%'),('finite correctness',100,'%')]:record('gates',label,'target',v,unit,'Notion Round 1','proposed')
# Additional plotted and illustrative inputs for revision 2.
for obj in [json.loads(x) for x in (D/'r5-active.jsonl').read_text().splitlines()]:
 if obj['repeat']==10:
  for eng in ['python','rust','fast','fw','fs']:
   vals=sorted(x[0] for x in obj['samples'][eng])
   for i,v in enumerate(vals):record('active latency raw',eng,'sorted sample '+str(i+1),v,'ms','active.jsonl')
   record('active latency',eng,'p50',statistics.median(vals),'ms','active.jsonl','derived')
   record('active latency',eng,'observed max',max(vals),'ms','active.jsonl','derived')
for cap,num in [(1,992816),(16,885043),(140,140)]:
 record('LRU',str(cap),'miss',num,'count',R5+'replay.log')
 record('LRU',str(cap),'logical requests',1000000,'count',R5+'replay.log')
for lab,a,b in [('block summaries',1000,10000),('proof paths',420,10000),('within cohort pairs',5730,100000),('WBT-specific checks',None,1000),('partial local/super root vs L1/L2 outputs',10,100)]:
 if a is not None:record('scale goal',lab,'verified or partial',a,'count',R5+'README.md')
 record('scale goal',lab,'target',b,'count','user proposed scope','proposed')
for label,val in [('monthly eligible pairs',1000000),('transfer USD per GB',0.1),('full GB per month',3462738/780/1000),('delta GB per month',687000/780/1000),('transfer USD saved per month',(3462738-687000)/780/1000*0.1),('baseline hours',40),('pilot hours',24),('hours saved',16),('hours saved percent',40)]:
 record('illustrative economics',label,'scenario',val,'mixed; see label','Illustrative proposal; not measured','assumption')
for label,val in zip(['core SDK/native','proof/recovery','evidence/benchmark','formal design','security/integration','documentation'],[45000,25000,20000,15000,15000,10000]):
 record('M1 estimate',label,'allocation',val,'USD','Illustrative initial allocation','proposed')
for label,val in [('narrow pilot',50000),('initial tranche',130000),('full proposal',250000)]:record('scope options',label,'amount',val,'USD','Notion Round 1 / negotiated scenarios','proposed')
for lab,v in [('linked summaries',10000),('parent links',9999),('recomputed headers',550),('proof roots',500),('proof paths',11100),('contract accounts',7),('pairs',102250),('wide pairs',101025),('mixed pairs',1225),('changed pairs',49734),('paid receipts',1000),('older partial outputs',100),('joint passes',0),('joint trials',66),('related IDs',68),('Lean declarations',12),('finite receipt checks',10)]:
 record('R6 corpus',lab,'count',v,'count',R6+'README.md')
for lab,n,f,d in [('wide',101025,2539849944,44987675),('mixed',1225,13155530,1899909)]:
 for series,v,u in [('pairs',n,'count'),('full',f,'B'),('delta',d,'B'),('reduction',100*(1-d/f),'%')]:record('R6 delta',lab,series,v,u,R6+'README.md')
for lab,n,sp,mem in [('active',1,1.36,.48),('active',16,7.75,4.95),('active',40,15.75,5.36),('wide',1,1.30,.64),('wide',16,5.39,-2.06),('wide',40,9.13,-7.46),('mixed',1,1.26,.46),('mixed',16,6.95,.72),('mixed',50,15.08,-.42),('active chunk8',40,9.46,2.19),('wide chunk8',40,6.55,2.64)]:
 for series,v,u in [('speed',sp,'x'),('RSS saving',mem,'%')]:record('R6 batch SDK',lab+' '+str(n),series,v,u,R6+'README.md')
with (D/'chart-data.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['chart','label','series','value','unit','source_path','status']);w.writerows(rows)

def col(c):return tuple(int(c[i:i+2],16)/255 for i in (1,3,5))
def loc(en,ja):return ja if LANG=='JA' else en
def fp(bold):
 if LANG=='JA':
  return 'jbold' if bold else 'jreg'
 return 'ibold' if bold else 'ireg'
def wrap(s,width,size,bold=False):
 f=fonts[fp(bold)]
 result=[]
 for para in str(s).split('\n'):
  chunks=re.findall(r'[\x00-\x7f]+|[^\x00-\x7f]',para) if LANG=='JA' else [para]
  tokens=[]
  for c in chunks:
   tokens.extend(re.findall(r'\S+\s*|\s+',c) if LANG=='EN' or c.isascii() else [c])
  line=''
  for tok in tokens:
   if line and f.text_length(line+tok,fontsize=size)>width:
    result.append(line.rstrip());line=tok.lstrip()
   else:line+=tok
  result.append(line.rstrip())
 return result
def rect(x,y,w,h,fill,stroke=None):
 p.draw_rect(fitz.Rect(x,y,x+w,y+h),color=col(stroke) if stroke else None,fill=col(fill),width=.7)
 ops[-1].append({'kind':'rect','x':x,'y':y,'w':w,'h':h,'fill':fill,'stroke':stroke})
def line(x,y,x2,y2,c=LINE,th=1):
 p.draw_line((x,y),(x2,y2),color=col(c),width=th)
 # avoid connectors: use thin rectangles for horizontal and vertical only
 if y==y2:rect(x,y,x2-x,th,c)
 elif x==x2:rect(x,y,th,y2-y,c)
def tx(x,y,w,s,size=18,c=INK,bold=False,maxh=None):
 lines=wrap(s,w,size,bold);lh=size*1.26
 if maxh is not None and len(lines)*lh>maxh+.1: raise ValueError(f'{LANG} slide {len(doc)} overflow {s[:70]} ({len(lines)*lh:.0f}>{maxh})')
 if y+len(lines)*lh>H-1:raise ValueError(f'page overflow {s}')
 for i,st in enumerate(lines):
  if not st:continue
  p.insert_text((x,y+size+i*lh),st,fontname=fp(bold),fontsize=size,color=col(c))
  ops[-1].append({'kind':'text','x':x,'y':y+i*lh,'w':w+2,'h':lh+2,'s':st,'size':size,'c':c,'bold':bold})
 return y+len(lines)*lh
def page(section,title,sub='',source='',dark=False):
 global p
 p=doc.new_page(width=W,height=H);ops.append([]);manifest.append(dict(section=section,title=title,subtitle=sub,source=source))
 for k,f in fonts.items():p.insert_font(fontname=k,fontbuffer=f.buffer)
 rect(0,0,W,H,NAVY if dark else WHITE)
 rect(0,0,12,H,GREEN)
 cc=WHITE if dark else INK
 tx(46,23,850,section.upper(),12,MINT if dark else TEAL,True,maxh=19)
 tx(46,53,868,title,30,cc,True,maxh=77)
 if sub:tx(46,132,865,sub,15,'#B7C9D3' if dark else MUTED,maxh=42)
 line(46,500,914,500,'#355166' if dark else LINE)
 tx(46,507,790,source,9,'#A8BCC8' if dark else MUTED,maxh=26)
 tx(868,505,48,f'{len(doc):02d}/36',11,MINT if dark else TEAL,True)
 if PIN[:8] in source:
  match=re.search(r'(?:Source: |出典: )([^ ·]+)',source)
  path=match.group(1) if match else ''
  url=BASE+path if path.startswith(('research/','sdk/','README.md')) else BASE+'README.md'
  p.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(46,505,837,534),'uri':url})
def kpi(x,y,w,value,label,detail='',dark=False):
 rect(x,y,w,148,'#1E374A' if dark else PAPER)
 rect(x,y,4,148,GREEN)
 tx(x+16,y+12,w-32,value,39,MINT if dark else TEAL,True,maxh=53)
 tx(x+16,y+66,w-32,label,16,WHITE if dark else INK,True,maxh=42)
 if detail:tx(x+16,y+108,w-32,detail,11,'#C5D5DD' if dark else MUTED,maxh=32)
def box(x,y,w,h,title,body,tag=None):
 rect(x,y,w,h,PAPER,LINE)
 if tag:tx(x+14,y+10,w-28,tag,11,TEAL,True,maxh=16)
 ty=y+29 if tag else y+12
 tx(x+14,ty,w-28,title,17,INK,True,maxh=44)
 tx(x+14,ty+46,w-28,body,13,MUTED,maxh=h-(ty-y)-48)
def note(text,y=447,c=SOFT,color=TEAL):
 rect(46,y,868,44,c);tx(59,y+7,840,text,13,color,True,maxh=35)
def bars(x,y,w,items,maxval,unit='',row=48,labelw=170):
 for i,(lab,val,color) in enumerate(items):
  yy=y+i*row
  tx(x,yy+8,labelw-8,lab,15,INK,True,maxh=36)
  rect(x+labelw,yy+10,w-labelw-104,18,PAPER)
  rect(x+labelw,yy+10,(w-labelw-104)*val/maxval,18,color)
  tx(x+w-98,yy+6,98,f'{val:,.2f}'.rstrip('0').rstrip('.')+unit,15,INK,True,maxh=26)
def cards(items,y=192,h=224):
 gap=12;w=(868-gap*(len(items)-1))/len(items)
 for i,(a,b,t) in enumerate(items):box(46+i*(w+gap),y,w,h,a,b,t)
def src6(s):return ('Source: ' if LANG=='EN' else '出典: ')+R6+s+' · '+PIN6[:8]
def src(s):return 'Source: '+s+' · '+PIN[:8] if LANG=='EN' else '出典: '+s+' · '+PIN[:8]
exec((ROOT/"extra.py").read_text())

def deck():
 # 1 — deliberately minimal cover, proposal rather than official branding.
 page(loc('HUSKY LLC / INDEPENDENT PROPOSAL','HUSKY合同会社 / 独立提案'),loc('Whitechain','Whitechain'),'',loc('Private review draft · 26 Dec 2026 · Independent, not official Whitechain / WhiteBIT software','非公開審査用 · 2026年12月26日 · Whitechain / WhiteBIT公式製品ではない'),True)
 tx(46,115,866,loc('Verifiable infrastructure','検証可能なインフラ基盤'),45,WHITE,True,maxh=65)
 tx(46,188,860,loc('Technical partnership proposal / Round 1','技術パートナーシップ提案 / 第1回'),22,MINT,True)
 tx(46,235,740,loc('State proofs. Lightweight recovery. Read-only SDK.\nEvidence first; verified trust boundaries.','状態証明・軽量復帰・読取専用SDK。\n検証結果を起点に、信頼境界を明確化。'),22,'#D2E2E7',maxh=70)
 kpi(46,333,278,'$250k',loc('Total grant requested','助成申請総額'),loc('Proposed, not approved','提案額・未承認'),True)
 kpi(341,333,278,'$130k',loc('Initial tranche requested','初回受取希望額'),loc('52% of total','総額の52%'),True)
 kpi(636,333,278,loc('6–9 mo.','6–9か月'),loc('Delivery programme','開発・検証期間'),loc('Solo-led development','単独開発を主軸'),True)
 # 2
 page(loc('01 / Executive summary','01 / 要旨'),loc('Evidence is already tangible','技術成果を数値で示せる段階'),loc('Latest R6 evidence: larger mainnet corpus and offline batch SDK candidate.','最新R6：メインネット実証拡大とオフラインバッチSDK候補。'),src6('README.md'))
 kpi(46,187,278,'10,000',loc('Linked block summaries','連続ブロック概要'),loc('550 headers recomputed','550ヘッダー再計算'))
 kpi(341,187,278,'85.56%',loc('Mixed cohort P-byte saving','混合群P容量削減'),loc('1,225 changed pairs','全1,225ペアで状態変化'))
 kpi(636,187,278,'15.75×',loc('Offline SDK batch speed','オフラインSDKバッチ速度'),loc('40 active rows vs alpha','変動40行・alpha比'))
 tx(46,358,868,loc('11,100 proof paths · 102,250 pairs · 1,000 paid receipts · 100 older output checks','11,100証明経路 · 102,250ペア · 有料取引1,000件 · 旧出力100件照合'),18,INK,True,maxh=52)
 note(loc('Separate cohorts. No independent finality; joint 20×/90% target: 0/66 offline SDK trials.','別々の観測群。独立確定性なし。20倍・90%同時目標はSDK試験0/66。'))
 # 3
 page(loc('02 / Challenge & fit','02 / 課題と適合性'),loc('Reduce verification cost, not trust','信頼性を落とさず検証コストを削減'),loc('Ethereum-compatible L2; prior research is a starting point, not proof of transfer.','Ethereum互換L2。先行研究を再利用するが、その成果の自動移転は主張しない。'),src('README.md · sdk/AUDIT.md'))
 cards([(loc('Proof duplication','証明の重複'),loc('Repeated paths inflate payload and computation. Reuse common P packet nodes.','共通経路が通信量と計算量を増やす。Pパケットで共通ノードを再利用。'),'Ethereum'),(loc('Interrupted clients','通信中断と復帰'),loc('Distinguish absent, stale and committed states; recover against an explicit root.','未取得・古い状態・コミット済み状態を区別し、明示ルートで復帰。'),'Ethereum'),(loc('Network boundaries','ネットワーク境界'),loc('Read-only chain-specific RPC; separate chain contexts and proof inputs.','読取専用RPCとチェーンごとの文脈分離。証明入力を明示。'),'BNB Chain'),(loc('Trust boundary','信頼境界'),loc('Whitechain-specific commitment and settlement verification remains a separate task.','Whitechain固有のコミットメント・決済確定性の検証は独立課題。'),'Whitechain')],h=228)
 note(loc('Target users: wallet, infrastructure, exchange reconciliation and dApp developers.','対象：ウォレット、インフラ、取引所照合、dApp開発者。'))
 # 4
 page(loc('03 / Architecture','03 / アーキテクチャ'),loc('A modular, fail-closed pipeline','境界を明示したモジュール型基盤'),loc('Read-only proof acquisition, reconstruction and verification; no signing or broadcasts.','読取専用の取得・復元・検証。署名・送金・ブロードキャストなし。'),src('sdk/README.md · sdk/AUDIT.md'))
 items=[(loc('RPC adapter','RPCアダプター'),loc('TS / chain ID / pinned block','TS / chain ID / 指定ブロック')),(loc('Proof packet','証明パケット'),loc('Shared P + root-bound decode','共有P + ルート指定復号')),(loc('Verifier','検証エンジン'),loc('Python reference / Rust / WASM','Python基準 / Rust / WASM')),(loc('Recovery / SDK','復帰 / SDK'),loc('Cache / fallback / typed API','キャッシュ / フォールバック / API'))]
 for i,(a,b) in enumerate(items):
  x=46+222*i;box(x,206,202,154,a,b,f'0{i+1}')
  if i<3:tx(x+204,257,18,'›',22,TEAL,True)
 rect(46,376,868,53,AMBER);tx(59,383,840,loc('External authenticated commitment gate → caller-provided root. A valid proof does not itself establish L1/L2 finality.','外部の認証済みコミットメント → 呼出側が指定するルート。証明の妥当性だけではL1/L2確定性を保証しない。'),15,GOLD,True,maxh=44)
 note(loc('Next: authenticate commitments, harden parsing and durable state, then assess deployment readiness.','次段階：コミットメント認証、パーサー・永続状態の堅牢化、導入可否の評価。'))
 # 5
 page(loc('04 / SDK alpha','04 / SDK alpha'),loc('A working initial SDK, not a concept','構想だけでなく初期SDKが動作'),loc('Private v0.1.0-alpha.1 · Node 24 TypeScript, Python, Rust and WASM.','非公開 v0.1.0-alpha.1 · Node 24 TypeScript、Python、Rust、WASM。'),src('sdk/README.md · sdk/AUDIT.md'))
 kpi(46,183,278,'12/12',loc('Node test groups passed','Nodeテスト群が成功'),loc('Runtime; mock network','実行時・模擬通信'))
 kpi(341,183,278,'12/12',loc('Native/WASM fault controls','native/WASM異常系'),loc('Rejected; no output','拒否・出力なし'))
 kpi(636,183,278,'15/15',loc('Mainnet account subsets','mainnetアカウント部分集合'),loc('Python & Rust','Python・Rust'))
 tx(46,351,420,loc('Available: RPC adapter, proof packing, decode, recovery, runnable example and instructions.','実装済：RPC、パック、復号、復帰、実行可能サンプル・導入文書。'),16,INK,True,maxh=86)
 tx(492,351,422,loc('Pending: static TS type check, durable storage, authenticated L1/L2 commitments and production-grade errors.','未完了：TS静的型検査、永続化、L1/L2コミットメント認証、製品レベルのエラー処理。'),16,MUTED,maxh=86)
 note(loc('The alpha reuses pinned Ethereum codec/recovery, BNB adapter design and Whitechain R4 engines.','Ethereumのcodec/復帰、BNB RPC設計、Whitechain R4エンジンを固定版で再利用。'))
 # 6
 page(loc('05 / Mainnet corpus','05 / メインネット実証'),loc('10,000 linked blocks; 11,100 proof paths','1万連続ブロックと11,100証明経路'),loc('26 Dec 2026 08:50–11:37 JST · heights 56,220,169–56,230,168.','2026年12月26日 08:50–11:37 JST · 高さ56,220,169–56,230,168。'),src6('README.md · series.log'))
 rect(46,185,868,46,NAVY);tx(62,193,839,loc('10,000 summaries / 9,999 parent links / 550 RPC headers recomputed','10,000ブロック概要 / 9,999親リンク / 550 RPCヘッダー再計算'),17,WHITE,True)
 tx(46,247,868,loc('500 distinct proof roots; 14 overlap with R5','異なる証明ルート500件、R5との重複14件'),15,INK,True)
 rect(46,276,650,48,TEAL);rect(696,276,218,48,GREEN);tx(60,286,620,loc('450 wide roots','広域450ルート'),20,WHITE,True);tx(710,286,200,loc('50 mixed','混合50'),20,WHITE,True)
 tx(46,338,425,loc('10,800 wide paths + 300 mixed\n7 distinct contract accounts','広域10,800 + 混合300経路\n異なる7コントラクト口座'),21,TEAL,True,maxh=70)
 tx(492,338,420,loc('2,100 RPC proof responses\n102,250 within-cohort pairs','2,100 RPC証明応答\n同一群内102,250ペア'),18,INK,True,maxh=76)
 note(loc('Only one block had multiple transactions. Selected contract cohorts, not arbitrary wallets.','複数取引のブロックは1件。選択コントラクト群で、任意ウォレットの検証ではない。'))
 # 7
 page(loc('06 / Shared proof compression','06 / 共有証明圧縮'),loc('20.35% fewer bytes on an archived panel','保存済みパネルで20.35%の容量削減'),loc('Separate P packets vs shared packet including panel; four mainnet accounts, seven paths.','個別Pパケットとパネル込み共有パケットの比較。mainnet 4アカウント、7パス。'),src(SDK+'benchmark.json'))
 bars(46,190,868,[(loc('Separate / mainnet','個別 / mainnet'),10735,SLATE),(loc('Shared / mainnet','共有 / mainnet'),8550,TEAL),(loc('Separate / testnet','個別 / testnet'),2154,SLATE),(loc('Shared / testnet','共有 / testnet'),2154,TEAL)],11000,' B',52,220)
 tx(46,404,868,loc('All 15 nonempty mainnet subsets tested · Testnet single account: 0% savings.','mainnetの全15非空部分集合を検証 · testnet単一アカウントでは削減0%。'),16,INK,True,maxh=37)
 note(loc('Payload only, not total network traffic. Held-out multi-account validation is still required.','パケット容量のみ。ネットワーク全体の通信量ではない。未使用データで追加検証予定。'))
 # 8
 page(loc('07 / R5 cross-root delta','07 / R5状態差分'),loc('80.16% reduction even in the active cohort','変動群でも差分容量80.16%削減'),loc('Within-cohort earlier-to-later pairs: full versus delta P packet; preloaded source cache.','同一群の過去→将来ペア：全量と差分Pパケット。送信元キャッシュ取得済み。'),src(R5+'pairs.log · active.log'))
 for i,(c,n,f,d) in enumerate(pairs):
  y=184+i*114;red=100*(1-d/f)
  tx(46,y,420,loc('Quiet cohort','静穏群') if c=='quiet' else loc('Active cohort','変動群'),19,INK,True)
  tx(46,y+30,420,f'{n:,} '+loc('pairs','ペア')+f' · {f:,} → {d:,} B',14,MUTED)
  rect(470,y+8,310,26,LINE);rect(470,y+8,310*d/f,26,GREEN)
  tx(790,y+1,124,f'{red:.2f}%',22,TEAL,True)
  tx(790,y+32,124,loc('reduction','削減率'),11,TEAL,True)
  tx(470,y+41,444,loc('Green = retained delta; full bar = 100%','緑色＝残存差分、バー全体＝100%'),12,MUTED)
 tx(46,405,868,loc('Active: 36 distinct answers; 776/780 changed pairs. Immediate 20 pairs: 87.10% saved (subset).','変動群：36種類の応答、776/780ペアで変化。直前直後20ペアは87.10%削減（内数）。'),15,INK,True,maxh=38)
 note(loc('Excludes headers, panels, initial cache acquisition and transport. Different metric from slide 7.','ヘッダー、パネル、初期取得、通信のコストは除外。前頁の共有圧縮とは別指標。'))
 # 9
 page(loc('08 / Decoder performance','08 / デコーダ性能'),loc('Native Rust improves the matched baseline','Rust nativeは同条件の基準を改善'),loc('R5 active 40 × 10 stream · 7 rotated fresh processes per engine · median elapsed time.','R5変動40件×10反復 · エンジン別7試行の新規プロセス · 経過時間中央値。'),src(R5+'active.jsonl · status.log'))
 names=['Python R4','Rust R4','Rust R5','WASM scalar R5','WASM SIMD R5']
 bars(46,184,868,[(n,d['ms'],TEAL if n=='Rust R5' else SLATE) for n,d in zip(names,active)],80,' ms',43,190)
 tx(46,405,868,loc('6.64× vs Python · 1.28× vs optimized Rust R4. Lower is better.','Python比6.64倍 · 最適化済Rust R4比1.28倍。小さいほど高速。'),17,TEAL,True)
 note(loc('Includes launch + file I/O; identical output checked after timing. No RPC, packing or SDK-wide speed claim.','起動・ファイルI/O込み。計測後に出力一致を確認。RPC・パック・SDK全体の高速化ではない。'))
 # 10
 page(loc('09 / Memory and earlier evidence','09 / メモリと従来実測'),loc('89.08% lower RSS versus Python in R5','R5でPython比RSS89.08%削減'),loc('Same active ×10 workload · median peak child process RSS, Linux wait4.','同じ変動×10の負荷 · 子プロセスピークRSS中央値、Linux wait4。'),src(R5+'status.log · '+SDK+'benchmark.json'))
 bars(46,186,868,[(n,d['rss_kib'],TEAL if n=='Rust R5' else SLATE) for n,d in zip(names[:3],active[:3])],10500,' KiB',49,190)
 rect(46,346,425,84,PAPER);tx(60,354,395,loc('Earlier alpha: 5.91× / 92.49%','従来alpha：5.91倍 / 92.49%'),18,TEAL,True);tx(60,384,395,loc('Two saved roots ×100; separate harness.','保存2ルート×100反復、別計測系。'),13,MUTED)
 rect(489,346,425,84,AMBER);tx(503,354,395,loc('R5 joint stretch: 0/28','R5同時ストレッチ：0/28'),18,GOLD,True);tx(503,384,395,loc('20× & 90% met in no paired trial vs either baseline.','両基準とも20倍・90%同時達成0試行。'),13,GOLD)
 note(loc('R4 and R5 both 1,104 KiB here; no memory gain versus native R4.','この負荷でR4とR5はともに1,104 KiB。native R4に対するメモリ改善は未確認。'))
 # 11
 page(loc('10 / SDK performance','10 / SDK性能'),loc('R6 offline SDK batch candidate','R6オフラインSDKバッチ候補'),loc('Paired medians vs alpha worker per row; Node + worker launch, JSON and checks included.','alphaの行ごとワーカーと比較した対応中央値。Node・起動・JSON・検査込み。'),src6('perf.jsonl · mixperf.jsonl'))
 bars(46,187,868,[(loc('Active / 40 rows','変動 / 40行'),15.75,TEAL),(loc('Wide / 40 rows','広域 / 40行'),9.13,SLATE),(loc('Mixed / 50 rows','混合 / 50行'),15.08,TEAL)],20,'×',62,220)
 tx(46,386,868,loc('RSS savings: active 5.36%; wide −7.46%; mixed −0.42%. Process amortization, not full production.','RSS削減：変動5.36%、広域−7.46%、混合−0.42%。起動コストの分散による候補段階。'),15,INK,True,maxh=54)
 note(loc('0/66 joint 20×/90% trials. Network and native second verification excluded; wide memory can increase.','20倍・90%同時達成0/66。通信・native第2検証は対象外。広域メモリは増加。'))
 # 12
 page(loc('11 / Recovery and scale','11 / 復帰と規模'),loc('Recovery works on bounded replay','限定リプレイで復帰を確認'),loc('2,500 saved pairs repeated under four cache conditions; same source and target preloaded.','保存2,500ペアを4つのキャッシュ条件で反復。送信元・対象の事前取得済み。'),src(R5+'README.md · long.log'))
 labs=[loc('Valid cache','有効キャッシュ'),loc('Absent cache','キャッシュなし'),loc('Wrong root','誤ルート'),loc('Truncation','切断パケット')]
 for i,l in enumerate(labs):
  x=46+(i%2)*222;y=185+(i//2)*114
  box(x,y,210,105,l,loc('2,500 successes','2,500件成功') if i==0 else loc('2,500 full recoveries','2,500件全量復帰'),loc('DELTA','差分') if i==0 else loc('FALLBACK','全量復帰'))
 rect(498,185,416,219,PAPER);tx(515,200,384,loc('1 million repeated frames','100万反復フレーム'),19,INK,True)
 tx(515,242,384,'27.647 s → 19.670 s',23,TEAL,True);tx(515,280,384,loc('1.41× vs R4 Rust; RSS 1,140 → 1,136 KiB. One run per variant.','R4 Rust比1.41倍。RSS 1,140→1,136 KiB。\n各方式1試行。'),15,MUTED,maxh=78)
 note(loc('No actual phone downtime, adversarial network or stable million-frame RSS improvement established.','実端末の停止期間・敵対的通信・100万フレームでの安定したRSS改善は未実証。'))
 # 13
 page(loc('12 / Formal & security evidence','12 / 形式検証・安全性'),loc('Integrity checks are explicit and bounded','完全性検証の範囲を明示'),loc('Proof correctness, observed accounting and chain authentication are distinct claims.','証明の正しさ、観測会計、チェーン認証は別の主張として管理。'),src6('README.md · Batch.lean · Instances.lean'))
 kpi(46,186,278,'1,000/1,000',loc('Observed fee totals matched','観測手数料合計が一致'),loc('gas × price + L1 fee','gas × price + L1 fee'))
 kpi(341,186,278,'100',loc('Older local/super roots','旧local/super root'),loc('Provider-reported anchor','提供元報告アンカー'))
 kpi(636,186,278,'12+10',loc('R6 Lean declarations/checks','R6 Lean宣言・有限照合'),loc('No sorry; bounded model','sorryなし・限定モデル'))
 tx(46,349,420,loc('R6: 12 declarations plus 10 finite receipt checks; 68 related task IDs, not solved.','R6：宣言12件と有限手数料照合10件。関連68課題IDは解決数ではない。'),15,INK,True,maxh=90)
 tx(492,349,422,loc('No independent L1 authentication, Rust refinement proof, full parser proof or production audit.','L1独立認証、Rust実装対応証明、全パーサー証明、製品監査は未完了。'),15,MUTED,maxh=90)
 note(loc('Root match and provider observation are not independent chain finality or future fee quotes.','ルート一致・提供元の観測は、独立確定性や将来手数料の見積りを意味しない。'))
 # 14
 page(loc('13 / Acceptance gates','13 / 達成可能な受入基準'),loc('Contract for achievable, testable outcomes','達成可能で検査できる成果を合意'),loc('Proposed gates, to be agreed with Whitechain before testing; no universal performance guarantee.','試験前にWhitechainと合意する提案基準。あらゆる条件での性能保証ではない。'),loc('Source: Notion Round 1 · proposed, not measured','出典: Notion第1回 · 提案値、実績ではない'))
 for i,(v,l,b) in enumerate([('≥2×',loc('Decoder speed','復号速度'),loc('Matched pinned Python','固定Python基準・同条件')),('≥75%',loc('Peak RSS reduction','ピークRSS削減'),loc('Joint with decoder speed','速度と同時達成')),('≥15%',loc('Shared P bytes','共有P容量削減'),loc('Held-out multi-account with panels','未使用複数アカウント・パネル込')),('100%',loc('Finite suite correctness','有限試験群の正確性'),loc('Exact outputs and rejection','出力一致・異常拒否'))]):
  kpi(46+i*221,187,205,v,l,b)
 tx(46,352,868,loc('Validation: pinned archives → held-out ≥10 authenticated roots/network and ≥100 observations → ≥20 recovery pairs → 1k / 10k / 100k synthetic scale (1M if feasible).','検証：固定アーカイブ → 各ネットワーク認証済ルート10件以上・観測100件以上 → 復帰20ペア以上 → 合成1k / 10k / 100k（可能なら1M）。'),16,INK,True,maxh=80)
 note(loc('Compare p50/p95, RSS, bytes and exact output, including startup and I/O. No SDK multiplier promise.','p50/p95、RSS、容量、出力一致を起動・I/O込みで比較。SDKの倍率は約束しない。'))
 # 15
 page(loc('14 / Programme roadmap','14 / 開発ロードマップ'),loc('Six months of core work; up to nine','主要開発6か月、最大9か月'),loc('Solo-led delivery; resource and review access subject to agreement.','単独開発を主軸。人員・外部レビュー・アクセスは合意条件に依存。'),loc('Source: Notion Round 1 · proposed milestones','出典: Notion第1回 · 提案マイルストーン'))
 stages=[(loc('Baseline','基準確立'),loc('M1–2','1–2か月'),loc('Pinned reviewer kit, scope, settlement design, cost plan.','固定審査キット、範囲、確定性設計、原価計画。')),(loc('SDK hardening','SDK堅牢化'),loc('M3–4','3–4か月'),loc('Versioned SDK, typed errors, recovery, instrumentation.','版管理SDK、型付きエラー、復帰、計測。')),(loc('Evidence expansion','実証拡張'),loc('M5–6','5–6か月'),loc('Held-out data, native comparison, negative tests.','未使用データ、native比較、異常系。')),(loc('Delivery','最終納品'),loc('M7–9 if needed','必要時7–9か月'),loc('Docs, final limitations, readiness and reviewer support.','文書、最終制約、導入可否、審査支援。'))]
 for i,(a,b,c) in enumerate(stages):
  x=46+i*221
  rect(x,182,205,9,GREEN if i<3 else SLATE);box(x,205,205,212,a,c,b)
 note(loc('Core work includes reproducibility and authenticated commitment design; no paid services without approval.','再現性とコミットメント認証設計を主要作業に含む。有料サービスは別承認まで使わない。'))
 # 16
 page(loc('15 / Ecosystem impact','15 / エコシステム価値'),loc('Four integration paths, one SDK','1つのSDKから4つの導入経路'),loc('Potential adopters and proposed benefits, not customer commitments.','想定導入先と提案便益。顧客・提携・導入実績は未確定。'),loc('Source: Notion Round 1 · target use cases','出典: Notion第1回 · 想定ユースケース'))
 cards([(loc('Wallets','ウォレット'),loc('Smaller proof payloads and root-aware recovery after interruptions.','小さな証明容量と状態ルートを考慮した中断復帰。'),loc('CLIENT','クライアント')),(loc('Infrastructure','インフラ'),loc('Reproducible proof delivery and measurable resource costs.','再現可能な証明配信と測定可能な資源コスト。'),loc('RPC','RPC')),(loc('Exchanges','取引所'),loc('Explicit state provenance and read-only reconciliation evidence.','明示的な状態来歴と読取専用照合証拠。'),loc('RECONCILIATION','照合')),(loc('dApps','dApp'),loc('Reusable developer interfaces and explicit verification boundaries.','再利用できる開発者インターフェースと検証境界。'),loc('DEVELOPER','開発者'))],h=224)
 note(loc('No adoption or revenue metrics claimed. Start with a scoped technical review and integration example.','導入数・売上は主張しない。限定技術審査と導入サンプルから開始。'))
 # 17
 page(loc('16 / Funding request','16 / 助成申請'),loc('$250,000 total · $130,000 initial','総額25万ドル · 初回13万ドル'),loc('Requested tranche structure (USD), subject to eligibility, contract and milestone acceptance.','希望支払構成（USD）。対象資格・契約・マイルストーン承認に依存。'),loc('Source: Notion Round 1 · indicative funding proposal','出典: Notion第1回 · 資金提案'))
 colors=[TEAL,GREEN,'#63BBA5',SLATE];x=46
 for i,v in enumerate(fund):
  ww=868*v/250;rect(x,188,ww,63,colors[i]);tx(x+10,197,ww-20,f'${v}k',22,WHITE if i<2 else INK,True,maxh=30);tx(x+10,227,ww-20,f'{v/250:.0%}',12,WHITE if i<2 else INK,True);x+=ww
 for i,(a,b) in enumerate([(loc('M1 · agreement / mobilisation','M1 · 合意・開発開始'),loc('Existing evidence acceptance; reviewer kit, scope and mobilisation.','既存成果受入・審査キット・範囲・開発開始。')),(loc('M2 · SDK completion','M2 · SDK完成'),loc('Hardened version, integration example.','堅牢版・導入例。')),(loc('M3 · validation','M3 · 性能・安全性'),loc('Matched benchmark and security tests.','同条件比較・安全性試験。')),(loc('M4 · delivery','M4 · 最終納品'),loc('Final report and reviewer support.','最終報告・審査支援。'))]):
  xx=46+(i%2)*440;yy=268+(i//2)*80
  tx(xx,yy,425,a,17,INK,True);tx(xx,yy+26,425,b,13,MUTED,maxh=43)
 note(loc('Initial 52% is requested at agreement / first acceptance, not an entitlement or retroactive reimbursement.','初回52%は合意時・初回受入時の希望であり、確定した権利・過去費用の精算ではない。'))
 extra_main()
 extra_tech()
 # 33
 page(loc('17 / Budget & next action','17 / 予算と次のアクション'),loc('Fund eight workstreams; agree on scope','8作業領域へ配分し、共同検証範囲を合意'),loc('Indicative USD allocation; personnel/contractor costs and no-double-funding check before contracting.','USD参考配分。契約前に人員・外注原価と二重助成がないことを確認。'),loc('Sources: Notion Round 1 · pinned GitHub evidence index · '+PIN[:8],'出典: Notion第1回 · GitHub固定証拠一覧 · '+PIN[:8]))
 labels=[loc('Proofs / compression','状態証明・圧縮'),loc('Recovery','軽量復帰'),loc('RPC / communications','RPC・通信'),loc('Rust/WASM/SDK','Rust/WASM/SDK'),loc('Math / formal','数理・形式証明'),loc('Security / privacy','安全性・プライバシー'),loc('Benchmarks','性能・検証'),loc('Docs / support','文書・導入支援')]
 for i,(l,v) in enumerate(zip(labels,budgets)):
  yy=183+i*31;tx(46,yy,208,l,13,INK,True);rect(260,yy+5,220*v/45,13,TEAL);tx(487,yy,74,f'${v}k',13,INK,True)
 rect(574,184,340,246,NAVY);tx(590,200,308,loc('Next decision','次の意思決定'),21,MINT,True)
 tx(590,239,308,loc('1. Review pinned alpha and R5.\n2. Agree access, trust and gates.\n3. Negotiate $250k / $130k.','1. 固定alpha・R5を審査\n2. アクセス・信頼・基準を合意\n3. 25万ドル・初回13万ドルを協議'),16,WHITE,True,maxh=117)
 tx(590,354,308,loc('Evidence: private repository\nSDK audit · R5 verification · raw data','証拠：非公開GitHub\nSDK監査・R5検証・元データ'),13,'#C5D5DD',maxh=58)
 note(loc('Total $250,000. No external application, disclosure or funding approval has occurred.','計25万ドル。外部申請・公開・助成承認は行っていない。'))

 extra_budget()

def build(lang):
 global LANG,fonts,doc,ops,manifest
 LANG=lang
 fonts={}
 for key,n in [('ireg','Inter_400Regular.ttf'),('ibold','Inter_700Bold.ttf')]:
  f=Path('/usr/share/fonts/truetype/artifacts/inter')/n;fonts[key]=fitz.Font(fontfile=str(f))
 if lang=='JA':
  # Subset the Japanese CFF font before embedding to avoid TTC collection bloat.
  chars=set(Path(__file__).read_text()) | set((ROOT/'extra.py').read_text()) | set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz,.-+%×≥→›$ /:')
  for key,weight in [('jreg','Regular'),('jbold','Bold')]:
   tt=TTCollection('/usr/share/fonts/opentype/noto/NotoSansCJK-'+weight+'.ttc').fonts[0]
   opt=subset.Options();opt.layout_features=[];opt.hinting=False
   sub=subset.Subsetter(options=opt);sub.populate(text=''.join(chars));sub.subset(tt)
   # Convert CFF outlines to quadratic TrueType before embedding. This avoids
   # mismatched CID/GID mapping in PDF renderers with subset CID-keyed CFF.
   from io import BytesIO
   from fontTools.fontBuilder import FontBuilder
   from fontTools.pens.ttGlyphPen import TTGlyphPen
   from fontTools.pens.cu2quPen import Cu2QuPen
   order=tt.getGlyphOrder();gs=tt.getGlyphSet();glyphs={}
   for name in order:
    pen=TTGlyphPen(gs);gs[name].draw(Cu2QuPen(pen,1.0,reverse_direction=True));glyphs[name]=pen.glyph()
   fb=FontBuilder(tt['head'].unitsPerEm,isTTF=True)
   fb.setupGlyphOrder(order);fb.setupCharacterMap(tt.getBestCmap());fb.setupGlyf(glyphs)
   fb.setupHorizontalMetrics(tt['hmtx'].metrics);fb.setupHorizontalHeader(ascent=tt['hhea'].ascent,descent=tt['hhea'].descent)
   fb.setupNameTable({'familyName':'Noto Sans CJK JP','styleName':weight,'uniqueFontIdentifier':'NotoJP '+weight,'fullName':'Noto Sans CJK JP '+weight,'psName':'NotoSansCJKJP-'+weight})
   fb.setupOS2(sTypoAscender=880,sTypoDescender=-120,usWinAscent=1160,usWinDescent=288,usWeightClass=700 if weight=='Bold' else 400)
   fb.setupPost();b=BytesIO();fb.save(b);fonts[key]=fitz.Font(fontbuffer=b.getvalue())
 if lang=='JA':fonts={k:v for k,v in fonts.items() if k.startswith('j')}
 doc=fitz.open();ops=[];manifest=[]
 deck()
 assert len(doc)==36
 doc.set_metadata({'title':f'Whitechain Verifiable Infrastructure | Round 1 ({lang})','author':'Husky LLC','subject':'Independent private technical proposal; 2026-12-26 JST'})
 doc.subset_fonts()
 doc.save(OUT/f'Whitechain_Round1_v2_{lang}.pdf',garbage=4,deflate=True)
 (OUT/f'layout_{lang}.json').write_text(json.dumps(dict(slides=ops,manifest=manifest),ensure_ascii=False),encoding='utf8')
 print(lang,'36 pages')
if __name__=='__main__':
 for lang in ['EN','JA']:build(lang)
