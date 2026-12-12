#include "../Modules/Appeal_Module_Graphics/src/Storyboard_Model.h"
#include "../Modules/Appeal_Module_Graphics/src/Storyboard_Session.h"
#include <iostream>
#define CHECK(x) Storyboard::Require(bool(x),"Check failed: " #x)
using namespace Storyboard;
template<class F> void Reject(F f){bool rejected=false;try{f();}catch(const std::exception&){rejected=true;}CHECK(rejected);}
int main(int argc,char **argv){
    try {
        CHECK(argc==3);auto root=fs::canonical(argv[1]);auto engine=fs::canonical(argv[2]);Board b(root);
        CHECK(b.data.at("nodes").array.size()==3); // Python-format migration fixture.
        std::cout<<"Native migration fixture loaded"<<std::endl;
        auto legacy=b.data.at("nodes").array[0].at("id").str();auto original=b.Node(legacy).at("script").str();
        auto body=Read(b.Path(original));b.Node(legacy)["title"]="Native renamed \xe2\x98\x83";b.dirty=true;b.Save();
        CHECK(Read(b.Path(original))==body);CHECK(b.Node(legacy).at("script").str()==original);
        auto a=b.Create("Setup"), c=b.Create("Manual scene"), d=b.Create("Merge destination");
        b.Link(a,c);b.Link(a,d);b.Link(c,d);b.Link(d,d);b.data["setup"]=a;b.Save();
        std::cout<<"Native graph created and saved"<<std::endl;
        Board reopened(root);CHECK(reopened.data.Dump()==b.data.Dump());
        auto snapshot=b.Snapshot();CHECK(Read(fs::path(snapshot)/(legacy+".appeal"))==body);
        auto file=b.Path(b.Node(c).at("script").str());Atomic_Write(file,"Print Var Test_Value\nDone\n");
        auto setup=b.Path(b.Node(a).at("script").str());Atomic_Write(setup,"Set_Var Test_Value 73\nReturn\n");
        std::cout<<"Native snapshot created"<<std::endl;
        Session session;
        auto run=[&](const std::string &id){session.log.clear();session.Run(engine,b,b.Node(id).at("script").str());auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(8);while(session.busy&&std::chrono::steady_clock::now()<deadline){session.Poll();std::this_thread::sleep_for(std::chrono::milliseconds(10));}CHECK(!session.busy);return session.log;};
        CHECK(run(a).find("returned")!=std::string::npos);auto result=run(c);CHECK(result.find("73")!=std::string::npos);CHECK(result.find("Story placeholder")==std::string::npos);
        Atomic_Write(file,"Print \"RELOADED_BODY\"\nReturn\n");CHECK(run(c).find("RELOADED_BODY")!=std::string::npos);
        Atomic_Write(file,"Invented_Storyboard_Command\nReturn\n");CHECK(run(c).find("Unknown command")!=std::string::npos);session.Reset();
        Atomic_Write(file,"Run Missing_Storyboard_Prerequisite\nReturn\n");CHECK(run(c).find("missing")!=std::string::npos);session.Reset();
        Atomic_Write(file,"Loop While 1 == 1 { }\n");session.Run(engine,b,b.Node(c).at("script").str());std::this_thread::sleep_for(std::chrono::milliseconds(60));session.Poll();CHECK(session.busy);session.Reset();CHECK(!session.busy);
        Atomic_Write(file,"Print \"FRESH_WORKER\"\nReturn\n");CHECK(run(c).find("FRESH_WORKER")!=std::string::npos);session.Reset();
        for(auto path:{"../outside.appeal","/outside.appeal","C:/outside.appeal","a\\b.appeal","a\nb.appeal"})Reject([&]{b.Path(path);});
        auto safe=Read(b.Path("Docs/Storyboards/storyboard.json"));auto copy=b.data;
        b.data["nodes"].array.push_back(b.data["nodes"].array[0]);Reject([&]{b.Save();});CHECK(Read(b.Path("Docs/Storyboards/storyboard.json"))==safe);b.data=copy;
        b.Node(a)["id"]="../../bad";Reject([&]{b.Snapshot();});b.data=copy;
        b.data["edges"].array[0]["target"]=ID();Reject([&]{b.Save();});b.data=copy;
        b.data["view"].array[2]=0.;Reject([&]{b.Save();});b.data=copy;
        fs::remove(file);CHECK(b.Diagnostics().find("Missing script")!=std::string::npos);
        b.Delete(a);CHECK(fs::exists(setup));CHECK(b.data["setup"].type==JSON::Null);b.Save();
        auto other=root/"OtherProject";fs::create_directories(other);Board isolated(other);isolated.Create("Isolated");isolated.Save();CHECK(Board(other).data["nodes"].array.size()==1);CHECK(Board(root).data["nodes"].array.size()>1);
        Reject([]{JSON::Parse("{broken");});Reject([]{JSON::Parse("[01]");});Reject([]{JSON::Parse("{\"x\":1,\"x\":2}");});Reject([]{JSON::Parse("1e900");});
        CHECK(JSON::Parse("\"\\ud83c\\udf4c\"").str()=="\xf0\x9f\x8d\x8c");
        auto bad=root/"Corrupt";fs::create_directories(bad/"Docs/Storyboards");Atomic_Write(bad/"Docs/Storyboards/storyboard.json","{broken");Reject([&]{Board board(bad);});CHECK(Read(bad/"Docs/Storyboards/storyboard.json")=="{broken");
        std::cout<<"STORYBOARD_NATIVE_MODEL_AND_SESSION_PASSED\n";
    }catch(const std::exception &e){std::cerr<<e.what()<<'\n';return 1;}
}
