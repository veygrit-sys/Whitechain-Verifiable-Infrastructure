from get import *
def fetch(k):
 a='0x42000000000000000000000000000000000000'+k if len(k)==2 else k
 q=''
 for i in range(9):
  d=get('pub'+k+'_'+str(i),E+'addresses/'+a+'/transactions'+q)
  z=d['items'];print(k,i,len(z),sum(int(x.get('gas_price') or 0)>0 for x in z),flush=True)
  if not d.get('next_page_params') or not any(int(x.get('gas_price') or 0)>0 for x in z):break
  q='?'+urlencode(d['next_page_params'])
if __name__=='__main__':run(fetch,sys.argv[1:],2)
