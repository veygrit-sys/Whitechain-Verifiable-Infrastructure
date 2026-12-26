from get import *
def extra(k):
 url=E+'addresses/0x'+'0'*36+k+'/transactions'
 q=''
 for i in range(12):
  v=get('x'+k+'_'+str(i),url+q)
  tx=[x for x in v['items'] if int(x.get('gas_price') or 0)>0 and x.get('block_number')]
  print(k,i,len(tx),len(v['items']),flush=True)
  if not tx or not v.get('next_page_params'):break
  q='?'+urlencode(v['next_page_params'])
if __name__=='__main__':run(extra,sys.argv[1:],2)
