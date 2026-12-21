#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
#include "disc.hpp"
#include <algorithm>
#include <vector>
#include <sstream>

string encode(const Bytes& data){
 const char* alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 string out;
 unsigned bits=0, left=0;
 for(unsigned char v:data){
  bits=(bits<<8)|v;
  left+=8;
  while(left>=6){left-=6;out+=alphabet[(bits>>left)&63];}
 }
 if(left)out+=alphabet[(bits<<(6-left))&63];
 while(out.size()%4)out+='=';
 return "'"+out+"'";
}
size_t word(const Bytes& b,size_t p){
 return (unsigned char)b.at(p)+256u*(unsigned char)b.at(p+1);
}
// Modalità binaria per il visualizzatore HD. Intestazioni ASCII, dati grezzi.
struct Gallery{
 bool binary=false;
 void record(string label,size_t w,size_t h,size_t type,const Bytes& data){
  out<<label<<" "<<w<<" "<<h<<" "<<type<<" "<<data.size()<<"\n";
  out.write(data.data(),data.size());
 }
 ostream& out;
 vector<string> palettes;
 size_t pcx=0, bad=0, sprites=0, unknown=0;
 explicit Gallery(ostream& stream):out(stream){}
 void image(const Bytes& b){
  size_t w=word(b,8)+1-word(b,4),h=word(b,10)+1-word(b,6),stride=word(b,66);
  check(w&&h&&w<=stride&&h<=4096&&stride<=4096&&b.at(65)==1&&b.size()>=897,"Formato PCX");
  size_t end=b.size()-769;
  check(b[end]==12,"Palette PCX");
  Bytes pixels;
  for(size_t p=128;p<end;){
   unsigned char v=b[p++];
   size_t n=1;
   if(v>=192){n=v&63;check(n&&p<end,"RLE PCX");v=b[p++];}
   check(pixels.size()+n<=stride*h,"Eccesso dati PCX");
   pixels.append(n,v);
  }
  check(pixels.size()==stride*h,"PCX troncato");
  Bytes visible;
  for(size_t y=0;y<h;y++)visible.append(pixels,y*stride,w);
  if(binary){
   record("PCX "+to_string(pcx++),w,h,2,visible+b.substr(end+1));
   return;
  }
  out<<"['PCX "<<pcx++<<"',"<<w<<","<<h<<","<<encode(visible)<<","<<encode(b.substr(end+1))<<"],\n";
 }
 void scan(string id,const Bytes& b){
  check(b.find("PROLINE Resource File")==0,id);
  size_t groups=0,frames=0;
  size_t p=64;
  auto take=[&](){auto n=le(b,p);p+=4;return n;};
  auto block=[&](size_t n){
   check(n<=b.size()-p,id+" blocco troncato");
   auto a=b.substr(p,n);p+=n;return a;
  };
  while(p<b.size()){
   size_t t=take();
   if(t>1){
    auto a=block(t);
    if(a.compare(0,4,"\x0a\x05\x01\x08")==0)image(a);
    else if(t==768){
     for(char& c:a)c=char(min(255,int((unsigned char)c)*255/63));
     if(binary)record("PAL "+to_string(palettes.size()),256,1,3,a);
     palettes.push_back(encode(a));
    }else{unknown++;cerr<<id<<" blocco da identificare "<<p-t<<" byte "<<t<<"\n";}
    continue;
   }
   size_t w=take(),h=take(),m=take();
   check(w&&h&&w<=4096&&h<=4096&&m&&m<=10000,"Gruppo errato");
   for(size_t k=0;k<m;k++){
    auto a=block(take());
    frames++;
    Bytes pixels;
    if(t)pixels=a;
    else for(size_t i=0;i<a.size();i++){
     if(a[i])pixels+=a[i];
     else{
      if(++i==a.size()){pixels.clear();break;}
      pixels.append((unsigned char)a[i],0);
     }
     if(pixels.size()>w*h)break;
    }
    auto label=id+" "+to_string(groups)+"/"+to_string(k);
    if(pixels.size()!=w*h){bad++;cerr<<"Escluso "<<label<<"\n";continue;}
    sprites++;
    if(binary){record(label,w,h,t,pixels);continue;}
    out<<"['"<<label<<"',"<<w<<","<<h<<","<<encode(pixels)<<",null,"<<t<<"],\n";
   }
   groups++;
  }
  cerr<<id<<" gruppi "<<groups<<" frame "<<frames<<" fine "<<p<<"\n";
 }
};
int main(int argc,char** argv)try{
#ifdef _WIN32
 _setmode(_fileno(stdout),_O_BINARY);
#endif
 check(argc==2||(argc==3&&string(argv[2])=="--pack"),"Uso: gallery F1_PRO.iso > galleria.html");
 Disc disc(argv[1]);
 if(argc==3){
  Gallery g(cout);
  g.binary=true;
  cout<<"F1HD03\n";
  for(string id:{"F1_I","USER_I","ORIGIN_I"})g.scan(id,disc.get(id+".RSC"));
  cout<<"END\n";
  check(bool(cout),"Errore cache");
  return 0;
 }
 cout<<R"HTML(<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>F1man · Archivio grafico</title>
<style>
body{background:#10141c;color:#edf2fa;font:16px system-ui;margin:3vw auto;width:min(94vw,1050px)}
header{border-top:5px solid #fe5542;padding:18px 0;letter-spacing:2px;font-weight:bold}
nav{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
button,input,select{background:#242f40;color:white;border:1px solid #445166;font:inherit;border-radius:6px;padding:8px}
button{cursor:pointer}button:hover{background:#ab392b}input{width:85px}
section{margin:18px 0;display:grid;place-items:center;min-height:44vh;background:#222937;overflow:auto}
canvas{image-rendering:pixelated;max-width:100%;height:auto}
small,p{color:#bbc6db}a{color:#8ce4d0}footer{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}
</style><header>F1MAN / ARCHIVIO GRAFICO</header>
<nav><select id="src" aria-label="Archivio"><option>PCX</option><option>F1_I</option><option>USER_I</option><option>ORIGIN_I</option></select>
<button id="prev">←</button><input id="pos" type="number" min="1" value="1" aria-label="Numero immagine"><span id="count"></span><button id="next">→</button>
<label>Palette <select id="pal"><option>Grigi</option></select></label>
<label>Zoom <select id="zoom"><option>1</option><option selected>2</option><option>4</option><option>8</option></select></label></nav>
<section><canvas id="screen"></canvas></section>
<footer><strong id="info"></strong><a id="save" download="frame.png">Salva PNG</a></footer>
<p id="note"></p><small>Usa ← e → per scorrere. I numeri di gruppo e frame partono da zero.</small>
<script>const all=[
)HTML";
 Gallery g(cout);
 for(string id:{"F1_I","USER_I","ORIGIN_I"})g.scan(id,disc.get(id+".RSC"));
 cout<<"];const colors=[";
 for(auto& s:g.palettes)cout<<s<<",";
 cerr<<"PCX "<<g.pcx<<" sprite "<<g.sprites<<" esclusi "<<g.bad<<" palette "<<g.palettes.size()<<" ignoti "<<g.unknown<<"\n";
 cout<<R"HTML(];
const el=x=>document.getElementById(x), c=el('screen'), pos=el('pos'), pal=el('pal');
colors.forEach((v,i)=>pal.add(new Option(i)));
let list=[];
function draw(){
 const i=Math.min(list.length,Math.max(1,Math.trunc(+pos.value)||1));pos.value=i;
 const [name,w,h,data,own,raw]=list[i-1];
 const buf=atob(data),rgb=atob(own||colors[pal.selectedIndex-1]||'');
 pal.disabled=!!own;c.width=w;c.height=h;c.style.width=w*Number(el('zoom').value)+'px';
 const ctx=c.getContext('2d'),im=ctx.createImageData(w,h);
 for(let j=0;j<buf.length;j++){
  const v=buf.charCodeAt(j);
  for(let k=0;k<3;k++)im.data[4*j+k]=rgb?rgb.charCodeAt(3*v+k):v;
  im.data[4*j+3]=own||raw||v?255:0;
 }
 ctx.putImageData(im,0,0);
 el('info').textContent=name+' · '+w+' × '+h;
 el('note').textContent=own?'Palette incorporata nel PCX.':'Palette sperimentale. Per i frame compressi lo zero viene interpretato come trasparenza.';
 el('save').href=c.toDataURL();el('save').download=name.replace(/[^a-z0-9]/gi,'_')+'.png';
}
function reset(){
 list=all.filter(a=>a[0].startsWith(el('src').value+' '));
 pos.value=1;pos.max=list.length;el('count').textContent='/ '+list.length;draw();
}
function move(step){pos.value=(+pos.value-1+step+list.length)%list.length+1;draw()}
el('src').onchange=reset;pos.onchange=pal.onchange=el('zoom').onchange=draw;
el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);
document.onkeydown=e=>{if(['SELECT','INPUT'].includes(e.target.tagName))return;
 if(e.key==='ArrowRight')move(1);if(e.key==='ArrowLeft')move(-1)};
reset();
</script></html>)HTML";
 check(bool(cout),"Errore scrittura");
}catch(const exception& e){cerr<<e.what()<<'\n';return 1;}
