#include "motore/stato322.hpp"
#include <cerrno>
#include <cstring>
#include <fstream>
#include <filesystem>
#include <string>
#include <memory>
#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#else
#include <unistd.h>
#endif
#include <fcntl.h>
#if __has_include(<json-c/json.h>)
#include <json-c/json.h>
#else
// ABI json-c 0.15+, per sistemi con la sola libreria runtime.
extern "C" {
struct json_object;
struct json_tokener;
json_tokener* json_tokener_new();
void json_tokener_free(json_tokener*);
void json_tokener_set_flags(json_tokener*,int);
size_t json_tokener_get_parse_end(json_tokener*);
json_object* json_tokener_parse_ex(json_tokener*,const char*,int);
int json_object_put(json_object*);
int json_object_get_type(const json_object*);
json_object* json_object_object_get(const json_object*,const char*);
size_t json_object_array_length(const json_object*);
json_object* json_object_array_get_idx(const json_object*,size_t);
int json_object_get_int(const json_object*);
int json_object_object_get_ex(const json_object*,const char*,json_object**);
const char* json_object_get_string(json_object*);
int json_object_get_string_len(const json_object*);
json_object* json_object_new_int(int);
json_object* json_object_new_string(const char*);
json_object* json_object_new_array();
int json_object_array_add(json_object*,json_object*);
int json_object_object_add(json_object*,const char*,json_object*);
const char* json_object_to_json_string_ext(json_object*,int);
}
constexpr int json_type_string=6,json_type_object=4,json_type_array=5,json_type_int=3;
constexpr int JSON_TOKENER_VALIDATE_UTF8=16,JSON_C_TO_STRING_PLAIN=0;
#endif

namespace {
constexpr size_t limit=16*1024*1024;
thread_local std::string result;
bool valid_index(json_object* j,int size){
    return j && json_object_get_type(j)==json_type_int &&
           json_object_get_int(j)>=0 && json_object_get_int(j)<size;
}
// Il caricamento normalizza in memoria. Il file cambia solo al salvataggio.
bool decode(json_object* root,carriera::Stato& state){
    auto team=json_object_object_get(root,"team");
    auto pair=json_object_object_get(root,"pair");
    if(!valid_index(team,19) || !pair || json_object_get_type(pair)!=json_type_array ||
       json_object_array_length(pair)!=2) return false;
    auto a=json_object_array_get_idx(pair,0),b=json_object_array_get_idx(pair,1);
    if(!valid_index(a,59)||!valid_index(b,59))return false;
    state={json_object_get_int(team),json_object_get_int(a),json_object_get_int(b)};
    if(!state.formazione())return false;
    json_object* stamp=nullptr;
    if(json_object_object_get_ex(root,"date",&stamp)){
        if(!stamp || json_object_get_type(stamp)!=json_type_string ||
           json_object_get_string_len(stamp)!=10 || !state.leggiData(json_object_get_string(stamp)))return false;
    }else if(json_object_object_add(root,"date",json_object_new_string("1997-01-01")))return false;
    json_object* plan=nullptr;
    size_t n=0;
    if(json_object_object_get_ex(root,"production",&plan)){
        if(!plan || json_object_get_type(plan)!=json_type_array)return false;
        n=json_object_array_length(plan);
        if(n!=8 && n!=9)return false;
        for(size_t i=0;i<n;++i){
            auto item=json_object_array_get_idx(plan,i);
            if(!valid_index(item,100))return false;
            state.piano[i]=json_object_get_int(item);
        }
    }else{
        plan=json_object_new_array();
        if(!plan || json_object_object_add(root,"production",plan))return false;
    }
    for(;n<state.piano.size();++n)
        if(json_object_array_add(plan,json_object_new_int(state.piano[n])))return false;
    return true;
}
int normalize(const std::string& data,bool career,const int* roster=nullptr){
    if(data.size()>limit)return EFBIG;
    if(data.find('\0')!=std::string::npos)return EINVAL;
    std::unique_ptr<json_tokener,decltype(&json_tokener_free)> parser(json_tokener_new(),json_tokener_free);
    if(!parser)return ENOMEM;
    json_tokener_set_flags(parser.get(),JSON_TOKENER_VALIDATE_UTF8);
    std::unique_ptr<json_object,decltype(&json_object_put)> root(
        json_tokener_parse_ex(parser.get(),data.c_str(),int(data.size()+1)),json_object_put);
    if(!root || json_object_get_type(root.get())!=json_type_object)return EINVAL;
    if(json_tokener_get_parse_end(parser.get())<data.size())return EINVAL;
    if(career){
        carriera::Stato state{};
        if(!decode(root.get(),state) || !state.formazione(roster))return EINVAL;
    }
    auto encoded=json_object_to_json_string_ext(root.get(),JSON_C_TO_STRING_PLAIN);
    if(!encoded)return ENOMEM;
    result=encoded;
    return result.size()>limit?EFBIG:0;
}
}
extern "C" int load_game(const char* path,int career,const char** out,const int* roster) try {
    std::ifstream file(std::filesystem::u8path(path),std::ios::binary|std::ios::ate);
    if(!file)return errno?errno:EIO;
    auto length=file.tellg();
    if(length<0 || size_t(length)>limit)return EFBIG;
    std::string raw(size_t(length),'\0');
    if(!file.seekg(0).read(raw.data(),length))return EIO;
    int err=normalize(raw,career,roster);
    if(!err)*out=result.c_str();
    return err;
} catch(...) {return ENOMEM;}

extern "C" int save_game(const char* path,int career,const char* data,const int* roster) try {
    int err=normalize(data,career,roster);
    if(err)return err;
#ifdef _WIN32
    auto target=std::filesystem::u8path(path);
    auto tmp=target.wstring()+L".tmp-"+std::to_wstring(GetCurrentProcessId())+L"-"+std::to_wstring(GetTickCount64());
    HANDLE fd=CreateFileW(tmp.c_str(),GENERIC_WRITE,0,nullptr,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,nullptr);
    if(fd==INVALID_HANDLE_VALUE)return EACCES;
    DWORD written=0;
    bool ok=WriteFile(fd,result.data(),DWORD(result.size()),&written,nullptr)
            &&written==result.size()&&FlushFileBuffers(fd);
    if(!CloseHandle(fd))ok=false;
    if(!ok||!MoveFileExW(tmp.c_str(),target.c_str(),MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH)){
        DeleteFileW(tmp.c_str());
        return EIO;
    }
#else
    std::string name(path),tmp=name+".XXXXXX";
    auto slash=name.find_last_of('/');
    auto dir=slash==std::string::npos?".":name.substr(0,slash+1);
    int fd=mkstemp(tmp.data());
    if(fd<0)return errno;
    size_t pos=0;
    while(pos<result.size()){
        auto n=write(fd,result.data()+pos,result.size()-pos);
        if(n<0 && errno==EINTR)continue;
        if(n<=0){err=n<0?errno:EIO;break;}
        pos+=n;
    }
    if(!err && fsync(fd))err=errno;
    if(close(fd) && !err)err=errno;
    if(!err && rename(tmp.c_str(),path))err=errno;
    if(err){unlink(tmp.c_str());return err;}
    int folder=open(dir.c_str(),O_DIRECTORY|O_RDONLY);
    if(folder>=0){fsync(folder);close(folder);}
#endif
    return 0;
} catch(...) {return ENOMEM;}
