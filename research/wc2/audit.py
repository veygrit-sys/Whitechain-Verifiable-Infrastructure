from pathlib import Path as P
import csv,hashlib,re,unicodedata,collections
from sklearn.feature_extraction.text import TfidfVectorizer
import sklearn
def table(p):
 return list(csv.DictReader(open(p),delimiter='\t'))
def digest(p):
 b=P(p).read_bytes()
 return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def norm(s):
 return re.sub(r'[^a-z0-9一-龥ぁ-んァ-ン]','',unicodedata.normalize('NFKC',s).lower())
for line in P('sources.txt').read_text().splitlines():
 repo,path,sha,file=line.split()
 assert digest(file)==sha,file
assert digest('questions.tsv')=='87ba17a6a4ea1584951e74bf0141bdee49a15132'
W=[(r['id'],r['statement'].split('。')[0]) for r in table('questions.tsv')]
E=[(r['id'],r['question']) for i in range(1,6) for r in table(f'ex{i}')]
assert len(W)==300 and len(E)==1000
def lines(files):
 return [(f+':'+str(i),s) for f in files for i,s in enumerate(P(f).read_text().splitlines(),1) if len(s)>14]
B=lines('bnb1 bnb2 bnb4 bnb5 bnb6 bnb7'.split())
D=lines('eth1 eth2 eth3 eth4 topics'.split())
areas='WB-Soul WBT料金 L2検証 WhiteBIT照合 VeyID配送 SoulDrop ブリッジ 移行 SBT SDK 加盟店 原価'.split()
counts=[45,35,35,30,30,25,25,20,20,15,10,10]
groups=sum(([a]*n for a,n in zip(areas,counts)),[])
math='集合濃度 直積 関数性 最大版 区間推定 区間積 一意制約 出力濃度 集合差 最大値 予算不等式 除法 区間DP 前任検索 分位点 部分和 高さ比較 複合索引 順序下限 最大期限 区間濃度 集合差 冪集合 差額 一意制約 保存式 除法 二部対応 半開区間 論理積 区間積 版一致 集合積 集合積 グラフ 到達周期 閾値 等比列 積漸化式 論理積 最短路 保存式 単射 最大期限 ベルヌーイ試行 置換和 保存式 直積 区間分割 商集合 包除原理 集合積 同値類 除法 除法 複合索引 差額 区間積 期待値 Amdahl'.split()
assert len(math)==60
review={50:'保存2ヘッダの基礎料は各5 gwei、5 gwei未満0件。一般化不可',85:'保存値の高さ差は主網472120、試験網747918。確定性は未確認',90:'保存口座の一括索引照会のみ。result.json参照',115:'R3の210組を再利用。異根の主張なし',280:'保存口座で整列照合。result.json参照',300:'R4既報の再集計0/32。新規試行なし'}
rows=[]
for j,line in enumerate(P('models.txt').read_text().splitlines()):
 name,ref,*parts=line.split('|')
 assert len(parts)==5
 for i,x in enumerate(parts):
    q,a=x.split('/')
    k=len(rows)+1
    status='既知解案' if i<4 else ('限定資料' if k in review else '要検証')
    rows.append([f'WCQ-{k+300}',groups[k-1],name+'：'+q+'？',status,review.get(k,a),math[j],'WCC-'+ref])
assert len(rows)==len(set(norm(r[2]) for r in rows))==len(groups)==300
assert len(set(norm(r[2].split('：')[1]) for r in rows))==300
print('sklearn',sklearn.__version__,collections.Counter(r[3] for r in rows))
N=[(r[0],r[2]) for r in rows]
with open('additional.tsv','w') as f:
 print('id','area','question','status','answer_or_test','method','related_not_equivalent',sep='\t',file=f)
 for row in rows:print(*row,sep='\t',file=f)
hits=[]
for lab,C in zip(['wc','ex','eth_doc','bnb','internal'],[W,E,D,B,N]):
 v=[norm(x[1]) for x in N+C]
 t=TfidfVectorizer(analyzer='char',ngram_range=(2,4)).fit_transform(v)
 s=(t[:300]@t[300:].T).toarray()
 if lab=='internal':
    for i in range(300):s[i,i]=-1
 print(lab,len(C),len(set(v[:300])&set(v[300:])) if lab!='internal' else 0,round(s.max(),4))
 hits.append([C[j][0]+'@'+format(s[i,j],'.3f') if s[i,j]>0 else '-' for i,j in enumerate(s.argmax(1))])
with open('neighbors.tsv','w') as f:
 print('id','wc','ex','eth_doc','bnb','internal',sep='\t',file=f)
 for i,r in enumerate(rows):print(r[0],*(h[i] for h in hits),sep='\t',file=f)
