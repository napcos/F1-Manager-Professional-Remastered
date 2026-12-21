#include <cassert>
#include <iostream>
extern "C" int trattativa343(long long*,const int*,int,unsigned);
int main(){
 int profile[]={6,6,3,5,3,40};
 for(int k=0;k<5;k++){
  long long v[13]={100000,0,0,1};
  assert(trattativa343(v,profile,0,0));
  assert(v[5]==100000&&v[9]==70000);
  v[0]=100000-10000*k+(k==3?1:0);
  assert(trattativa343(v,profile,6,0)&&v[10]==1+k);
  if(k>0&&k<4){
   assert(trattativa343(v,profile,6,0)&&v[10]==5);
   assert(!trattativa343(v,profile,1,0));
  }
 }
 long long v[13]={100000,0,0,1};
 trattativa343(v,profile,0,0);
 trattativa343(v,profile,-1,0);
 trattativa343(v,profile,6,0);
 assert(v[5]==105000&&v[6]==92500);
 trattativa343(v,profile,2,0);
 assert(v[11]==106000);
 assert(trattativa343(v,profile,6,0)&&v[10]==1);
 assert(!trattativa343(v,profile,-2,0));
 std::cout<<"Reazioni, soglie, rilancio e interruzione OK\n";
}
