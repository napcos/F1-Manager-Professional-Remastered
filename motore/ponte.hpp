#pragma once
#include "motore.hpp"
namespace officina {
struct Specifica316 {int materiale,risorse,qualita;bool interno;int revisione,stelle;};
struct Ordine316 {
 int giorno,indice,quantita,prezzo,intervallo;
 optional<Specifica316> specifica;
};
struct Unita316 {
 int id,tipo,consegna,prezzo;
 optional<Specifica316> specifica;
};
struct Anteprima316 {
 Scorte sede;
 vector<Unita316> unita;
 int consegnati=0,senzaSpecifica=0;
};
Anteprima316 ricostruisci(int oggi,const vector<Ordine316>& ordini);
}
