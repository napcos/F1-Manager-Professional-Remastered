#pragma once
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <stdexcept>
#include <cstdint>
using namespace std;
using Bytes=string;
inline void check(bool ok,string msg){if(!ok) throw runtime_error(msg);}
inline size_t le(const Bytes& b,size_t p){
 size_t x=0;
 for(int k=3;k>=0;k--) x=x*256+(unsigned char)b.at(p+k);
 return x;
}
inline string name(const Bytes& b,size_t p,size_t limit){
 auto s=b.substr(p,limit);
 return s.substr(0,s.find(char(0)));
}
struct Disc{
 ifstream f;
 map<string,pair<size_t,size_t>> files;
 Bytes read(size_t p,size_t n){
  check(n<=40000000,"Dimensione fuori limite");
  Bytes b(n,0);
  check(bool(f.seekg(p).read(b.data(),n)),"ISO incompleta");
  return b;
 }
 void dir(const Bytes& r,string prefix){
  auto b=read(le(r,2)*2048,le(r,10));
  for(size_t i=0;i<b.size();){
   size_t n=(unsigned char)b[i];
   if(!n){i=(i/2048+1)*2048;continue;}
   auto t=b.substr(i,n); i+=n;
   if((unsigned char)t.at(33)<2)continue;
   auto key=t.substr(33,(unsigned char)t.at(32));
   key=key.substr(0,key.find(';'));
   if(t[25]&2){
    if(prefix.empty()&&(key=="DATA97_I"||key=="ONLINE_I"))dir(t,key+"/");
   }else files[prefix+key]={le(t,2)*2048,le(t,10)};
  }
 }
 explicit Disc(string path):f(path,ios::binary){
  auto v=read(32768,2048);
  check(v.substr(1,5)=="CD001"&&v.substr(40,6)=="F1_PRO","ISO F1_PRO richiesta");
  dir(v.substr(156,34),"");
 }
 Bytes get(string key){
  check(files.count(key),"Manca "+key);
  auto [p,n]=files.at(key);return read(p,n);
 }
};
