#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <GL/gl.h>
#include <windows.h>
#include "Appeal.h"
#include <filesystem>
#include <fstream>
#include <iostream>
#include <vector>
#include <set>
#define CHECK(x) do{if(!(x)){std::cerr<<"Failed: " #x <<" line "<<__LINE__<<'\n';std::exit(1);}}while(false)
int main(int argc,char**argv){
 CHECK(argc==6);SDL_SetHint(SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS,"1");
 Appeal app;app.Open_App(argv[1]);app.Run(argv[2]);CHECK(!app.Failed);
 auto frame=[&](){app.Run(argv[3]);CHECK(!app.Failed);};frame();frame();
 auto &v=app.Data_Manager.Variables;auto window=SDL_GetWindowFromID(1);CHECK(window);
 auto call=[&](const char* name){app.Run_Function(name);CHECK(!app.Failed);};
 auto capture=[&](const char* suffix){frame();int w,h;SDL_GL_GetDrawableSize(window,&w,&h);
  std::vector<unsigned char> pixels(w*h*3);glFinish();glPixelStorei(GL_PACK_ALIGNMENT,1);glReadBuffer(GL_BACK);glReadPixels(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE,pixels.data());CHECK(glGetError()==GL_NO_ERROR);
  std::ofstream out(std::string(argv[4])+suffix+".ppm",std::ios::binary);out<<"P6\n"<<w<<' '<<h<<"\n255\n";
  for(int y=h-1;y>=0;--y)out.write(reinterpret_cast<char*>(pixels.data()+y*w*3),w*3);
  size_t colors=0;for(auto c:pixels)colors+=c>80;CHECK(colors>10000);
 };
 CHECK(v["Player_Confirmed"]=="0");CHECK(v["CS_Actor"]=="1");CHECK(v["CS_Trade"]=="1");
 call("CS_Left");CHECK(v["CS_Actor"]=="8");call("CS_Down");CHECK(v["CS_Actor"]=="2");
 v["CS_Actor"]="1";call("CS_Up");CHECK(v["CS_Actor"]=="7");v["CS_Actor"]="1";
 v["CS_Section"]="1";call("CS_Up");CHECK(v["CS_Trade"]=="14");v["CS_Trade"]="1";v["CS_Section"]="0";
 // The real Input callback path reads SDL's keyboard state; controlled fixture
 // state avoids sending keystrokes to other desktop apps.
 auto key=[&](SDL_Scancode code){auto state=const_cast<Uint8*>(SDL_GetKeyboardState(nullptr));state[code]=1;frame();state[code]=0;frame();};
 key(SDL_SCANCODE_RIGHT);CHECK(v["CS_Actor"]=="2");key(SDL_SCANCODE_TAB);CHECK(v["CS_Section"]=="1");
 key(SDL_SCANCODE_RIGHT);CHECK(v["CS_Trade"]=="2");
 // Every supplied actor/trade pair loads matching-sex base and wardrobe frames.
 for(int actor=1;actor<=8;++actor)for(int trade=1;trade<=15;++trade)for(int facing=0;facing<4;++facing){
  v["CS_Direction"]=std::to_string(facing);
  v["CS_Actor"]=std::to_string(actor);v["CS_Trade"]=std::to_string(trade);v["CS_Dirty"]="1";call("CS_Preview");
  CHECK(v["CS_Body_OK"]=="1");CHECK(v["CS_Clothes_OK"]=="1");CHECK(v["CS_Error"].empty());CHECK(v["CS_Head_OK"]=="1");
  CHECK(v["CS_Actor_File"].find("/Equipped_Base.png")!=std::string::npos);
  CHECK(v["CS_Master_Actor_File"].find("/Actor.png")!=std::string::npos);
  CHECK(v["CS_Frame"]==std::to_string(1+facing*4));CHECK(v["CS_Uniform_Version"]=="6");
 }
 v["CS_Direction"]="0";v["CS_Dirty"]="1";
 // Mouse coordinates go through the actual scale and hit-test logic. Only the
 // pressed edge is supplied by the fixture; no OS mouse button is injected.
 SDL_WarpMouseInWindow(window,270,220);frame();call("CS_Layout");v["CS_Click"]="1";call("CS_Draw_Selection");
 CHECK(v["CS_Actor"]=="2");CHECK(v["CS_Section"]=="0");
 SDL_WarpMouseInWindow(window,900,585);frame();call("CS_Layout");v["CS_Click"]="1";call("CS_Draw_Selection");CHECK(v["CS_Trade"]=="13");
 v["CS_Dirty"]="1";capture("_Selection");
 // Controller hotplug, D-pad, shoulders, face button and analog edge handling.
 int device=SDL_JoystickAttachVirtual(SDL_JOYSTICK_TYPE_GAMECONTROLLER,6,21,0);CHECK(device>=0);
 auto joystick=SDL_JoystickOpen(device);CHECK(joystick);frame();frame();
 auto button=[&](SDL_GameControllerButton code){CHECK(SDL_JoystickSetVirtualButton(joystick,code,1)==0);frame();CHECK(SDL_JoystickSetVirtualButton(joystick,code,0)==0);frame();};
 v["CS_Section"]="0";v["CS_Actor"]="4";button(SDL_CONTROLLER_BUTTON_DPAD_RIGHT);CHECK(v["CS_Actor"]=="5");CHECK(v["CS_Gender"]=="Male");
 button(SDL_CONTROLLER_BUTTON_RIGHTSHOULDER);CHECK(v["CS_Section"]=="1");
 CHECK(SDL_JoystickSetVirtualAxis(joystick,SDL_CONTROLLER_AXIS_LEFTX,32767)==0);frame();CHECK(v["CS_Trade"]=="14");frame();CHECK(v["CS_Trade"]=="14");
 CHECK(SDL_JoystickSetVirtualAxis(joystick,SDL_CONTROLLER_AXIS_LEFTX,0)==0);frame();
 button(SDL_CONTROLLER_BUTTON_X);CHECK(v["CS_Direction"]=="1");button(SDL_CONTROLLER_BUTTON_Y);CHECK(v["CS_Direction"]=="0");
 capture("_Male");
 button(SDL_CONTROLLER_BUTTON_RIGHTSHOULDER);CHECK(v["CS_Section"]=="2");button(SDL_CONTROLLER_BUTTON_A);
 CHECK(v["Player_Confirmed"]=="1");CHECK(v["CS_Mode"]=="Origin");CHECK(v["Player_Actor_ID"]=="5");CHECK(v["Player_Trade"]=="Tailor");
 int kingdom=std::stoi(v["Player_Home_Kingdom"]);CHECK(kingdom>=1&&kingdom<=7);CHECK(v["Player_Hometown_Kingdom"]==v["Player_Home_Kingdom"]);
 CHECK(v["Player_Home_World_Position"]==v["Kingdom_"+std::to_string(kingdom)+"_Position"]);
 std::set<std::string> positions;for(int k=1;k<=7;++k)positions.insert(v["Kingdom_"+std::to_string(k)+"_Position"]);CHECK(positions.size()==7);
 CHECK(v["World_Width"]=="5" && v["World_Height"]=="5");
 for(const auto &position:positions){int tile=std::stoi(position);CHECK(((tile-1)/5)%2==0 && ((tile-1)%5)%2==0);}
 std::string home=v["Player_Home_Kingdom"];frame();frame();CHECK(v["Player_Home_Kingdom"]==home);capture("_Origin");
 button(SDL_CONTROLLER_BUTTON_B);CHECK(v["CS_Mode"]=="Select");
 SDL_SetWindowSize(window,960,600);frame();frame();CHECK(v["CS_Scale"]=="0.75");
 SDL_WarpMouseInWindow(window,int(900*.75),int(200*.75));frame();call("CS_Layout");v["CS_Click"]="1";call("CS_Draw_Selection");CHECK(v["CS_Trade"]=="1");capture("_Small");
 // Window X closes the app's loop without an ImGui close button.
 SDL_Event close{};close.type=SDL_WINDOWEVENT;close.window.windowID=SDL_GetWindowID(window);close.window.event=SDL_WINDOWEVENT_CLOSE;CHECK(SDL_PushEvent(&close)==1);frame();CHECK(v["CS_Open"]=="0");
 SDL_JoystickDetachVirtual(device);SDL_JoystickClose(joystick);
 auto p=GetModuleHandleA(argv[5]);CHECK(p);auto closeAll=reinterpret_cast<void(*)()>(GetProcAddress(p,"Close_All"));CHECK(closeAll);closeAll();
 std::cout<<"KINGDOM_CHARACTER_SELECT_RENDER_PASSED (120 wardrobe combinations in four directions; keyboard, mouse hit tests, controller, origin, resize, close)\n";
}
