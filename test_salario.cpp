#include <cassert>
#include <iostream>
extern "C" int trattativa343(long long*,const int*,int,unsigned);
extern "C" int pilota344(long long*,const int*,int);
extern "C" int firma344(const long long*,int,int,int);
int main(){
 int profilo[15]={8,0,0,75,70,75,75,70,3,28};
 long long offerta[13]={1000000,10000,500000,2,3};
 assert(pilota344(offerta,profilo,0)&&offerta[11]==1000000&&offerta[2]==0);
 assert(pilota344(offerta,profilo,6)&&offerta[10]==1);
 assert(!firma344(offerta,4,0,1997)&&!firma344(offerta,0,1,1997));
 assert(firma344(offerta,0,0,1997)==1999);
 long long prima[13]={1000000,10000,500000,2,1};
 long long seconda[13]={1000000,10000,500000,2,2};
 assert(pilota344(prima,profilo,0)&&pilota344(seconda,profilo,0));
 assert(prima[11]>seconda[11]&&seconda[11]>offerta[11]);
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
