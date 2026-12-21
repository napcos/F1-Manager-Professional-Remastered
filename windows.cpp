// Launcher Windows x64 per il runtime CPython embeddable nella cartella del gioco.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <cstdio>
#include <string>
#include <vector>

int wmain(int argc,wchar_t** argv){
    wchar_t file[32768];
    DWORD size=GetModuleFileNameW(nullptr,file,32768);
    if(!size||size==32768)return 1;
    std::wstring dir(file,size);
    dir.resize(dir.find_last_of(L'\\'));
    if(!SetCurrentDirectoryW(dir.c_str()))return 1;
    auto dll=LoadLibraryExW((dir+L"\\python313.dll").c_str(),nullptr,
                            LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_DEFAULT_DIRS);
    using Main=int(*)(int,wchar_t**);
    auto run=dll?reinterpret_cast<Main>(GetProcAddress(dll,"Py_Main")):nullptr;
    if(!run){
        std::fprintf(stderr,"Impossibile caricare Python 3.13 (errore Windows %lu).\n",GetLastError());
        return 1;
    }
    wchar_t isolated[]=L"-I",noCache[]=L"-B",command[]=L"-c";
    wchar_t code[]=L"import standalone; standalone.main()";
    std::vector<wchar_t*> args{file,isolated,noCache,command,code};
    args.insert(args.end(),argv+1,argv+argc);
    args.push_back(nullptr);
    return run(int(args.size()-1),args.data());
}
