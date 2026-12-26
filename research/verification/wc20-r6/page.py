from get import *
d=json.load(open(P/'advanced'))
for i in range(1,12):
 q=urlencode({k:v if v!=None else '' for k,v in d['next_page_params'].items()})
 last=d['items'][-1]['block_number']
 d=get('advpage'+str(i),E+'advanced-filters?transaction_types=coin_transfer&'+q)
 print(last,d['items'][0]['block_number'],d['items'][-1]['block_number'],flush=True)
 if d['items'][-1]['block_number']>=last:break
