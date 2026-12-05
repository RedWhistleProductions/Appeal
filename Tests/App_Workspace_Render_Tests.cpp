#define SDL_MAIN_HANDLED
#include <SDL.h>
#include "Appeal.h"
#include <windows.h>
#include <GL/gl.h>
#include <fstream>
#include <filesystem>
#include <iostream>
#include <vector>
int main(int argc,char **argv){
 if(argc!=5)return 2;Appeal app;app.Open_App(argv[1],argv[2]);app.Run(argv[3]);if(app.Failed)return 3;
 if(!SDL_GetWindowFromID(1)){std::cerr<<"No SDL window; PM_Open="<<app.Data_Manager.Variables["PM_Open"]<<" PM_Window="<<app.Data_Manager.Variables["PM_Window_Open"]<<" ticks="<<app.Data_Manager.Variables["Render_Ticks"]<<"\n";return 4;}
 auto plugin=GetModuleHandleA("Appeal_SDL2_Legacy_OpenGL_Graphics.dll");
 auto current=reinterpret_cast<std::string(*)(std::string)>(GetProcAddress(plugin,"GUI_File_Picker_Current"));
 std::string appName=std::filesystem::path(argv[1]).filename().string();
 if(!current||!std::filesystem::is_directory(current(appName=="Browser"?"Browser_Scripts":appName=="Package_Manager"?"PM_Picker":"GE_Project_Picker")))return 7;
 int width,height;SDL_GL_GetDrawableSize(SDL_GetWindowFromID(1),&width,&height);
 std::vector<unsigned char> pixels(width*height*3);glFinish();glReadBuffer(GL_BACK);glReadPixels(0,0,width,height,GL_RGB,GL_UNSIGNED_BYTE,pixels.data());if(glGetError()!=GL_NO_ERROR)return 5;
 size_t visible=0;for(auto c:pixels)visible+=c>80;if(visible<10000)return 6;
 std::ofstream out(argv[4],std::ios::binary);out<<"P6\n"<<width<<" "<<height<<"\n255\n";for(int y=height-1;y>=0;--y)out.write(reinterpret_cast<char*>(pixels.data()+y*width*3),width*3);
 std::cout<<"APP_WORKSPACE_RENDER_PASSED\n";
}
