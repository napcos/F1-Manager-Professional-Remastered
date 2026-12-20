#pragma once
#include "disc.hpp"
#include "campionato.hpp"
#include <optional>
namespace officina {
using Misure=std::array<int,3>;
struct Norme {
 int anno=1997,minimo=505000;
 std::map<int,Misure> limiti;
};
struct Verifica {
 bool controllata=false,sottopeso=false;
 std::map<int,int> irregolari;
 bool esclusa()const{return controllata&&(sottopeso||!irregolari.empty());}
};
enum class Rimuovi {niente,pezzi,progetti};
class Regolamento {
 Norme oggi;
 std::optional<Norme> domani;
 std::map<int,Misure> basso,alto;
 std::map<int,std::pair<int,Misure>> disegni;
 static int errore(const Norme& n,int tipo,const Misure& m){
  int mask=0;auto& lim=n.limiti.at(tipo);
  for(int j=0;j<3;j++)if(m[j]>lim[j])mask|=1<<j;
  return mask;
 }
 static int varia(int v,int percento,int minimo,int massimo){
  int proposta=v+int((long double)v*float(percento*.01));
  return proposta<minimo||proposta>massimo?v:proposta;
 }
public:
 explicit Regolamento(const Bytes& b){
  check(b.size()==2128586,"Edizione");
  auto dato=[&](int p){return int(le(b,0x1ee600+p));};
  oggi.minimo=dato(0xcf30);check(oggi.minimo==505000,"Massa iniziale");
  for(int tipo:{2,3,6,11,12,13,14,15,16}){
   int i=dato(0xcc40+4*tipo);check(i>=0&&i<9,"Indice componente");
   for(int j=0;j<3;j++){
    int p=i*4+j*36;
    oggi.limiti[tipo][j]=dato(0xcf34+p);
    basso[tipo][j]=dato(0xcfa0+p);alto[tipo][j]=dato(0xd00c+p);
   }
  }
 }
 const Norme& attuali()const{return oggi;}
 const Norme& proposta()const{return domani.value();}
 bool inAttesa()const{return domani.has_value();}
 void prepara(Sequenza& s){
  check(!domani,"Modifiche gia presentate");
  Norme n=oggi;++n.anno;
  int cambiati=0;
  auto modulo=[&](int tipo,Misure soglie){
   if(s.estrai(1,100)>=50)return;
   auto& m=n.limiti.at(tipo);
   for(int j=0;j<3;j++)if(s.estrai(1,100)<soglie[j]&&cambiati<4)
    m[j]=varia(m[j],s.estrai(0,20)-10,basso.at(tipo)[j],alto.at(tipo)[j]);
   cambiati+=m!=oggi.limiti.at(tipo);
  };
  modulo(3,{60,30,70});modulo(2,{60,30,70});
  modulo(13,{50,30,80});modulo(12,{0,20,50});
  modulo(15,{30,30,70});modulo(11,{0,70,70});
  modulo(16,{0,50,50});modulo(14,{50,50,50});
  int peso=varia(n.minimo,s.estrai(0,10)-5,470000,540000);
  if(peso!=n.minimo&&s.estrai(1,100)<50)n.minimo=peso;
  domani=n;
 }
 void registra(int id,int tipo,Misure m){
  check(id>0&&oggi.limiti.count(tipo)&&*std::min_element(m.begin(),m.end())>0,"Progetto");
  check(disegni.emplace(id,std::make_pair(tipo,m)).second,"Progetto duplicato");
 }
 bool esiste(int id)const{return disegni.count(id);}
 int difetti(int id,bool anteprima=false)const{
  auto& p=disegni.at(id);return errore(anteprima?proposta():oggi,p.first,p.second);
 }
 std::vector<int> chiudi(Scorte& sc,Rimuovi scelta=Rimuovi::niente){
  check(inAttesa(),"Nessuna proposta");
  std::vector<int> eliminati;
  std::set<int> vietati;
  for(auto& [id,p]:disegni)if(difetti(id,true))vietati.insert(id);
  if(scelta!=Rimuovi::niente)for(auto& [id,p]:sc.pezzi)
   if(vietati.count(p.progetto)&&p.tipo==disegni.at(p.progetto).first)eliminati.push_back(id);
  for(int id:eliminati)sc.pezzi.erase(id);
  if(scelta==Rimuovi::progetti)for(int id:vietati)disegni.erase(id);
  oggi=*domani;domani.reset();return eliminati;
 }
 Verifica controlla(RigaGP& r,const Scorte& sc,Luogo autoScelta,int grammi,int kgPilota,bool qualifica,Sequenza& s)const{
  check(autoValida(autoScelta)&&kgPilota>=0&&kgPilota<=250&&grammi>=kgPilota*1000,"Vettura");
  Verifica v;if(qualifica&&s.estrai(1,100)<=55)return v;
  v.controllata=true;v.sottopeso=grammi-1000*kgPilota<oggi.minimo;
  for(int tipo:{3,2,12,16,11,14,15,13}){
   int id=sc.montato(autoScelta,tipo);if(!id)continue;
   int p=sc.leggi(id).progetto;
   check(esiste(p)&&disegni.at(p).first==tipo,"Misure del progetto mancanti");
   int mask=difetti(p);if(mask)v.irregolari[id]=mask;
  }
  if(v.esclusa())r.flag70c=true;
  return v;
 }
};
}
