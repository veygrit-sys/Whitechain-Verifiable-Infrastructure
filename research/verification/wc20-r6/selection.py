from tx import *
def select():
 rows=pick()
 seen={x['hash'] for x in rows}
 for f in [P/'advanced']+[P/f'advpage{i}' for i in range(1,12)]:
  if not f.exists():break
  for x in json.load(open(f))['items']:
   if x['internal_transaction_index'] is None and int(x['fee'] or 0)>0 and x['hash'] not in seen:
    rows.append(dict(hash=x['hash'],block_number=x['block_number'],fee=dict(value=x['fee'])))
    seen.add(x['hash'])
 return rows[:1000]
if __name__=='__main__':
 prev=0
 for _ in range(150):
  rows=select()
  if len(rows)>prev:
   print('selected',len(rows),flush=True)
   loadreceipts(rows[:len(rows)//50*50]);prev=len(rows)
  if prev==1000:break
  time.sleep(3)
