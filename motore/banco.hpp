#pragma once
#include "motori.hpp"
namespace officina {
enum class EsitoBanco {pausa,passo,usura,condizione,limite};
class BancoMotore {
 Scorte& sc;
 int numero,motore,riferimento,contatore;
 ParametriMotore valori;
 float fase;
 int distanza=0;
 Stato stato;
 bool acceso=false,guasto=false;
 Pezzo& verifica(){
  auto& p=sc.pezzi.at(numero);
  check(p.tipo==9&&p.progetto==motore&&p.luogo==Luogo::sede&&
        p.condizione==stato.indicatore()&&p.consumo==stato.consumo,"Motore indisponibile");
  return p;
 }
public:
 BancoMotore(Scorte& s,int id,const Fornitura& f,int limite=600000):
  sc(s),numero(id),motore(f.id),riferimento(f.riferimento.campo474),
  contatore(riferimento),valori(f.regolazione),fase(float(riferimento)),
  distanza(f.posizione),stato{limite,s.leggi(id).consumo,float(s.leggi(id).condizione)}{
   verifica();
   check(limite>0&&limite<=2147483397&&stato.consumo>=0&&stato.consumo<limite&&
    stato.residuo>0&&valori.campo470>=2&&valori.campo470<=49&&
    valori.campo474>=-100&&valori.campo474<=100,"Dati banco");
 }
 BancoMotore(const BancoMotore&)=delete;
 const Stato& lettura()const{return stato;}
 int posizione()const{return distanza;}
 void avvia(){check(!guasto,"Motore fuso");verifica();acceso=true;}
 void ferma(){acceso=false;}
 void regola(int a,int b){
  check(acceso&&abs(a)<=1&&abs(b)<=1&&(!a||!b),"Regolazione");
  valori.campo470=clamp(valori.campo470+a,2,49);
  valori.campo474=clamp(valori.campo474+b,-100,100);
 }
 void conferma(Fornitura& f)const{
  check(!guasto&&f.id==motore,"Fornitura incompatibile");
  f.regolazione=valori;f.posizione=distanza;
 }
 EsitoBanco passo(){
  if(!acceso)return EsitoBanco::pausa;
  auto& p=verifica();
  // Ultima delle 132 colonne del grafico, prima di avanzare.
  distanza=abs(abs((int(fase)+131)%132)-(contatore+131)%132);
  fase+=valori.campo474?float(valori.campo474*.1):-.1f;
  if(++contatore%10)return EsitoBanco::passo;
  guasto=cicloMotore(stato,abs(valori.campo474-riferimento),distanza);
  if(!guasto)stato.consumo+=250;
  if(guasto||stato.consumo>=stato.limite){
   auto causa=guasto?EsitoBanco::condizione:EsitoBanco::limite;
   p.condizione=0;p.consumo=stato.consumo;guasto=true;acceso=false;return causa;
  }
  p.condizione=stato.indicatore();p.consumo=stato.consumo;
  return EsitoBanco::usura;
 }
};
}
