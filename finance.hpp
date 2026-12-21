// Edizione italiana 1.00. Indici dei reparti e delle scuderie a base uno.
void export_finance(Disc& disc){
 auto sponsors=disc.get("DATA97_I/SPONSOR.DAT");
 auto engineers=disc.get("DATA97_I/INGS.DAT");
 auto teams=disc.get("DATA97_I/TEAMS.DAT");
 auto res=disc.get("F1_I.RSC");
 auto exe=disc.get("F1.EXE");
 check(sponsors.size()==432*85&&engineers.size()==148*76&&teams.size()==1212*19,"Database incompatibile");
 auto header=exe.find(string("LE\0\0",4));
 check(header!=string::npos&&le(exe,header+40)==4096,"Formato LE non previsto");
 size_t page=le(exe,header+128);
 size_t data=page+(le(exe,header+le(exe,header+64)+48+12)-1)*4096;
 // Prezzi unitari dei treni A, B, C, D e pioggia.
 cout<<"Z";
 for(int i=0;i<5;i++)cout<<'\t'<<le(exe,data+0xd3d8+i*4);
 cout<<'\n';
 // Catalogo italiano: 21 record inizializzati da F1.EXE, 4C835..4CADD.
 size_t pos=page+0x4c835;
 for(int i=0;i<21;i++){
  check(exe.at(pos)==0x6a,"Catalogo merchandising");
  int sensitivity=exe.at(pos+1);
  pos+=2;
  bool large=exe.at(pos)==0x68;
  check(large || exe.at(pos)==0x6a,"Lotto merchandising");
  int lot=large?le(exe,pos+1):int(exe.at(pos+1));
  pos+=large?5:2;
  check(exe.at(pos)==0x6a && exe.at(pos+2)==char(0xb9) && exe.at(pos+7)==char(0xbb) && exe.at(pos+17)==char(0xb8),"Listino merchandising");
  cout<<"Y\t"<<name(exe,data+le(exe,pos+18),21)<<'\t'<<le(exe,pos+8)<<'\t'<<le(exe,pos+3)
      <<'\t'<<int(exe.at(pos+1))<<'\t'<<lot<<'\t'<<sensitivity<<'\n';
  pos+=27;
 }
 // F1.EXE C5846 e C59D2. Categoria 6 in SPONSOR.DAT.
 auto engines=disc.get("DATA97_I/MOTOREN.DAT");
 check(engines.size()==33240,"Motori");
 int associations[]={21,23,0,29,42,32,0,52,57,77};
 for(int j=0;j<10;j++){
  int partner=associations[j];
  if(!partner)continue;
  auto off=(partner-1)*432;
  int stars=le(sponsors,off+40);
  check(le(sponsors,off+44)==6&&stars>=1&&stars<=5,"Contratto motore");
  cout<<"M\t"<<partner-1<<'\t'<<j+1<<'\t'<<name(engines,j*3324,40)
      <<'\t'<<int((unsigned char)exe.at(data+0xfb20+stars))<<'\t'<<le(exe,data+0xfb26+4*stars)
      <<'\t'<<le(exe,page+0xc3680+6)<<'\n';
 }
 cout<<"A";
 for(int i=0;i<56;i++)cout<<'\t'<<int((unsigned char)exe.at(data+0xd8f9+i));
 for(int i=0;i<25;i++)cout<<'\t'<<le(exe,data+0xd931+4*i);
 for(int i=0;i<5;i++)cout<<'\t'<<le(exe,data+0xd9e5+4*i);
 cout<<'\n';
 for(int i=0;i<130;i++){ auto off=le(exe,data+0xc568+4*i);cout<<"N\t"<<name(exe,data+off,32)<<"\n"; }
 for(int i=0;i<9;i++){
  cout<<"P";
  for(int off:{0xd840,0xd844,0xd888,0xd88c})cout<<"\t"<<le(exe,data+off+8*i);
  cout<<"\n";
 }
 check(le(exe,page+0x3cf3b+6)==1500,"Costo contatto inatteso");
 cout<<"C\t"<<le(exe,page+0x3cf3b+6)<<'\n';
 for(int level=1;level<=5;level++){
  cout<<"B";
  for(int mood=1;mood<=4;mood++)cout<<'\t'<<le(exe,data+0xd981+16*level+4*mood);
  cout<<'\n';
 }
 for(size_t p=0;p<engineers.size();p+=148){
  cout<<"H\t"<<le(engineers,p+124)<<"\n";
  cout<<"I\t"<<le(engineers,p+96)<<"\t"<<le(engineers,p+100)<<"\t"<<le(engineers,p+132)<<"\n";
  cout<<"E\t"<<name(engineers,p,40);
  for(size_t off:{60,68,80,84,88,112,116,120})cout<<'\t'<<le(engineers,p+off);
  cout<<'\n';
 }
 const char* hex="0123456789abcdef";
 for(size_t p=0;p<sponsors.size();p+=432){
  cout<<"F\t"<<p/432<<'\t'<<le(sponsors,p+44);
  for(int off:{0xc2f9f,0xc2fb7,0xc2fcf,0xc2fe7})cout<<'\t'<<le(exe,page+off+4*le(sponsors,p+40));
  cout<<'\n';
  auto base=le(sponsors,p+192);
  check(le(res,base)==1&&le(res,base+4)==50&&le(res,base+8)==50&&le(res,base+12)==1&&le(res,base+16)==2500,"Logo non riconosciuto");
  cout<<"S\t"<<name(sponsors,p,32)<<'\t'<<le(sponsors,p+40)<<'\t';
  for(unsigned char c:res.substr(base+20,2500))cout<<hex[c>>4]<<hex[c&15];
  cout<<'\n';
 }
 cout<<"L\t"<<le(exe,data+0xca08);
 for(int j=1;j<=12;j++)cout<<"\t"<<le(exe,data+0xca08+j*4);
 cout<<"\n";
 for(size_t i=0;i<19;++i){
  auto p=i*1212;
  int assembly=0;
  for(int j=1;j<=24;j++)if(!le(teams,p+348+j*20)&&le(teams,p+352+j*20)==4)assembly++;
  cout<<"U\t"<<assembly;
  for(int d=0;d<5;d++)for(int k:{900,904,908})cout<<"\t"<<le(teams,p+72*d+k);
  cout<<"\n";
  int buildings=0;
  for(int j=1;j<=24;j++)if(!le(teams,p+348+j*20) && le(teams,p+352+j*20)==2)buildings++;
  cout<<"W\t"<<buildings<<"\t"<<le(teams,p+972)<<"\t"<<le(teams,p+976);
  for(int j=0;j<5;j++)cout<<"\t"<<le(teams,p+912+12*j);
  cout<<"\n";
  cout<<"T\t"<<le(teams,p+208)<<'\n';
  for(size_t dep=0;dep<5;dep++){
   size_t n=0,total=0,bonus=0;
   for(size_t rank=0;rank<5;rank++){
    auto q=p+840+72*dep+12*rank;
    cout<<"G\t"<<le(teams,q)<<"\t"<<le(teams,q+4)<<"\t"<<le(teams,q+8)
        <<"\t"<<le(exe,page+0xc6726+4*(5*dep+rank))<<"\n";
    n+=le(teams,q); total+=le(teams,q)*le(teams,q+4);
    bonus+=le(teams,q)*le(teams,q+8);
   }
   string who=""; size_t salary=0;
   for(size_t q=0;q<engineers.size();q+=148){
    if(le(engineers,q+68)==i+1&&le(engineers,q+60)==dep+1){
     who=name(engineers,q,40); salary=le(engineers,q+88); break;
    }
   }
   cout<<"K\t"<<bonus<<"\n";
   cout<<"D\t"<<n<<'\t'<<total<<'\t'<<who<<'\t'<<salary<<'\n';
  }
 }
}
