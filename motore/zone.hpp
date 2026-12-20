#pragma once
#include "pista.hpp"
#include "duelli.hpp"
namespace officina {
struct Zona {
 int da,a,lato;
 bool contiene(int m)const{return da>a?(m>da||m<a):(m>da&&m<a);}
};
struct Zone {
 int metri,id,origine;
 vector<Zona> elenco;
 Zone(const Bytes& exe,const Bytes& piste,const Bytes& r,int gp){
  static const char* nomi[]={"MONACO","HOCKENHE","ESTORIL","BUENOSAI","NUERBURG","IMOLA","BARCELON","MONTREAL","MAGNYCOU","SILVERST","BUDAPEST","SPA","MONZA","SUZUKA","INTERLAG","MELBOURN","ZELTWEG"};
  check(gp>=1&&gp<=17&&exe.size()==2128586&&piste.size()==156496*17,"Edizione o GP");
  int off=156496*(gp-1);
  metri=le(piste,off+284);id=le(piste,off+0xf19d4-0xcb6cc);
  check(metri>2000&&metri<=30000&&id>=1&&id<=17,"Circuito");
  origine=le(exe,0x1ee600+0xfbd0+4*id);
  check(origine>=0&&origine<=metri&&le(r,0)==505&&le(r,4)==22,"Archivio 3D");
  for(int j=0;j<505;j++){
   int q=8+j*24;
   if(name(r,q+10,14)!=string(nomi[id-1])+".OCF")continue;
   size_t p=le(r,q);check(le(r,q+4)==124&&p+124<=r.size(),"File OCF");
   size_t n=le(r,p);check(n>0&&n<=10,"Numero zone");
   for(size_t k=0;k<n;k++){
    size_t u=p+4+12*k;
    int a=le(r,u),b=le(r,u+4),l=(signed char)r.at(u+8);
    check(a>=0&&b>=0&&a<=metri&&b<=metri&&abs(l)==1,"Zona");
    elenco.push_back({(a+metri-origine)%metri,(b+metri-origine)%metri,l});
   }
   return;
  }
  throw runtime_error("OCF mancante");
 }
 const Zona* cerca(float pos)const{
  for(auto& z:elenco)if(z.contiene(int(pos)%metri))return &z;
  return nullptr;
 }
};
enum class Passaggio {nessuno,posizione,doppiaggio,sdoppiaggio};
inline Passaggio passaggio(double prima,double dopo,int metri){
 if(dopo<=prima)return Passaggio::nessuno;
 double soglia=ceil(prima/metri)*metri;
 if(dopo<=soglia)return Passaggio::nessuno;
 return soglia==0?Passaggio::posizione:soglia>0?Passaggio::doppiaggio:Passaggio::sdoppiaggio;
}
struct Linea {
 Duello d;
 int lato=1,attacchi=0,affiancamenti=0;
 void avanza(const Zone& zone,Traffico& t,float pos,Sequenza& s){
  auto z=zone.cerca(pos);
  t.zona=z!=nullptr;
  if(z){lato=z->lato;d.ingresso(pos);}
  t.lato=lato;
  int prima=d.fase;
  d.passo(t,pos,z?z->a:pos,zone.metri,s);
  attacchi+=prima==2&&d.fase==3;
  affiancamenti+=prima==3&&d.fase==4;
 }
};
}
