#pragma once
#include <map>
#include <stdexcept>
#include <cstdint>
#include <limits>
namespace officina {
enum class Luogo { sede=5, trasferta=6, prima=7, seconda=8, muletto=9, riparazione=20, attesa=21 };
inline bool autoValida(Luogo p){return p>=Luogo::prima && p<=Luogo::muletto;}
struct Pezzo {
 int tipo, progetto, condizione, valore;
 Luogo luogo;
 int campo08=0,campo0c=0,consumo=0;
 int qualita=0,durata=0;
};
class Scorte {
 friend struct Rientro;
 friend class BancoMotore;
 friend struct Stagione;
 friend class Regolamento;
 std::map<int,Pezzo> pezzi;
public:
 bool presente(int id)const{return pezzi.count(id)!=0;}
 const Pezzo& leggi(int id) const {return pezzi.at(id);}
 int montato(Luogo autoScelta,int tipo) const {
  if(!autoValida(autoScelta))throw std::invalid_argument("Vettura non valida");
  for(auto& [id,p]:pezzi)if(p.luogo==autoScelta && p.tipo==tipo)return id;
  return 0;
 }
 void registra(int id,Pezzo p){
  if(id<=0||p.tipo<=0||p.valore<0||p.condizione<0||p.condizione>100)
   throw std::invalid_argument("Esemplare non valido");
  if(autoValida(p.luogo)){
   if(montato(p.luogo,p.tipo))throw std::invalid_argument("Posizione occupata");
  }else if(p.luogo!=Luogo::sede && p.luogo!=Luogo::trasferta && p.luogo!=Luogo::riparazione)
   throw std::invalid_argument("Luogo non valido");
  if(!pezzi.emplace(id,p).second)throw std::invalid_argument("ID duplicato");
 }
 void carico(int id,bool carica){
  auto& p=pezzi.at(id);
  if(p.luogo!=(carica?Luogo::sede:Luogo::trasferta))throw std::invalid_argument("Non disponibile");
  p.luogo=carica?Luogo::trasferta:Luogo::sede;
 }
 int monta(int id,Luogo autoScelta,Luogo fonte){
  auto& nuovo=pezzi.at(id);
  if((fonte!=Luogo::sede && fonte!=Luogo::trasferta)||nuovo.luogo!=fonte)
   throw std::invalid_argument("Ricambio fuori sede o impegnato");
  int vecchio=montato(autoScelta,nuovo.tipo);
  if(vecchio)pezzi.at(vecchio).luogo=fonte;
  nuovo.luogo=autoScelta;
  return vecchio;
 }
};
struct Tariffe {
 float speciale;
 double percentuale;
 float fattore;
 std::int64_t lordo(const Pezzo& p)const{
  if(p.condizione<0||p.condizione>100||p.valore<0)throw std::invalid_argument("Dati non validi");
  if(p.condizione==100)return 0;
  if(p.tipo==9)return std::int64_t(float(double(p.valore)*speciale));
  float danno=float((100-p.condizione)*percentuale*p.valore);
  return std::int64_t(danno*fattore);
 }
};
}
