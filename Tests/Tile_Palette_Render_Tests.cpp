#define SDL_MAIN_HANDLED
#include <SDL.h>
#include "Appeal.h"
#include <windows.h>
#include <GL/gl.h>
#include <string>
#include <vector>
#include <fstream>
#include <iostream>
#include <cstdlib>
#define CHECK(x) do{if(!(x)){std::cerr<<"Failed: " #x <<" line "<<__LINE__<<'\n';std::exit(1);}}while(false)
template<class T>T Fn(HMODULE p,const char*n){auto f=GetProcAddress(p,n);CHECK(f);return reinterpret_cast<T>(f);}
void Host(int argc,char**argv){
 Appeal app;app.Set_Resource_Folder("./Resources");app.Run(argv[2]);
 auto p=GetModuleHandleA(argv[6]);CHECK(p);
 auto value=Fn<int(*)(std::string,std::string)>(p,"GUI_Viewport_Value");auto update=Fn<void(*)()>(p,"Update");
 auto frame=[&](){app.Run(argv[3]);};for(int i=0;i<4;++i)frame();
 auto *window=SDL_GetWindowFromID(1);CHECK(window);
 auto mouse=[&](int x,int y,int button,int down){
    SDL_WarpMouseInWindow(window,x,y);
    if(down>=0){SDL_Event e{};e.type=down?SDL_MOUSEBUTTONDOWN:SDL_MOUSEBUTTONUP;e.button.windowID=SDL_GetWindowID(window);e.button.button=button;e.button.state=down?SDL_PRESSED:SDL_RELEASED;e.button.x=x;e.button.y=y;CHECK(SDL_PushEvent(&e)==1);}
    update();frame();
 };
 int x=value("TE_Visual_Tiles","Origin_X"),y=value("TE_Visual_Tiles","Origin_Y");
 CHECK(value("TE_Visual_Tiles","Height")>40);CHECK(value("TE_Canvas","Width")>100);
 mouse(x+20,y+20,1,-1);mouse(x+20,y+20,1,1);CHECK(app.Data_Manager.Variables["TE_Brush"]=="red_100");mouse(x+20,y+20,1,0);
 mouse(x+48+20,y+20,3,-1);mouse(x+48+20,y+20,3,1);CHECK(app.Data_Manager.Variables["TE_Default"]=="red_090");mouse(x+48+20,y+20,3,0);
 CHECK(app.Data_Manager.Variables["TE_Dirty"]=="0");
 app.Run(argv[4]); // Arm the left eyedropper through its real script callback.
 int cx=value("TE_Canvas","Origin_X"),cy=value("TE_Canvas","Origin_Y"),cw=value("TE_Canvas","Width"),ch=value("TE_Canvas","Height");
 int bx=cx+int(cw*1.5/16),by=cy+int(ch*1.5/12),rx=cx+int(cw*.5/16),ry=cy+int(ch*.5/12);
 mouse(bx,by,1,-1);mouse(bx,by,1,1);CHECK(app.Data_Manager.Variables["TE_Brush"]=="blue_100");CHECK(app.Data_Manager.Variables["TE_Dirty"]=="0");
 mouse(rx,ry,1,-1);CHECK(app.Data_Manager.Variables["TE_Dirty"]=="0");
 // Leaving and re-entering the canvas while holding must not paint after picking.
 mouse(2,2,1,-1);mouse(rx,ry,1,-1);CHECK(app.Data_Manager.Variables["TE_Dirty"]=="0");mouse(rx,ry,1,0);
 // Next distinct stroke paints normally.
 mouse(rx,ry,1,1);CHECK(app.Data_Manager.Variables["TE_Dirty"]=="1");mouse(rx,ry,1,0);
 // Capture the complete docked editor for visual inspection.
 mouse(x+20,y+20,1,-1);for(int i=0;i<2;++i)frame();
 std::vector<unsigned char> pixels(1440*900*3);glFinish();glReadBuffer(GL_BACK);glReadPixels(0,0,1440,900,GL_RGB,GL_UNSIGNED_BYTE,pixels.data());CHECK(glGetError()==GL_NO_ERROR);
 std::ofstream image(argv[5],std::ios::binary);image<<"P6\n1440 900\n255\n";for(int row=899;row>=0;--row)image.write(reinterpret_cast<char*>(pixels.data()+row*1440*3),1440*3);
 Fn<void(*)()>(p,"Close_All")();std::cout<<"TILE_PALETTE_HOST_PASSED\n";
}
int main(int argc,char**argv){
 if(argc==7){Host(argc,argv);return 0;}
 CHECK(argc==4);auto p=LoadLibraryA(argv[2]);CHECK(p);
 Fn<void(*)(std::string)>(p,"Set_Paths")(argv[1]);Fn<void(*)(std::string,std::string,int,int)>(p,"Add_Window")("Main","Tile Palette",900,700);
 Fn<void(*)(bool)>(p,"Set_GUI_Docking")(false);Fn<void(*)(bool)>(p,"Set_GUI_Visible")(true);SDL_SetHint("APPEAL_INPUT_FOCUS","GUI");
 auto begin=Fn<void(*)(std::string)>(p,"GUI_Begin_Fullscreen");auto end=Fn<void(*)()>(p,"GUI_End_Window");
 auto palette=Fn<void(*)(std::string,std::string,int,bool,std::string,std::string)>(p,"GUI_Tile_Palette");
 auto value=Fn<int(*)(std::string,std::string)>(p,"GUI_Viewport_Value");auto render=Fn<void(*)()>(p,"Render"),update=Fn<void(*)()>(p,"Update");
 std::string data="7\tRed\tExamples/Place_Holder_Tiles.png\t64\t64\t0\t1\n19\tOrange\tExamples/Place_Holder_Tiles.png\t64\t64\t11\t1\n23\tTransparent\tExamples/Transparent.png\t64\t64\t0\t1";
 bool sheet=false;int size=64;
 auto frame=[&](){begin("Palette test");palette("Tiles",data,size,sheet,"Red","Orange");end();render();update();};
 for(int i=0;i<3;++i)frame();CHECK(value("Tiles","Width")>500);
 auto *window=SDL_GetWindowFromID(1);CHECK(window);
 auto move=[&](int x,int y){SDL_WarpMouseInWindow(window,x,y);for(int i=0;i<3;++i)frame();};
 auto click=[&](int button){SDL_Event event{};event.type=SDL_MOUSEBUTTONDOWN;event.button.windowID=SDL_GetWindowID(window);event.button.button=button;event.button.state=SDL_PRESSED;CHECK(SDL_PushEvent(&event)==1);update();frame();};
 auto release=[&](int button){SDL_Event event{};event.type=SDL_MOUSEBUTTONUP;event.button.windowID=SDL_GetWindowID(window);event.button.button=button;event.button.state=SDL_RELEASED;CHECK(SDL_PushEvent(&event)==1);update();frame();};
 int x=value("Tiles","Origin_X"),y=value("Tiles","Origin_Y");
 move(x+32,y+32);CHECK(value("Tiles","X")==7);click(SDL_BUTTON_LEFT);CHECK(value("Tiles","Left")==1);CHECK(value("Tiles","Right")==0);frame();CHECK(value("Tiles","Left")==0);release(SDL_BUTTON_LEFT);
 move(x+72+32,y+32);CHECK(value("Tiles","X")==19);click(SDL_BUTTON_RIGHT);CHECK(value("Tiles","Right")==1);release(SDL_BUTTON_RIGHT);
 // Empty / filtered cells cannot return a stale ID.
 move(x+300,y+250);CHECK(value("Tiles","X")==-1);CHECK(value("Tiles","Left")==0);
 auto sample=[&](int sx,int sy){unsigned char rgb[3];glFinish();glReadBuffer(GL_BACK);glReadPixels(sx,699-sy,1,1,GL_RGB,GL_UNSIGNED_BYTE,rgb);CHECK(glGetError()==GL_NO_ERROR);return std::vector<unsigned char>(rgb,rgb+3);};
 auto red=sample(x+32,y+32);CHECK(red[0]>200&&red[1]<90);
 auto a=sample(x+144+20,y+20),b=sample(x+144+28,y+20);CHECK(std::abs(int(a[0])-int(b[0]))>30); // transparent checkerboard
 // Sheet mode leaves missing frame cells empty and retains the original row/column.
 sheet=true;for(int i=0;i<3;++i)frame();x=value("Tiles","Origin_X");y=value("Tiles","Origin_Y");
 // First heading takes one text line + spacing (17 pixels with the default font).
 move(x+32,y+17+32);CHECK(value("Tiles","X")==7);
 move(x+72+32,y+17+32);CHECK(value("Tiles","X")==-1);
 move(x+32,y+17+72+32);CHECK(value("Tiles","X")==19);
 // Compact layout reflows when thumbnail size changes.
 sheet=false;size=96;for(int i=0;i<2;++i)frame();move(x+104+48,y+48);CHECK(value("Tiles","X")==19);
 // Capture actual rendered thumbnails + hover preview.
 {std::vector<unsigned char> pixels(900*700*3);glFinish();glReadBuffer(GL_BACK);glReadPixels(0,0,900,700,GL_RGB,GL_UNSIGNED_BYTE,pixels.data());
  std::ofstream image(argv[3],std::ios::binary);image<<"P6\n900 700\n255\n";for(int row=699;row>=0;--row)image.write(reinterpret_cast<char*>(pixels.data()+row*900*3),900*3);}
 data="";frame();CHECK(value("Tiles","X")==-1);
 Fn<void(*)()>(p,"Close_All")();Fn<void(*)()>(p,"Destructor")();FreeLibrary(p);std::cout<<"TILE_PALETTE_RENDER_PASSED\n";
}
