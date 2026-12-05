#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <windows.h>
#include <GL/gl.h>
#include <string>
#include <vector>
#include <fstream>
#include <iostream>
#include <cmath>
#include <cstdlib>
#define CHECK(x) do{if(!(x)){std::cerr<<"Failed: " #x <<" line "<<__LINE__<<'\n';std::exit(1);}}while(false)
template<class T>T Fn(HMODULE p,const char*n){auto f=GetProcAddress(p,n);CHECK(f);return reinterpret_cast<T>(f);}
int main(int argc,char**argv){
 CHECK(argc==4);auto p=LoadLibraryA(argv[2]);CHECK(p);
 Fn<void(*)(std::string)>(p,"Set_Paths")(argv[1]);Fn<void(*)(std::string,std::string,int,int)>(p,"Add_Window")("Main","3D editor",800,600);
 Fn<void(*)(bool)>(p,"Set_GUI_Docking")(false);Fn<void(*)(bool)>(p,"Set_GUI_Visible")(true);SDL_SetHint("APPEAL_INPUT_FOCUS","GUI");
 auto begin=Fn<void(*)(std::string)>(p,"GUI_Begin_Fullscreen");auto end=Fn<void(*)()>(p,"GUI_End_Window");
 auto view=Fn<void(*)(std::string,std::string,int,int,int,int,int,int,int)>(p,"GUI_Voxel_Viewport");
 auto value=Fn<int(*)(std::string,std::string)>(p,"GUI_Viewport_Value");auto render=Fn<void(*)()>(p,"Render"),update=Fn<void(*)()>(p,"Update");
 int yaw=45;std::string cells="0,0,0,1,1,1,220,90,50;1,0,0,1,1,1,220,90,50;0,1,0,1,1,1,220,90,50;2,0,1,1,1,1,70,180,90;2,1,1,1,1,1,70,180,90;2,2,1,1,1,1,70,180,90";
 auto frame=[&](){begin("3D preview");view("Voxels",cells,4,4,4,1,yaw,35,220);end();render();update();};
 for(int i=0;i<4;++i)frame();CHECK(value("Voxels","Width")>500);
 auto pixels=[&](){std::vector<unsigned char> data(800*600*3);glFinish();glReadBuffer(GL_BACK);glReadPixels(0,0,800,600,GL_RGB,GL_UNSIGNED_BYTE,data.data());CHECK(glGetError()==GL_NO_ERROR);return data;};
 auto first=pixels();int colored=0;for(size_t i=0;i<first.size();i+=3)if(first[i]>130&&first[i]>first[i+1]*1.3&&first[i]>first[i+2]*1.3)++colored;CHECK(colored>1000);
 {std::ofstream image(argv[3],std::ios::binary);image<<"P6\n800 600\n255\n";for(int row=599;row>=0;--row)image.write(reinterpret_cast<char*>(first.data()+row*800*3),800*3);}
 yaw=-45;for(int i=0;i<3;++i)frame();auto second=pixels();int changed=0;for(size_t i=0;i<first.size();++i)if(first[i]!=second[i])++changed;CHECK(changed>3000);
 yaw=45;for(int i=0;i<2;++i)frame();
 // Project the known center of grid cell (1,1,1) onto its horizontal edit plane.
 float height=float(value("Voxels","Height")),pitch=35*3.14159265358979323846f/180;
 float vertical=std::sin(pitch)*std::sqrt(.5f)-.4f*std::cos(pitch);
 float depth=8.8f+std::cos(pitch)*std::sqrt(.5f)+.4f*std::sin(pitch);
 int x=value("Voxels","Origin_X")+value("Voxels","Width")/2,y=int(value("Voxels","Origin_Y")+height*.5f-vertical*(height*.9f)/depth);
 auto *window=SDL_GetWindowFromID(1);CHECK(window);SDL_WarpMouseInWindow(window,x,y);for(int i=0;i<3;++i)frame();
 CHECK(value("Voxels","Hovered")==1);CHECK(value("Voxels","X")==1);CHECK(value("Voxels","Y")==1);CHECK(value("Voxels","Z")==1);
 SDL_Event event{};event.type=SDL_MOUSEBUTTONDOWN;event.button.windowID=SDL_GetWindowID(window);event.button.button=SDL_BUTTON_LEFT;event.button.state=SDL_PRESSED;event.button.x=x;event.button.y=y;
 CHECK(SDL_PushEvent(&event)==1);update();frame();CHECK(value("Voxels","Left")==1);
 event.type=SDL_MOUSEBUTTONUP;event.button.state=SDL_RELEASED;CHECK(SDL_PushEvent(&event)==1);update();frame();CHECK(value("Voxels","Left")==0);
 SDL_WarpMouseInWindow(window,1,1);for(int i=0;i<2;++i)frame();CHECK(value("Voxels","Hovered")==0);CHECK(value("Voxels","X")==-1);
 Fn<void(*)()>(p,"Close_All")();Fn<void(*)()>(p,"Destructor")();FreeLibrary(p);std::cout<<"EDITOR_3D_RENDER_PASSED\n";
}
