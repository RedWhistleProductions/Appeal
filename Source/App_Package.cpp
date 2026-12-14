#include "App_Package.h"
#include <algorithm>
#include <chrono>
#include <cctype>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <stdexcept>
#include <thread>
#ifdef _WIN32
#include <windows.h>
#else
#include <unistd.h>
#include <sys/wait.h>
#endif
namespace Apps {
static fs::path Environment(const char *key){auto p=std::getenv(key);return p&&*p?fs::path(p):fs::path();}
fs::path Executable(){
#ifdef _WIN32
 wchar_t path[32768];DWORD n=GetModuleFileNameW(nullptr,path,32768);if(n&&n<32768)return fs::path(std::wstring(path,n));
#else
 char path[8192];auto n=readlink("/proc/self/exe",path,sizeof(path));if(n>0)return fs::path(std::string(path,n));
#endif
 return fs::absolute("Appeal");
}
fs::path Engine_Root(){
 auto p=Environment("APPEAL_HOME");if(!p.empty())return fs::weakly_canonical(p);
 p=Executable().parent_path();if(fs::is_directory(p/"Modules")||fs::is_directory(p/"Resources/Modules"))return p;
 if(fs::is_directory("Modules")||fs::is_directory("Resources/Modules"))return fs::current_path();
 return p;
}
fs::path User_Data(){
 auto p=Environment("APPEAL_DATA_FOLDER");if(!p.empty())return fs::absolute(p);
#ifdef _WIN32
 p=Environment("LOCALAPPDATA");if(!p.empty())return p/"Appeal";
#endif
 p=Environment("HOME");if(p.empty())p=Environment("USERPROFILE");if(p.empty())p=fs::temp_directory_path();return p/".appeal";
}
fs::path Library(){auto p=Environment("APPEAL_APPS_FOLDER");if(!p.empty())return fs::absolute(p);return User_Data()/"Apps";}
static bool Within(const fs::path &root,const fs::path &file){auto a=fs::weakly_canonical(root),b=fs::weakly_canonical(file);auto i=a.begin(),j=b.begin();for(;i!=a.end();++i,++j)if(j==b.end()||*i!=*j)return false;return true;}
bool Installed(const fs::path &root){return Within(Library(),root);}
fs::path Contained(const fs::path &root,const std::string &name){
 std::string text=name;std::replace(text.begin(),text.end(),'\\','/');fs::path p(text);
 if(text.empty()||p.is_absolute()||p.has_root_name()||text.find(':')!=std::string::npos)throw std::runtime_error("Expected a package-relative path: "+name);
 for(auto &part:p)if(part=="..")throw std::runtime_error("Package path escapes its folder: "+name);
 auto full=root/p;if(!Within(root,full))throw std::runtime_error("Package path escapes its folder: "+name);return full;
}
// Small strict JSON reader for manifests. Unknown structured fields are parsed,
// not executed; root string properties are returned to the package loader.
class JSON {
 std::string text;size_t at=0;int depth=0;
 void space(){while(at<text.size()&&std::isspace(static_cast<unsigned char>(text[at])))++at;}
 char take(){if(at==text.size())throw std::runtime_error("Incomplete package JSON");return text[at++];}
 void expect(char c){space();if(take()!=c)throw std::runtime_error("Invalid package JSON");}
 std::string str(){expect('"');std::string s;for(;;){char c=take();if(c=='"')break;if(static_cast<unsigned char>(c)<32)throw std::runtime_error("Control character in manifest");if(c=='\\'){c=take();switch(c){case '"':case '\\':case '/':s+=c;break;case 'n':s+='\n';break;case 'r':s+='\r';break;case 't':s+='\t';break;case 'b':s+='\b';break;case 'f':s+='\f';break;case 'u':{unsigned value=0;for(int i=0;i<4;++i){char h=take();int v=h>='0'&&h<='9'?h-'0':h>='a'&&h<='f'?h-'a'+10:h>='A'&&h<='F'?h-'A'+10:-1;if(v<0)throw std::runtime_error("Invalid JSON unicode escape");value=value*16+v;}if(value>=0xd800&&value<=0xdfff)throw std::runtime_error("Use UTF-8 for non-BMP manifest text");if(value<128)s+=char(value);else if(value<2048){s+=char(0xc0|(value>>6));s+=char(0x80|(value&63));}else{s+=char(0xe0|(value>>12));s+=char(0x80|((value>>6)&63));s+=char(0x80|(value&63));}break;}default:throw std::runtime_error("Invalid JSON escape");}}else s+=c;}return s;}
 std::string value(){space();if(++depth>64)throw std::runtime_error("Manifest nesting too deep");std::string s;if(at==text.size())throw std::runtime_error("Missing JSON value");char c=text[at];if(c=='"')s=str();else if(c=='{'||c=='['){char close=c=='{'?'}':']';++at;space();if(at<text.size()&&text[at]!=close){for(;;){if(c=='{'){str();expect(':');}value();space();if(at<text.size()&&text[at]==','){++at;continue;}break;}}expect(close);}else{size_t begin=at;while(at<text.size()&&!std::isspace(static_cast<unsigned char>(text[at]))&&text[at]!=','&&text[at]!=']'&&text[at]!='}')++at;auto token=text.substr(begin,at-begin);if(token!="true"&&token!="false"&&token!="null"){std::istringstream number(token);double v;number>>v;if(!number||!number.eof())throw std::runtime_error("Invalid JSON value");}}--depth;return s;}
public:
 explicit JSON(std::string s):text(std::move(s)){if(text.rfind("\xef\xbb\xbf",0)==0)at=3;}
 std::map<std::string,std::string> read(){std::map<std::string,std::string> result;expect('{');space();if(at<text.size()&&text[at]!='}')for(;;){auto key=str();expect(':');if(result.count(key))throw std::runtime_error("Duplicate manifest key: "+key);result[key]=value();space();if(at<text.size()&&text[at]==','){++at;continue;}break;}expect('}');space();if(at!=text.size())throw std::runtime_error("Trailing manifest data");return result;}
};
std::map<std::string,std::string> Read_JSON(const fs::path &path){std::ifstream in(path,std::ios::binary);if(!in)throw std::runtime_error("Missing manifest: "+path.string());std::string text((std::istreambuf_iterator<char>(in)),{});if(text.size()>1048576)throw std::runtime_error("Manifest too large");return JSON(text).read();}
static bool Identifier(const std::string &s){return !s.empty()&&s!="."&&s!=".."&&std::all_of(s.begin(),s.end(),[](unsigned char c){return std::isalnum(c)||c=='_'||c=='-'||c=='.';});}
#ifdef _WIN32
static std::wstring Wide(const std::string &s){int n=MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,s.data(),int(s.size()),nullptr,0);if(!n)throw std::runtime_error("Invalid UTF-8 process argument");std::wstring w(n,L' ');MultiByteToWideChar(CP_UTF8,0,s.data(),int(s.size()),&w[0],n);return w;}
static std::wstring Quote(const std::wstring &s){std::wstring out=L"\"";size_t slash=0;for(wchar_t c:s){if(c==L'\\'){++slash;continue;}if(c==L'"')out.append(slash*2+1,L'\\');else out.append(slash,L'\\');slash=0;out+=c;}out.append(slash*2,L'\\');return out+L'"';}
#endif
int Process(const std::vector<std::string> &args,std::string *output,const fs::path &directory){
 if(args.empty())throw std::runtime_error("Empty process command");
 bool overflow=false;
#ifdef _WIN32
 std::wstring command;for(auto &a:args){if(!command.empty())command+=L' ';command+=Quote(Wide(a));}
 STARTUPINFOW si{};si.cb=sizeof(si);PROCESS_INFORMATION pi{};HANDLE read=nullptr,write=nullptr;
 if(output){SECURITY_ATTRIBUTES sa{sizeof(sa),nullptr,TRUE};if(!CreatePipe(&read,&write,&sa,0))throw std::runtime_error("Cannot create output pipe");SetHandleInformation(read,HANDLE_FLAG_INHERIT,0);si.dwFlags|=STARTF_USESTDHANDLES;si.hStdOutput=write;si.hStdError=write;si.hStdInput=GetStdHandle(STD_INPUT_HANDLE);}
 std::wstring work=directory.wstring();
 if(!CreateProcessW(nullptr,&command[0],nullptr,nullptr,output?TRUE:FALSE,output?CREATE_NO_WINDOW:0,nullptr,work.empty()?nullptr:work.c_str(),&si,&pi)){if(read)CloseHandle(read);if(write)CloseHandle(write);throw std::runtime_error("Cannot start "+args[0]);}
 if(output){CloseHandle(write);char buffer[8192];DWORD n;while(ReadFile(read,buffer,sizeof(buffer),&n,nullptr)&&n){if(output->size()+n<33554432)output->append(buffer,n);else overflow=true;}CloseHandle(read);}
 WaitForSingleObject(pi.hProcess,INFINITE);DWORD code=1;GetExitCodeProcess(pi.hProcess,&code);CloseHandle(pi.hProcess);CloseHandle(pi.hThread);if(overflow)throw std::runtime_error("Package listing exceeds supported size");return int(code);
#else
 int pipefd[2];if(output&&pipe(pipefd))throw std::runtime_error("Cannot create output pipe");pid_t child=fork();if(child<0)throw std::runtime_error("Cannot start child process");if(child==0){if(!directory.empty()&&chdir(directory.c_str())!=0)_exit(127);if(output){close(pipefd[0]);dup2(pipefd[1],1);dup2(pipefd[1],2);close(pipefd[1]);}std::vector<char*> argv;for(auto &a:args)argv.push_back(const_cast<char*>(a.c_str()));argv.push_back(nullptr);execvp(argv[0],argv.data());_exit(127);}if(output){close(pipefd[1]);char buffer[8192];ssize_t n;while((n=read(pipefd[0],buffer,sizeof(buffer)))>0)if(output->size()+n<33554432)output->append(buffer,n);else overflow=true;close(pipefd[0]);}int status;waitpid(child,&status,0);if(overflow)throw std::runtime_error("Package listing exceeds supported size");return WIFEXITED(status)?WEXITSTATUS(status):1;
#endif
}
int Start(const std::vector<std::string> &args){
#ifdef _WIN32
 std::wstring command;for(auto &a:args){if(!command.empty())command+=L' ';command+=Quote(Wide(a));}
 STARTUPINFOW si{};si.cb=sizeof(si);PROCESS_INFORMATION pi{};
 if(!CreateProcessW(nullptr,&command[0],nullptr,nullptr,FALSE,0,nullptr,nullptr,&si,&pi))throw std::runtime_error("Cannot launch application");
 CloseHandle(pi.hProcess);CloseHandle(pi.hThread);return 0;
#else
 pid_t child=fork();if(child<0)throw std::runtime_error("Cannot launch application");if(child==0){if(fork()>0)_exit(0);setsid();std::vector<char*> argv;for(auto &a:args)argv.push_back(const_cast<char*>(a.c_str()));argv.push_back(nullptr);execvp(argv[0],argv.data());_exit(127);}int status;waitpid(child,&status,0);return 0;
#endif
}
bool Open_Document(const fs::path &file){
    if(file.filename()=="App.json"||file.filename()=="Package.json")return false;
    auto ext=file.extension().string();std::transform(ext.begin(),ext.end(),ext.begin(),[](unsigned char c){return char(std::tolower(c));});
    const std::vector<std::string> types={".html",".htm",".md",".txt",".pdf",".json",".png",".jpg",".jpeg",".bmp",".wav",".ogg",".mp3",".mp4"};
    if(std::find(types.begin(),types.end(),ext)==types.end())return false;
    if(!fs::is_regular_file(file))throw std::runtime_error("File not found");
#ifdef _WIN32
    Start({"explorer.exe",fs::absolute(file).string()});
#else
    Start({"xdg-open",fs::absolute(file).string()});
#endif
    return true;
}
static std::string Tar(){
#ifdef _WIN32
 wchar_t dir[MAX_PATH];auto n=GetSystemDirectoryW(dir,MAX_PATH);if(n)return (fs::path(dir)/"tar.exe").u8string();
#else
 // GNU tar cannot read ZIP/.apkg archives. libarchive handles every supported
 // package format using the same listing and path validation as Windows tar.
 return "bsdtar";
#endif
 return "tar";
}
static fs::path Unique(const fs::path &parent){fs::create_directories(parent);for(int i=0;i<100;++i){auto p=parent/("stage-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count())+"-"+std::to_string(i));if(fs::create_directory(p))return p;}throw std::runtime_error("Cannot create package staging folder");}
static void Rename(const fs::path &source,const fs::path &target){
    std::error_code error;
    for(int attempt=0;attempt<20;++attempt){
        fs::rename(source,target,error);
        if(!error)return;
        if(fs::exists(target))break;
        if(error!=std::errc::permission_denied&&error!=std::errc::device_or_resource_busy)break;
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }
    throw fs::filesystem_error("Cannot finish staged installation",source,target,error);
}
static void Tree(const fs::path &from,const fs::path &to){
 if(Within(from,to))throw std::runtime_error("Cannot copy a project into itself");
 fs::create_directories(to);for(fs::recursive_directory_iterator i(from),end;i!=end;++i){auto p=fs::relative(i->path(),from);auto name=i->path().filename().string();if(i->is_directory()&&(name==".git"||name=="obj"||name=="OBJ"||name=="build"||name==".deps"||name=="Dev_Docs"||name=="Dev Docs")){i.disable_recursion_pending();continue;}if(i->is_symlink())throw std::runtime_error("Package links are not supported");auto target=Contained(to,p.generic_string());if(i->is_directory())fs::create_directories(target);else if(i->is_regular_file()){fs::create_directories(target.parent_path());fs::copy_file(i->path(),target,fs::copy_options::overwrite_existing);}}
}
static bool App_Root(const fs::path &root){
 return fs::is_regular_file(root/"App.json")||fs::is_regular_file(root/"Appeal/Main.Appeal");
}
static fs::path Package_Root(fs::path source){
 if(fs::is_regular_file(source)&&(source.filename()=="App.json"||source.filename()=="Package.json"))return source.parent_path();
 if(fs::is_directory(source))return fs::canonical(source);
 if(!fs::is_regular_file(source))throw std::runtime_error("Package not found: "+source.string());
 auto extension=source.extension().string();std::transform(extension.begin(),extension.end(),extension.begin(),[](unsigned char c){return char(std::tolower(c));});
 if(extension!=".zip"&&extension!=".tar"&&extension!=".gz"&&extension!=".tgz"&&extension!=".xz"&&extension!=".7z"&&extension!=".apkg")throw std::runtime_error("Unsupported app package extension");
 auto absolute=fs::canonical(source);std::string listing,types;
 if(Process({Tar(),"-tf",absolute.u8string()},&listing)!=0)throw std::runtime_error("Cannot list package: "+listing);
 auto cache=User_Data()/"Cache";fs::create_directories(cache);std::istringstream lines(listing);std::string line;size_t count=0;
 while(std::getline(lines,line)){if(!line.empty()&&line.back()=='\r')line.pop_back();if(line.empty())continue;if(++count>100000)throw std::runtime_error("Too many archive entries");Contained(cache,line);}
 if(!count)throw std::runtime_error("Empty archive");
 if(Process({Tar(),"-tvf",absolute.u8string()},&types)!=0)throw std::runtime_error("Cannot inspect archive entries");
 std::istringstream rows(types);while(std::getline(rows,line))if(!line.empty()&&(line[0]!='-'&&line[0]!='d'))throw std::runtime_error("Archive links/devices are not supported");
 if(types.find(" link to ")!=std::string::npos||types.find(" -> ")!=std::string::npos)throw std::runtime_error("Archive links are not supported");
 std::ostringstream key;key<<std::hex<<std::hash<std::string>{}(absolute.u8string()+std::to_string(fs::file_size(source))+std::to_string(fs::last_write_time(source).time_since_epoch().count()));auto ready=cache/key.str();
 if(fs::is_directory(ready))return ready;
 auto stage=Unique(cache);try{std::string errors;if(Process({Tar(),"-xf",absolute.u8string(),"-C",stage.u8string(),"--no-same-owner","--no-same-permissions"},&errors)!=0)throw std::runtime_error("Cannot extract package: "+errors);
 for(auto &entry:fs::recursive_directory_iterator(stage)){if(entry.is_symlink()||!Within(stage,entry.path()))throw std::runtime_error("Unsafe extracted package path");}
 fs::path content=stage;if(!App_Root(content)&&!fs::exists(content/"Package.json")){std::vector<fs::path> dirs;for(auto &e:fs::directory_iterator(stage))dirs.push_back(e.path());if(dirs.size()!=1||!fs::is_directory(dirs[0]))throw std::runtime_error("Package requires Appeal/Main.Appeal, App.json or Package.json at its root");content=dirs[0];if(!App_Root(content)&&!fs::exists(content/"Package.json"))throw std::runtime_error("Missing Appeal/Main.Appeal or package manifest");}
 if(content==stage)Rename(stage,ready);else {Rename(content,ready);fs::remove(stage);}return ready;
 }catch(...){fs::remove_all(stage);throw;}
}
Manifest Open(const fs::path &input){
 auto source=fs::absolute(input);auto root=Package_Root(source);Manifest m;m.root=root;
 m.packaged=!fs::is_directory(source)&&source.filename()!="App.json";
 if(fs::is_regular_file(root/"App.json")){
  auto data=Read_JSON(root/"App.json");m.id=data["id"];m.name=data["name"];m.type=data["type"];m.entry=data["entry"];
  if(data["schema"]!="appeal.app.v1"||!Identifier(m.id)||(m.type!="Game"&&m.type!="Utility"&&m.type!="Other"))throw std::runtime_error("Invalid App.json schema, id or type");
 }else{
  if(!App_Root(root))throw std::runtime_error("App requires Appeal/Main.Appeal or App.json");
  m.name=m.packaged?source.stem().string():root.filename().string();m.type="Other";
  for(unsigned char c:m.name)m.id+=std::isalnum(c)||c=='-'||c=='_'?char(c):'_';
  if(!Identifier(m.id))throw std::runtime_error("Invalid app folder/archive name");
 }
 if(m.entry.empty())m.entry="Appeal/Main.Appeal";
 auto entry=Contained(root,m.entry);if(!fs::is_regular_file(entry))throw std::runtime_error("Missing app entry: "+entry.string());return m;
}
static std::string JSON_String(const std::string &text){std::ostringstream out;out<<'"';for(unsigned char c:text){if(c=='"'||c=='\\')out<<'\\'<<char(c);else if(c<32)out<<"\\u"<<std::hex<<std::setw(4)<<std::setfill('0')<<int(c);else out<<char(c);}out<<'"';return out.str();}
fs::path Create_Project(const std::string &name,const std::string &type){
 if(name.empty()||(type!="Game"&&type!="Utility"&&type!="Other"))throw std::runtime_error("Enter a project name and valid app type");
 std::string id;for(unsigned char c:name)id+=std::isalnum(c)||c=='-'||c=='_'?char(c):'_';
 if(!Identifier(id))throw std::runtime_error("Invalid project name");
 auto dest=Library()/type/id;
 if(fs::exists(dest))throw std::runtime_error("Project already exists; existing files were preserved");
 fs::create_directories(dest.parent_path());auto stage=Unique(dest.parent_path());try{
 for(auto folder:{"Appeal","Graphics/Sprites/Examples","Audio/Music","Audio/SFX","Storage","Story","Video"}){fs::create_directories(stage/folder);std::ofstream marker(stage/folder/".gitkeep");}
 std::ofstream manifest(stage/"App.json");manifest<<"{\n  \"schema\": \"appeal.app.v1\",\n  \"id\": "<<JSON_String(id)<<",\n  \"name\": "<<JSON_String(name)<<",\n  \"type\": "<<JSON_String(type)<<",\n  \"entry\": \"Appeal/Main.Appeal\",\n  \"version\": \"0.1.0\"\n}\n";manifest.close();if(!manifest)throw std::runtime_error("Cannot write project manifest");
 auto examples=Engine_Root()/"Resources/Examples/Getting_Started/Graphics/Sprites/Examples";
 for(auto name:{"Transparent.png","Place_Holder_Tiles.png"})if(fs::is_regular_file(examples/name))fs::copy_file(examples/name,stage/"Graphics/Sprites/Examples"/name);
 Rename(stage,dest);return dest;
 }catch(...){fs::remove_all(stage);throw;}
}
fs::path Install(const fs::path &source){auto root=Package_Root(fs::absolute(source));if(App_Root(root)){auto m=Open(source);auto dest=Library()/m.type/m.id;if(fs::exists(dest))throw std::runtime_error("App already installed; existing project was preserved: "+dest.string());fs::create_directories(dest.parent_path());auto stage=Unique(dest.parent_path());try{Tree(root,stage);
 if(!fs::exists(stage/"App.json")){
  std::ofstream manifest(stage/"App.json");manifest<<"{\n  \"schema\": \"appeal.app.v1\",\n  \"id\": "<<JSON_String(m.id)<<",\n  \"name\": "<<JSON_String(m.name)<<",\n  \"type\": "<<JSON_String(m.type)<<",\n  \"entry\": "<<JSON_String(m.entry)<<"\n}\n";
  manifest.close();if(!manifest)throw std::runtime_error("Cannot write installed app manifest");
 }
 Rename(stage,dest);}catch(...){fs::remove_all(stage);throw;}return dest;}
 auto m=Read_JSON(root/"Package.json");if(m["schema"]!="appeal.package.v1"||!Identifier(m["id"]))throw std::runtime_error("Invalid component manifest");fs::path dest;auto engine=Engine_Root();if(m["type"]=="Module")dest=engine/"Modules"/m["id"];else if(m["type"]=="Extension")dest=engine/"Extensions"/m["id"];else if(m["type"]=="Plugin"&&Identifier(m["module"]))dest=engine/"Plugins"/m["module"]/m["id"];else throw std::runtime_error("Invalid component type/module");
#ifdef _WIN32
 auto binary=m["id"]+".dll";
#else
 auto binary=m["id"]+".so";
#endif
 if(!fs::is_regular_file(root/binary))throw std::runtime_error("Component binary missing: "+binary);
 if(fs::exists(dest))throw std::runtime_error("Component already installed; existing files were preserved");
 auto exampleName=m["examples"].empty()?m["id"]+"_Examples":m["examples"];if(!Identifier(exampleName))throw std::runtime_error("Invalid examples folder");fs::path example=root/exampleName,exampleDest=engine/"Resources/Examples"/exampleName;
 if(fs::exists(example)&&fs::exists(exampleDest))throw std::runtime_error("Examples already installed; existing examples were preserved");
 fs::create_directories(dest.parent_path());auto stage=Unique(dest.parent_path());fs::path exampleStage;bool installed=false;
 try{Tree(root,stage);if(fs::is_directory(example)){fs::create_directories(exampleDest.parent_path());exampleStage=Unique(exampleDest.parent_path());Tree(example,exampleStage);}
 Rename(stage,dest);installed=true;if(!exampleStage.empty())Rename(exampleStage,exampleDest);return dest;
 }catch(...){fs::remove_all(stage);if(!exampleStage.empty())fs::remove_all(exampleStage);if(installed)fs::remove_all(dest);throw;}
}
void Create_Zip(const fs::path &source,const fs::path &output){auto root=fs::canonical(source);if(!App_Root(root)&&!fs::exists(root/"Package.json"))throw std::runtime_error("Package requires Appeal/Main.Appeal, App.json or Package.json");auto target=fs::absolute(output);if(Within(root,target))throw std::runtime_error("Output archive must be outside the project");if(fs::exists(target))throw std::runtime_error("Output archive already exists");if(!target.parent_path().empty())fs::create_directories(target.parent_path());auto stage=Unique(User_Data()/"Cache");try{Tree(root,stage);std::string errors;
 std::vector<std::string> args{Tar(),"-a","-cf",target.u8string(),"-C",stage.u8string(),"."};
 if(Process(args,&errors,stage)!=0)throw std::runtime_error("Cannot create ZIP: "+errors);
 fs::remove_all(stage);}catch(...){fs::remove_all(stage);fs::remove(target);throw;}}
}
