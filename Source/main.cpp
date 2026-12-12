#include "Appeal.h"
#include "Script_Compiler.h"
#include "App_Package.h"
#include <cstdlib>
#include <filesystem>
#include <iostream>
#include <algorithm>
#include <sstream>
#include <cctype>
namespace fs=std::filesystem;
static int Browse_Text(std::filesystem::path folder)
{
    folder=std::filesystem::absolute(folder);
    for(;;){
        std::cout<<"\n"<<folder.generic_string()<<"\n";
        std::vector<std::filesystem::path> entries;
        if(std::filesystem::is_directory(folder))for(auto &e:std::filesystem::directory_iterator(folder))entries.push_back(e.path());
        std::sort(entries.begin(),entries.end());
        for(size_t i=0;i<entries.size();++i)std::cout<<i+1<<"  "<<(std::filesystem::is_directory(entries[i])?"[folder] ":"")<<entries[i].filename().string()<<"\n";
        std::cout<<"cd <number/path>, open <number/path>, edit <number/path>, install <number/path>, back, quit\n> "<<std::flush;
        std::string line;if(!std::getline(std::cin,line)||line=="quit")return 0;
        if(line=="back"){folder=folder.parent_path();continue;}
        auto space=line.find(' ');if(space==std::string::npos)continue;
        auto command=line.substr(0,space),value=line.substr(space+1);std::filesystem::path selected;
        try{size_t end=0;auto index=std::stoul(value,&end);if(end==value.size()&&index>0&&index<=entries.size())selected=entries[index-1];}catch(...){}
        if(selected.empty())selected=std::filesystem::path(value).is_absolute()?std::filesystem::path(value):folder/value;
        try{
            if(command=="cd"){if(!std::filesystem::is_directory(selected))throw std::runtime_error("Not a directory");folder=std::filesystem::canonical(selected);}
            else if(command=="install")std::cout<<Apps::Install(selected).generic_string()<<"\n";
            else if(command=="open"){if(std::filesystem::is_directory(selected)||selected.filename()=="App.json")Apps::Open(selected);Apps::Start({Apps::Executable().string(),selected.string()});}
            else if(command=="edit"){if(selected.filename()=="App.json")selected=selected.parent_path();Apps::Read_JSON(selected/"App.json");auto editor=Apps::Engine_Root()/"Apps/Utility/Game_Editor";if(!std::filesystem::exists(editor/"App.json"))editor=Apps::Library()/"Utility/Game_Editor";if(!std::filesystem::exists(editor/"App.json"))throw std::runtime_error("Install Game Editor first");Apps::Start({Apps::Executable().string(),editor.string(),"--project",selected.string()});}
        }catch(const std::exception &e){std::cout<<e.what()<<"\n";}
    }
}
int main(int argc,char *argv[])
{
    // Preserve an explicit caller override before the engine configures modules.
    auto configured=std::getenv("APPEAL_RESOURCE_FOLDER");std::string resources=configured?configured:"";
    Appeal app;if(!resources.empty())app.Set_Resource_Folder(resources);
    try {
        if(argc>1&&std::string(argv[1])=="--help"){
            std::cout<<"Appeal <app-folder|App.json|archive|script> [--project <game-folder>] [--entry <relative-script>]\n"
                     <<"Appeal --install <app-or-component-package>\nAppeal --package <project-folder> <output.zip>\n"
                     <<"Appeal --new <Game|Utility|Other> <name>\nAppeal --inspect <app>\nAppeal --browse [folder]\nAppeal --compile <project-folder|script> [output.AppealC]\nAppeal --storyboard [game-project]\n";return 0;
        }
        if(argc>1&&std::string(argv[1])=="--storyboard"){
            if(argc>3)throw std::runtime_error("Usage: Appeal --storyboard [game-project]");
            auto editor=Apps::Engine_Root()/"Apps/Utility/Storyboard";
            auto entry=app.Open_App(editor.string());
            if(argc>2)app.Data_Manager.Variables["Storyboard_Project"]=fs::absolute(argv[2]).generic_string();
            app.Run(entry);return app.Failed?1:0;
        }
        // A disposable test worker owns one real interpreter. The GUI never
        // executes game code in its own process. EOF/reset destroys all state.
        if(argc>1&&std::string(argv[1])=="--story-session"){
            if(argc!=4)throw std::runtime_error("Usage: --story-session <project> <response-token>");
            fs::path project=fs::canonical(argv[2]);
            if(fs::exists(project/"App.json"))app.Open_App(project.string());
            else app.Set_Resource_Folder(project.string());
            app.Strict_Commands=true;
            std::string script;
            while(std::getline(std::cin,script)){
                app.Failed=false;
                try {
                    auto file=Apps::Contained(project,script);
                    if(file.extension()!=".appeal"&&file.extension()!=".Appeal")throw std::runtime_error("Expected an Appeal script");
                    if(!fs::is_regular_file(file))throw std::runtime_error("Missing script: "+script);
                    app.Run(file.generic_string());
                }catch(const std::exception &e){app.Failed=true;std::cerr<<e.what()<<std::endl;}
                // Done may leave nested callers on the stack; never resume them.
                app.Finish_Test_Run();
                std::cout<<'\n'<<argv[3]<<' '<<(app.Failed?"error":"returned")<<std::endl;
                if(app.Failed)return 1; // A failed worker is replaced before reuse.
            }
            return 0;
        }
        if(argc>1&&std::string(argv[1])=="--browse")return Browse_Text(argc>2?fs::path(argv[2]):Apps::Library());
        if(argc>1&&std::string(argv[1])=="--new"){
            if(argc!=4)throw std::runtime_error("Usage: Appeal --new <Game|Utility|Other> <project-name>");
            std::cout<<Apps::Create_Project(argv[3],argv[2]).generic_string()<<'\n';return 0;
        }
        if(argc>1&&std::string(argv[1])=="--install"){
            if(argc!=3)throw std::runtime_error("Usage: Appeal --install <app-or-component-folder|archive>");
            std::cout<<Apps::Install(argv[2]).generic_string()<<'\n';return 0;
        }
        if(argc>1&&std::string(argv[1])=="--package"){
            if(argc!=4)throw std::runtime_error("Usage: Appeal --package <project-folder> <output.zip>");
            Apps::Create_Zip(argv[2],argv[3]);std::cout<<"Created "<<argv[3]<<'\n';return 0;
        }
        if(argc>1&&std::string(argv[1])=="--inspect"){
            if(argc!=3)throw std::runtime_error("Usage: Appeal --inspect <app-folder|archive>");
            auto m=Apps::Open(argv[2]);std::cout<<m.id<<'\n'<<m.type<<'\n'<<m.entry<<'\n';return 0;
        }
        if(argc>1&&std::string(argv[1])=="--compile"){
            if(argc<3||argc>4)throw std::runtime_error("Usage: Appeal --compile <project-folder|Main.Appeal> [output.AppealC]");
            fs::path input(argv[2]);std::string root=app.Resource_Folder;
            if(fs::is_directory(input)&&(fs::exists(input/"App.json")||fs::is_regular_file(input/"Appeal/Main.Appeal"))){auto m=Apps::Open(input);input=Apps::Contained(m.root,m.entry);root=m.root.generic_string();}
            else if(fs::is_directory(input))input/="Main.Appeal";
            fs::path output=input;output.replace_extension(".AppealC");if(argc==4)output=argv[3];
            Compile_Script(input.string(),output.string(),root);std::cout<<"Compiled script: "<<output.string()<<'\n';return 0;
        }
        std::string source=argc>1?argv[1]:(fs::path(app.Installation_Folder)/"Apps/Utility/Browser").generic_string();
        std::string project,entry;
        for(int i=2;i<argc;++i){std::string arg=argv[i];if((arg=="--project"||arg=="--entry")&&i+1<argc){if(arg=="--project")project=argv[++i];else entry=argv[++i];}else throw std::runtime_error("Unknown launch argument: "+arg);}
        fs::path path(source);
        auto extension=path.extension().string();
        std::transform(extension.begin(),extension.end(),extension.begin(),[](unsigned char c){return char(std::tolower(c));});
        if(Apps::Open_Document(path))return 0;
        if(fs::is_directory(path)||extension==".zip"||extension==".tar"||extension==".gz"||extension==".tgz"||extension==".xz"||extension==".7z"||extension==".apkg"||path.filename()=="App.json"){
            source=app.Open_App(source,project);if(!entry.empty())source=Apps::Contained(app.App_Folder,entry).generic_string();
        }else{
            auto resolved=app.Resolve_Script(source);fs::path file=fs::absolute(resolved);
            if(fs::is_regular_file(file)){
                auto parent=file.parent_path();while(parent.has_parent_path()&&parent!=parent.parent_path()){
                    if(fs::is_regular_file(parent/"App.json")||fs::is_regular_file(parent/"Appeal/Main.Appeal")){app.Open_App(parent.generic_string(),project);break;}parent=parent.parent_path();
                }
                source=file.generic_string();
            }
        }
        app.Run(source);return app.Failed?1:0;
    }catch(const std::exception &e){std::cerr<<"Appeal: "<<e.what()<<'\n';return 1;}
}
