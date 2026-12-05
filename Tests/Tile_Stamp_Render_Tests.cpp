#define SDL_MAIN_HANDLED
#include <SDL.h>
#include "Appeal.h"
#include <windows.h>
#include <GL/gl.h>
#include <iostream>
#include <fstream>
#include <vector>
#include <cstdlib>
#define CHECK(x) do{if(!(x)){std::cerr<<"Failed: " #x <<" line "<<__LINE__<<'\n';std::exit(1);}}while(false)
template<class T>T Fn(HMODULE p,const char*n){auto f=GetProcAddress(p,n);CHECK(f);return reinterpret_cast<T>(f);}
int main(int argc,char**argv){
 CHECK(argc==5);Appeal app;app.Set_Resource_Folder("./Resources");app.Run(argv[1]);
 auto p=GetModuleHandleA(argv[4]);CHECK(p);auto world=GetModuleHandleA("Appeal_Standard_World.dll");CHECK(world);
 auto tile=Fn<std::string(*)(std::string,int,int,std::string)>(world,"Get_Tile");auto snapshot=Fn<std::string(*)()>(world,"Export_Level");
 auto value=Fn<int(*)(std::string,std::string)>(p,"GUI_Viewport_Value"),updateValue=value;
 (void)updateValue;auto update=Fn<void(*)()>(p,"Update");auto frame=[&](){app.Run(argv[2]);};
 for(int i=0;i<4;++i)frame();auto *window=SDL_GetWindowFromID(1);CHECK(window);
 auto mouse=[&](int x,int y,int button,int down){SDL_WarpMouseInWindow(window,x,y);
  if(down>=0){SDL_Event e{};e.type=down?SDL_MOUSEBUTTONDOWN:SDL_MOUSEBUTTONUP;e.button.windowID=SDL_GetWindowID(window);e.button.button=button;e.button.state=down?SDL_PRESSED:SDL_RELEASED;e.button.x=x;e.button.y=y;CHECK(SDL_PushEvent(&e)==1);}update();frame();};
 int x=value("TE_Visual_Tiles","Origin_X"),y=value("TE_Visual_Tiles","Origin_Y");CHECK(value("TE_Visual_Tiles","Height")>48);
 mouse(x+24,y+24,1,-1);mouse(x+24,y+24,1,1);CHECK(app.Data_Manager.Variables["TE_Left_Stamp"].find("/sprite_000")!=std::string::npos);mouse(x+24,y+24,1,0);
 int cx=value("TE_Canvas","Origin_X"),cy=value("TE_Canvas","Origin_Y"),cw=value("TE_Canvas","Width"),ch=value("TE_Canvas","Height");
 auto mapMouse=[&](int c,int r,int button,int down){mouse(cx+int((c+.5)*cw/16),cy+int((r+.5)*ch/12),button,down);};
 mapMouse(2,2,1,-1);mapMouse(2,2,1,1);CHECK(app.Data_Manager.Variables["TE_Dirty"]=="1");auto placed=snapshot();
 mapMouse(3,2,1,-1);CHECK(snapshot()==placed);mouse(2,2,1,-1);mapMouse(4,2,1,-1);CHECK(snapshot()==placed);mapMouse(4,2,1,0);
 // A stamp covering 9x9 cells has changed ordinary tiles, not a transient overlay.
 int changed=0,px=-1,py=-1;for(int yy=2;yy<11;++yy)for(int xx=2;xx<11;++xx)if(tile("Map",xx,yy,"Name")!="Transparent"){++changed;px=xx;py=yy;}CHECK(changed>10);
 app.Data_Manager.Variables["TE_Dirty"]="0";mapMouse(15,11,1,-1);mapMouse(15,11,1,1);CHECK(snapshot()==placed);CHECK(app.Data_Manager.Variables["TE_Dirty"]=="0");mapMouse(15,11,1,0);
 // Right brush independently selects another complete region.
 mouse(x+56+24,y+24,3,-1);mouse(x+56+24,y+24,3,1);CHECK(app.Data_Manager.Variables["TE_Right_Stamp"].find("/sprite_001")!=std::string::npos);mouse(x+56+24,y+24,3,0);
 mapMouse(12,0,3,-1);mapMouse(12,0,3,1);CHECK(snapshot()!=placed);mapMouse(12,0,3,0);
 // Middle remains the single-cell eraser.
 mapMouse(px,py,2,-1);mapMouse(px,py,2,1);CHECK(tile("Map",px,py,"Name")=="Transparent");mapMouse(px,py,2,0);
 mouse(x+24,y+24,1,-1);for(int i=0;i<2;++i)frame();
 std::vector<unsigned char> pixels(1600*1000*3);glFinish();glReadBuffer(GL_BACK);glReadPixels(0,0,1600,1000,GL_RGB,GL_UNSIGNED_BYTE,pixels.data());CHECK(glGetError()==GL_NO_ERROR);
 std::ofstream image(argv[3],std::ios::binary);image<<"P6\n1600 1000\n255\n";for(int row=999;row>=0;--row)image.write(reinterpret_cast<char*>(pixels.data()+row*4800),4800);
 Fn<void(*)()>(p,"Close_All")();std::cout<<"TILE_STAMP_RENDER_PASSED\n";
}
