#include <cassert>
#include <cerrno>
#include <fstream>
#include <string>
#include <iostream>
#include <unistd.h>
extern "C" int load_game(const char*,int,const char**,const int*);
extern "C" int save_game(const char*,int,const char*,const int*);
int main(){
    int roster[38];
    for(int i=0;i<38;++i) roster[i]=i;
    char path[]="/tmp/f1man-state-XXXXXX";
    int fd=mkstemp(path);
    assert(fd>=0);
    close(fd);
    std::string legacy=R"({"team":2,"pair":[4,38],"production":[2,1,0,0,0,0,3,7],"extra":42})";
    std::ofstream(path)<<legacy;
    const char* text=nullptr;
    assert(!load_game(path,1,&text,roster));
    std::string normalized=text;
    assert(normalized.find("1997-01-01")!=std::string::npos);
    assert(normalized.find("[2,1,0,0,0,0,3,7,0]")!=std::string::npos);
    assert(normalized.find("\"extra\":42")!=std::string::npos);
    std::string before;
    std::getline(std::ifstream(path),before);
    assert(before==legacy);
    assert(!save_game(path,1,normalized.c_str(),roster));
    for(auto invalid:{R"({"team":2,"pair":[4,6]})",
                      R"({"team":2,"pair":[4,5],"date":"1997-02-29"})",
                      R"({"team":2,"pair":[4,5],"production":[0,0,0,0,0,0,0,0,100]})",
                      R"({"team":2,"pair":[4,5],"production":[0,false,0,0,0,0,0,0]})"}){
        assert(save_game(path,1,invalid,roster)==EINVAL);
        std::string after;
        std::getline(std::ifstream(path),after);
        assert(after==normalized);
    }
    unlink(path);
    std::cout<<"Stato carriera, migrazione e protezione file OK\n";
}
