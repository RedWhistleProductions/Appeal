#pragma once
#include <filesystem>
#include <map>
#include <string>
#include <vector>
namespace Apps {
namespace fs=std::filesystem;
struct Manifest { std::string id,name,type,entry,module; fs::path root; bool packaged=false; };
fs::path Engine_Root();
fs::path User_Data();
fs::path Library();
bool Installed(const fs::path &root);
std::map<std::string,std::string> Read_JSON(const fs::path &file);
Manifest Open(const fs::path &source);
fs::path Create_Project(const std::string &name,const std::string &type);
fs::path Install(const fs::path &source);
void Create_Zip(const fs::path &source,const fs::path &output);
bool Open_Document(const fs::path &file);
int Start(const std::vector<std::string> &arguments);
int Process(const std::vector<std::string> &arguments,std::string *output=nullptr,const fs::path &directory={});
fs::path Executable();
fs::path Contained(const fs::path &root,const std::string &relative);
}
