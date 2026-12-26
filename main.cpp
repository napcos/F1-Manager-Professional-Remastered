#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
#include "disc.hpp"
#include "finance.hpp"
int main(int argc,char** argv)try{
#ifdef _WIN32
 _setmode(_fileno(stdout),_O_BINARY);
#endif
 if(argc==3&&string(argv[2])=="--climate"){
  Disc d(argv[1]);auto b=d.get("F1.EXE"),p=d.get("DATA97_I/STRECKEN.DAT");
  check(b.size()==2128586&&p.size()==156496*17,"Clima");
  cout.write(b.data()+0x1ee600+0xfc20,108);
  for(int i=0;i<17;i++)cout.write(p.data()+i*156496+156476,4);
  return 0;
 }
 if(argc==3&&string(argv[2])=="--cargo"){
  Disc d(argv[1]);auto b=d.get("F1.EXE");
  check(b.size()==2128586,"Edizione inattesa");
  cout<<le(b,0x1ee600+0xd5dc);
  for(int i:{8,2,3,14,16,15,11,13,12,6})cout<<' '<<le(b,0x1ee600+0xd6cc+4*i);
  for(int j=0;j<8;j++)cout<<' '<<le(b,620032+0xb0506+4*j);
  return 0;
 }
 if(argc==3&&string(argv[2])=="--laps"){
  Disc d(argv[1]);auto b=d.get("F1.EXE");
  check(b.size()==2128586,"Edizione inattesa");
  for(int p:{0xf594,0x4728,0x4774,0x4760,0x4754,0xc340})
   cout.write(b.data()+0x1ee600+p,p==0xc340?24:8);
  for(string file:{"STRECKEN","MOTOREN","FAHRER","TEAMS"}){
   auto data=d.get("DATA97_I/"+file+".DAT");
   if(file=="STRECKEN"){
    check(data.size()==156496*17,"Circuiti");
    for(int i=0;i<17;i++)cout.write(data.data()+i*156496,300);
   }else cout.write(data.data(),data.size());
  }
  return 0;
 }
 if(argc==3&&string(argv[2])=="--technical"){
  Disc d(argv[1]);auto b=d.get("F1.EXE");
  check(b.size()==2128586,"Edizione tecnica inattesa");
  for(auto p:{0xcc40,0xcf30,0xcfa0,0xd00c,0xf410,0xf460,0xf4b0})
   cout.write(b.data()+0x1ee600+p,p==0xcf30?112:p==0xcc40?68:p>=0xf410?52:108);
  cout.write(b.data()+620032+0x13435,24);
  cout.write(b.data()+0x1ee600+0xfe58+4,24*4);
  cout.write(b.data()+0x1ee600+0xd348,18*4);
  cout.write(b.data()+0x1ee600+0xcc84,54*4);
  // I primi dodici profili sono già presenti nel blocco tecnico.
  for(int p:{0xf410,0xf460})cout.write(b.data()+0x1ee600+p+13*4,7*4);
  auto teams=d.get("DATA97_I/TEAMS.DAT");
  check(teams.size()==19*1212,"Scuderie inattese");
  for(int i=0;i<19;++i)cout.write(teams.data()+1212*i+332,4);
  return 0;
 }
 if(argc==3&&string(argv[2])=="--calendar"){
  Disc d(argv[1]);
  auto b=d.get("DATA97_I/STRINFO.DAT");
  check(b.size()==17*508,"Calendario inatteso");
  for(size_t p=0;p<b.size();p+=508)
   cout<<le(b,p+40)<<" "<<le(b,p+36)<<" "<<le(b,p+32)<<"\n";
  return 0;
 }
 if(argc==3&&string(argv[2])=="--offices"){
  Disc disc(argv[1]);
  for(string file:{"ORGBUERO","ENTBUERO"}){
   auto data=disc.get("ONLINE_I/"+file+".HLP");
   check(data.size()==4016*(file=="ORGBUERO"?20u:16u),"Mappa uffici inattesa");
   for(size_t p=0;p<data.size();p+=4016){
    auto l=le(data,p),r=le(data,p+4),t=le(data,p+8),b=le(data,p+12);
    check(l<=r&&t<=b&&r<640&&b<480,"Coordinate ufficio errate");
    cout<<file<<' '<<p/4016<<' '<<l<<' '<<t<<' '<<r+1<<' '<<b+1<<'\n';
   }
  }
  return 0;
 }
 if(argc==3&&string(argv[2])=="--finance"){Disc disc(argv[1]);export_finance(disc);return 0;}
 check(argc==2||(argc==3&&(string(argv[2])=="--roster"||string(argv[2])=="--economy")),"Uso: f1man F1_PRO.iso");
 Disc d(argv[1]);
 if(argc==3&&string(argv[2])=="--economy"){
  auto drivers=d.get("DATA97_I/FAHRER.DAT");
  auto exe=d.get("F1.EXE");
  check(drivers.size()==59*568,"Database piloti inatteso");
  auto start=exe.find(string("LE\0\0",4));
  check(start!=string::npos && le(exe,start+104)==1751 && le(exe,start+40)==4096,"Edizione LE inattesa");
  size_t page=le(exe,start+128);
  size_t data=page+(le(exe,start+le(exe,start+64)+2*24+12)-1)*4096;
  auto initial=le(exe,page+0x4bbbc+6);
  check(initial==15000000 && initial==le(exe,page+0x2aef+6),"Capitale inatteso");
  cout<<initial;
  for(size_t j=0;j<6;j++)cout<<'\t'<<le(exe,data+0xc8e0+j*4);
  cout<<'\n';
  for(size_t j=0;j<59;j++){
   cout<<j;
   for(size_t k:{148,156,160,176,164,168,188,192,184,196}){
    cout<<'\t'<<le(drivers,j*568+k);
   }
   cout<<'\n';
  }
  return 0;
 }
 if(argc==3){
  auto teams=d.get("DATA97_I/TEAMS.DAT"), drivers=d.get("DATA97_I/FAHRER.DAT");
  check(teams.size()==19*1212&&drivers.size()==59*568,"Database inatteso");
  bool used[60]={};
  for(size_t i=0;i<19;++i){
   cout<<name(teams,1212*i+4,40);
   for(size_t off:{72,76}){
    auto id=le(teams,1212*i+off);
    check(id>=1&&id<=59&&!used[id]&&le(drivers,568*(id-1)+92)==i+1,"Abbinamento errato");
    used[id]=true;
    cout<<'\t'<<id-1;
   }
   cout<<'\n';
  }
  for(size_t id=1;id<=59;id++)
   check(used[id]||le(drivers,568*(id-1)+92)==0,"Pilota non classificato");
  return 0;
 }
 struct Table{string id;size_t count,stride,start,width;};
 Table tables[]={{"FAHRER",59,568,0,40},{"INGS",76,148,0,40},
 {"MOTOREN",10,3324,0,32},{"SPONSOR",85,432,0,40},{"TEAMS",19,1212,4,40},
 {"STRECKEN",17,156496,0,24},{"STRINFO",17,508,0,24}};
 cout<<"tabella\tid\tnome\tgiri\tmetri_giro\tmetri_gara\tscarto_metri\n";
 for(auto t:tables){
  auto b=d.get("DATA97_I/"+t.id+".DAT");
  check(b.size()==t.count*t.stride,t.id+" incompatibile");
  for(size_t j=0;j<t.count;j++){
   size_t p=j*t.stride;
   auto s=name(b,p+t.start,t.width);
   check(!s.empty(),t.id+" nome vuoto");
   cout<<t.id<<'\t'<<j<<'\t'<<s;
   if(t.id=="STRINFO"){
    int64_t laps=le(b,p+56),length=le(b,p+64),total=le(b,p+68);
    check(laps<1000&&length<100000,"Circuito non valido");
    cout<<'\t'<<laps<<'\t'<<length<<'\t'<<total<<'\t'<<total-laps*length;
   }else cout<<"\t\t\t\t";
   cout<<'\n';
  }
  cerr<<t.id<<" "<<t.count<<" record\n";
 }
 auto b=d.get("3D.RSC");
 check(le(b,0)==505&&le(b,4)==22,"Indice 3D inatteso");
 size_t end=13888;
 for(size_t j=0;j<505;j++){
  size_t p=8+j*24;
  check(le(b,p)==end,"Offset 3D inatteso");
  end+=le(b,p+4);
  check(end<=b.size(),"Risorsa troncata");
  cout<<"3D.RSC\t"<<j<<'\t'<<name(b,p+10,14)<<"\t\t\t\t\n";
 }
 check(end==b.size(),"Fine 3D inattesa");
 cerr<<"3D.RSC 505 risorse\n";
 for(string id:{"USER_I.RSC","ORIGIN_I.RSC","F1_I.RSC"}){
  b=d.get(id);
  check(b.find("PROLINE Resource File")==0,id);
  size_t p=64,frames=0,groups=id=="F1_I.RSC"?575:483;
  for(size_t j=0;j<groups;j++){
   auto type=le(b,p),w=le(b,p+4),h=le(b,p+8),m=le(b,p+12);
   check(type<=1&&m>0&&m<10000&&w&&h,id+" gruppo errato");
   p+=16;
   for(size_t k=0;k<m;k++){
    auto n=le(b,p);p+=4;
    check(p+n<=b.size()&&(!type||n==w*h),id+" frame errato");
    p+=n;frames++;
   }
  }
  cerr<<id<<" "<<groups<<" gruppi, "<<frames<<" frame";
  if(id=="F1_I.RSC"){
   for(int j=0;j<55;j++){
    size_t n=le(b,p);p+=4;
    check(n>=128&&p+n<=b.size()&&b.at(p)==10,"PCX errato");
    p+=n;
   }
   cerr<<", 55 intestazioni PCX, fine prima sezione a "<<p;
  }else check(p==b.size(),id+" dati residui");
  cerr<<"\n";
 }
}catch(const exception& e){cerr<<e.what()<<'\n';return 1;}
