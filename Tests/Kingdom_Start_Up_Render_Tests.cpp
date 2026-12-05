#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <GL/gl.h>
#include <windows.h>
#include "Appeal.h"
#include <fstream>
#include <vector>
#include <iostream>
#include <chrono>
#define CHECK(x) do{if(!(x)){std::cerr<<"Failed: " #x<<" line "<<__LINE__<<'\n';std::_Exit(1);}}while(false)
int main(int argc,char**argv){
 CHECK(argc==7);SDL_SetHint(SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS,"1");
 Appeal app;app.Open_App(argv[1]);app.Run(argv[2]);CHECK(!app.Failed);
 auto &v=app.Data_Manager.Variables;auto frame=[&](){app.Run(argv[3]);CHECK(!app.Failed);};frame();
 auto window=SDL_GetWindowFromID(1);CHECK(window);CHECK(v["ST_Stage"]=="Bananas");CHECK(v["ST_Error"].empty());
 CHECK(v["ST_Bananas_Loaded"]=="1"&&v["ST_Red_Whistle_Loaded"]=="1"&&v["ST_Title_Loaded"]=="1");
 CHECK(v["ST_Bananas_Duration"]=="3000" && v["ST_Red_Whistle_Duration"]=="3000");
 auto capture=[&](const char* suffix){frame();int w,h;SDL_GL_GetDrawableSize(window,&w,&h);std::vector<unsigned char> pixels(w*h*3);
  glFinish();glPixelStorei(GL_PACK_ALIGNMENT,1);glReadBuffer(GL_BACK);glReadPixels(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE,pixels.data());CHECK(glGetError()==GL_NO_ERROR);
  size_t bright=0;for(auto c:pixels)bright+=c>80;CHECK(bright>10000);
  std::ofstream out(std::string(argv[4])+suffix+".ppm",std::ios::binary);out<<"P6\n"<<w<<' '<<h<<"\n255\n";for(int y=h-1;y>=0;--y)out.write(reinterpret_cast<char*>(pixels.data()+y*w*3),w*3);
 };
 auto closePlugin=[&](){auto p=GetModuleHandleA(argv[5]);CHECK(p);reinterpret_cast<void(*)()>(GetProcAddress(p,"Close_All"))();};
 if(std::string(argv[6])=="Close"){
  SDL_Event e{};e.type=SDL_WINDOWEVENT;e.window.windowID=SDL_GetWindowID(window);e.window.event=SDL_WINDOWEVENT_CLOSE;CHECK(SDL_PushEvent(&e)==1);frame();CHECK(v["CS_Open"]=="0");closePlugin();std::cout<<"STARTUP_CLOSE_PASSED\n";return 0;
 }
 capture("_Bananas");
 auto keys=const_cast<Uint8*>(SDL_GetKeyboardState(nullptr));SDL_Joystick*joystick=nullptr;int device=-1;
 bool controller=std::string(argv[6])=="Controller";
 if(controller){device=SDL_JoystickAttachVirtual(SDL_JOYSTICK_TYPE_GAMECONTROLLER,6,21,0);CHECK(device>=0);joystick=SDL_JoystickOpen(device);CHECK(joystick);frame();frame();}
 auto press=[&](bool down){if(controller)CHECK(SDL_JoystickSetVirtualButton(joystick,SDL_CONTROLLER_BUTTON_A,down)==0);else keys[SDL_SCANCODE_RETURN]=down;frame();};
 press(true);CHECK(v["ST_Stage"]=="Bananas");CHECK(v["CS_Section"]=="0");
 auto start=std::chrono::steady_clock::now();
 while(v["ST_Stage"]=="Bananas"){SDL_Delay(8);frame();CHECK(std::chrono::steady_clock::now()-start<std::chrono::seconds(6));}
 CHECK(v["ST_Stage"]=="Red_Whistle");capture("_Red_Whistle");
 auto redStart=std::chrono::steady_clock::now();SDL_Delay(100);frame();CHECK(v["ST_Stage"]=="Red_Whistle");
 while(v["ST_Stage"]=="Red_Whistle"){SDL_Delay(8);frame();CHECK(std::chrono::steady_clock::now()-redStart<std::chrono::seconds(6));}
 CHECK(std::chrono::steady_clock::now()-redStart>=std::chrono::milliseconds(2900));
 CHECK(v["ST_Stage"]=="Title");capture("_Title");
 SDL_Delay(200);frame();CHECK(v["ST_Stage"]=="Title"); // Held input cannot dismiss it.
 press(false);CHECK(v["ST_Stage"]=="Title");
 if(!controller){
  // Alt+Enter remains available as a system shortcut, not a title confirmation.
  keys[SDL_SCANCODE_LALT]=1;frame();keys[SDL_SCANCODE_RETURN]=1;frame();CHECK(v["ST_Stage"]=="Title");
  keys[SDL_SCANCODE_RETURN]=0;keys[SDL_SCANCODE_LALT]=0;frame();
  SDL_SetWindowSize(window,1000,700);frame();CHECK(v["ST_Stage"]=="Title");
 }
 press(true);CHECK(v["ST_Stage"]=="Selection");CHECK(v["CS_Section"]=="0");CHECK(v["Player_Confirmed"]=="0");
 frame();frame();CHECK(v["CS_Section"]=="0");press(false);
 if(!controller){keys[SDL_SCANCODE_RIGHT]=1;frame();CHECK(v["CS_Actor"]=="2");keys[SDL_SCANCODE_RIGHT]=0;frame();}
 capture("_Character_Select");
 if(joystick){SDL_JoystickDetachVirtual(device);SDL_JoystickClose(joystick);}
 closePlugin();std::cout<<"STARTUP_RENDER_PASSED: "<<argv[6]<<"; timed order, held-input guard, title activation and selection\n";
}
