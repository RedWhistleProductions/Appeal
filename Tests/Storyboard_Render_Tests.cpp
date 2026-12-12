#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <SDL_image.h>
#include <SDL_opengl.h>
#include "Appeal.h"
#include "imgui_internal.h"
#include "../Modules/Appeal_Module_Graphics/src/Storyboard_Model.h"
#include <windows.h>
#include <iostream>
#include <cstring>
#define CHECK(x) Storyboard::Require(bool(x),"Check failed: " #x)
template<class T> T Fn(HMODULE p,const char *name){auto fn=GetProcAddress(p,name);CHECK(fn);return reinterpret_cast<T>(fn);}
int main(int argc,char **argv){
    try{
        CHECK(argc==6);Appeal app;app.Run(argv[1]);
        auto plugin=GetModuleHandleA(argv[4]);CHECK(plugin);
        auto context=Fn<ImGuiContext*(*)()>(plugin,"_ZN5ImGui17GetCurrentContextEv")();CHECK(context);
        auto command=Fn<std::string(*)(std::string,std::string,std::string)>(plugin,"GUI_Storyboard_Command");
        auto value=Fn<std::string(*)(std::string,std::string)>(plugin,"GUI_Storyboard_Value");
        auto update=Fn<void(*)()>(plugin,"Update");
        auto frame=[&]{app.Run(argv[2]);};
        auto window=SDL_GetWindowFromID(1);CHECK(window);
        auto mouse=[&](int x,int y,int down,int button=SDL_BUTTON_LEFT){SDL_WarpMouseInWindow(window,x,y);SDL_Event event{};event.type=SDL_MOUSEMOTION;event.motion.windowID=SDL_GetWindowID(window);event.motion.x=x;event.motion.y=y;SDL_PushEvent(&event);if(down>=0){event={};event.type=down?SDL_MOUSEBUTTONDOWN:SDL_MOUSEBUTTONUP;event.button.windowID=SDL_GetWindowID(window);event.button.button=button;event.button.state=down?SDL_PRESSED:SDL_RELEASED;event.button.x=x;event.button.y=y;SDL_PushEvent(&event);}update();frame();};
        auto click=[&](int x,int y){mouse(x,y,-1);mouse(x,y,1);mouse(x,y,0);};
        frame();frame();
        auto a=command("SB_Board","Create","Native start"),b=command("SB_Board","Create","Native destination");CHECK(a.size()==32&&b.size()==32);
        command("SB_Board","Set_Position","[360,130]");command("SB_Board","Select",a);command("SB_Board","Set_Position","[40,40]");command("SB_Board","Setup","");
        CHECK(command("SB_Board","Attach",argv[3])=="1");command("SB_Board","Save","");frame();frame();
        ImGuiWindow *graph=nullptr;for(auto *w:context->Windows)if(std::string(w->Name).find("Graph_")!=std::string::npos&&w->Active)graph=w;CHECK(graph);
        int x=int(graph->WorkRect.Min.x+40+40+45),y=int(graph->WorkRect.Min.y+40+40+30);
        click(x,y);CHECK(value("SB_Board","Selected")==a);
        auto before=Storyboard::JSON::Parse(value("SB_Board","Data"));
        mouse(x,y,1);mouse(x+50,y+35,-1);mouse(x+50,y+35,0);
        auto data=Storyboard::JSON::Parse(value("SB_Board","Data"));auto &p=data["nodes"].array[data["nodes"].array.size()-2]["position"].array;
        CHECK(p[0].num()>40&&p[1].num()>40);
        // Pan and zoom through real SDL events, then save/reopen the exact layout.
        auto oldView=data["view"].Dump();mouse(x+30,y+190,1,SDL_BUTTON_RIGHT);mouse(x+70,y+210,-1);mouse(x+70,y+210,0,SDL_BUTTON_RIGHT);
        SDL_Event wheel{};wheel.type=SDL_MOUSEWHEEL;wheel.wheel.windowID=SDL_GetWindowID(window);wheel.wheel.y=1;wheel.wheel.preciseY=1;SDL_PushEvent(&wheel);update();frame();
        CHECK(Storyboard::JSON::Parse(value("SB_Board","Data"))["view"].Dump()!=oldView);
        command("SB_Board","Select",a);auto e=command("SB_Board","Link",b);CHECK(!e.empty());
        command("SB_Board","Set_Title","Renamed native card");command("SB_Board","Set_Description","Native planning notes");CHECK(command("SB_Board","Save","")=="1");auto saved=value("SB_Board","Data");
        CHECK(command("SB_Board","Reload","")=="1");CHECK(value("SB_Board","Data")==saved);command("SB_Board","Select",a);frame();frame();
        // Capture our application's framebuffer for visual review, not the desktop.
        int width=0,height=0;SDL_GL_GetDrawableSize(window,&width,&height);
        std::vector<unsigned char> pixels(size_t(width)*height*4),row(size_t(width)*4);
        auto readBuffer=reinterpret_cast<void(APIENTRY*)(GLenum)>(SDL_GL_GetProcAddress("glReadBuffer"));
        auto readPixels=reinterpret_cast<void(APIENTRY*)(GLint,GLint,GLsizei,GLsizei,GLenum,GLenum,void*)>(SDL_GL_GetProcAddress("glReadPixels"));
        auto finish=reinterpret_cast<void(APIENTRY*)()>(SDL_GL_GetProcAddress("glFinish"));
        CHECK(readBuffer&&readPixels&&finish);finish();readBuffer(GL_BACK);readPixels(0,0,width,height,GL_RGBA,GL_UNSIGNED_BYTE,pixels.data());
        size_t colored=0;for(size_t i=0;i<pixels.size();i+=4)if(pixels[i]>20||pixels[i+1]>20||pixels[i+2]>20)++colored;CHECK(colored>size_t(width)*height/4);
        for(int y=0;y<height/2;++y){auto *a=pixels.data()+size_t(y)*width*4,*b=pixels.data()+size_t(height-y-1)*width*4;std::memcpy(row.data(),a,row.size());std::memcpy(a,b,row.size());std::memcpy(b,row.data(),row.size());}
        auto *surface=SDL_CreateRGBSurfaceWithFormatFrom(pixels.data(),width,height,32,width*4,SDL_PIXELFORMAT_RGBA32);CHECK(surface);CHECK(IMG_SavePNG(surface,argv[5])==0);SDL_FreeSurface(surface);
        // Exercise the real Appeal-facing controls and close callback.
        app.Run_Callback("SB_Close");CHECK(app.Data_Manager.Variables["SB_Running"]=="0");
        app.Run(argv[2]); // Opening a new empty panel after close must be safe.
        Fn<void(*)()>(plugin,"Close_All")();std::cout<<"STORYBOARD_NATIVE_RENDER_PASSED "<<argv[4]<<'\n';
    }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}
}
