#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>
int main(){
  std::array<uint64_t,8> a{};
  std::array<unsigned char,33> o{};
  size_t got;
  while((got=fread(a.data(),1,64,stdin))==64){
    uint64_t carry=0;
    for(int i=0;i<4;i++){
      unsigned __int128 z=(unsigned __int128)a[i]+a[4+i]+carry;
      uint64_t lo=(uint64_t)z;
      carry=(uint64_t)(z>>64);
      for(int k=0;k<8;k++)o[i*8+k]=(lo>>(8*k))&255;
    }
    o[32]=carry;
    if(fwrite(o.data(),1,33,stdout)!=33)return 3;
  }
  if(got||ferror(stdin))return 2;
  return fflush(stdout)!=0;
}
