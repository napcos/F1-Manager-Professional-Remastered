#pragma once
#include "stagione.hpp"
extern "C" int part_quote(const int*,const int*,int,int,int,int,int,int*);
namespace officina {
struct FabbricaIA {
 std::array<int,8> staff{};
 std::array<int,4> limiti{};
 int id;
 FabbricaIA(const Bytes& b,const Bytes& t,int team,int slot):id(team){
  check(team>=1&&team<=12&&slot>=0&&slot<9&&t.size()==19*1212&&b.size()==2128586,"Dati");
  int p=(team-1)*1212;
  for(int j=1;j<=24;j++)staff[0]+=!le(t,p+348+j*20)&&le(t,p+352+j*20)==2;
  staff[1]=le(t,p+972);staff[2]=le(t,p+976);
  for(int j=0;j<5;j++)staff[j+3]=le(t,p+912+12*j);
  int k=0;
  for(int off:{0xd840,0xd844,0xd888,0xd88c})limiti[k++]=le(b,0x1ee600+off+8*slot);
 }
 int capo(const Stagione& st)const{
  for(auto& [i,p]:st.tecnici)if(p.team==id&&p.ruolo==2)return i;
  return 0;
 }
 int giorni(int livello,int risorse=38)const{
  int out[3]{};
  check(part_quote(limiti.data(),staff.data(),livello,3,risorse,1,1,out),"Preventivo");
  return out[1];
 }
};
}
