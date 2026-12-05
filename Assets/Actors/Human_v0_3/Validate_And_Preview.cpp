#include "Actor.h"
#define APPEAL_VIDEO_BRIDGE
#include "Video_Plugin_API.h"
#include <filesystem>
#include <fstream>
#include <iostream>
#ifdef _WIN32
#define SDL_MAIN_HANDLED
#include <SDL2/SDL.h>
#include <SDL2/SDL_opengl.h>
#include <windows.h>
#endif
#define CHECK(x)                                                               \
  do {                                                                         \
    if (!(x))                                                                  \
      throw std::runtime_error("Asset check failed: " #x);                     \
  } while (0)
#ifdef _WIN32
template <class T> T Fn(HMODULE lib, const char *name) {
  auto fn = GetProcAddress(lib, name);
  CHECK(fn);
  return reinterpret_cast<T>(fn);
}
std::vector<unsigned char> pixels() {
  std::vector<unsigned char> out(960 * 768 * 4), row(960 * 4);
  glReadBuffer(GL_COLOR_ATTACHMENT0);
  glPixelStorei(GL_PACK_ALIGNMENT, 1);
  glReadPixels(0, 0, 960, 768, GL_RGBA, GL_UNSIGNED_BYTE, out.data());
  CHECK(glGetError() == GL_NO_ERROR);
  for (int y = 0; y < 384; ++y) {
    auto a = out.data() + y * 960 * 4, b = out.data() + (767 - y) * 960 * 4;
    std::copy_n(a, 960 * 4, row.data());
    std::copy_n(b, 960 * 4, a);
    std::copy(row.begin(), row.end(), b);
  }
  size_t foreground = 0;
  for (size_t i = 0; i < out.size(); i += 4)
    if (out[i] != 24 || out[i + 1] != 28 || out[i + 2] != 34)
      ++foreground;
  CHECK(foreground > 20000); // Reject empty/black/clear-only captures.
  size_t black = 0;
  for (size_t i = 0; i < out.size(); i += 4)
    if (out[i] == 0 && out[i + 1] == 0 && out[i + 2] == 0)
      ++black;
  CHECK(black < out.size() / 8);
  return out;
}
void screenshot(const std::filesystem::path &path) {
  auto p = pixels();
  std::ofstream f(path, std::ios::binary);
  f << "P6\n960 768\n255\n";
  for (size_t i = 0; i < p.size(); i += 4)
    f.write(reinterpret_cast<const char *>(p.data() + i), 3);
  CHECK(bool(f));
}
#endif
int main(int argc, char **argv) try {
  CHECK(argc >= 2);
  std::filesystem::path resources(argv[1]);
  std::vector<std::unique_ptr<Bananas3D::Actor>> actors;
  for (const auto &name : {"Male_v0_3.glb", "Female_v0_3.glb"}) {
    auto actor = std::make_unique<Bananas3D::Actor>(
        (resources / "Graphics/Meshes" / name).string());
    auto &a = *actor;
    CHECK(a.data->skins_count == 1);
    CHECK(a.data->skins[0].joints_count == 49);
    CHECK(a.data->animations_count == 4);
    CHECK(a.data->materials_count == 8);
    CHECK(a.primitives.size() == 8);
    size_t blended = 0;
    for (auto &p : a.primitives) {
      for (auto &m : a.Palette(p))
        for (int i = 0; i < 16; ++i)
          CHECK(std::abs(m[i] - Bananas3D::Identity()[i]) < 1e-5f);
      for (auto &v : p.vertices) {
        float sum = 0;
        int influences = 0;
        for (float w : v.weights) {
          CHECK(std::isfinite(w) && w >= 0);
          sum += w;
          influences += w > 0;
        }
        CHECK(std::abs(sum - 1) < 1e-5);
        blended += influences > 1;
        float n = 0;
        for (float x : v.normal)
          n += x * x;
        CHECK(n > .99f && n < 1.01f);
      }
    }
    CHECK(blended > 600);
    for (const auto &clip :
         {"Idle", "Wave", "Walk_InPlace", "Hand_Open_Close"}) {
      a.Play(clip, 0);
      for (double t : {0., .25, .5, .75, 1., 1.5, 2.}) {
        a.time = t;
        a.Evaluate();
        for (auto &m : a.world)
          for (float f : m)
            CHECK(std::isfinite(f));
        for (auto &p : a.primitives) {
          auto palette = a.Palette(p);
          for (size_t i = 0; i < p.vertices.size(); ++i) {
            auto v = a.Morphed(p, i);
            for (int row = 0; row < 3; ++row) {
              float transformed = 0;
              for (int w = 0; w < 4; ++w) {
                auto &m = palette[size_t(v.joints[w])];
                float f = m[12 + row];
                for (int k = 0; k < 3; ++k)
                  f += m[k * 4 + row] * v.position[k];
                transformed += f * v.weights[w];
              }
              CHECK(std::isfinite(transformed) && std::abs(transformed) < 5);
            }
          }
        }
      }
    }
    for (const auto &m : {"Body_Build", "Shoulder_Width", "Head_Width"})
      a.morph[m] = 1;
    for (auto &p : a.primitives)
      for (size_t i = 0; i < p.vertices.size(); ++i) {
        auto v = a.Morphed(p, i);
        for (float f : v.position)
          CHECK(std::isfinite(f));
      }
    actors.push_back(std::move(actor));
    std::cout << name
              << ": importer, bind pose, weights, normals, clips and morph "
                 "checks passed\n";
  }
  auto &a = *actors[0], &b = *actors[1];
  CHECK(a.data->nodes_count == b.data->nodes_count);
  for (size_t i = 0; i < a.data->nodes_count; ++i) {
    CHECK(std::string(a.data->nodes[i].name) == b.data->nodes[i].name);
    for (int k = 0; k < 3; ++k)
      CHECK(a.data->nodes[i].translation[k] == b.data->nodes[i].translation[k]);
    auto pa = a.data->nodes[i].parent, pb = b.data->nodes[i].parent;
    CHECK(bool(pa) == bool(pb));
    if (pa)
      CHECK(pa - a.data->nodes == pb - b.data->nodes);
  }
  std::cout << "SHARED_RIG_IDENTITY_PASSED\n";
#ifdef _WIN32
  if (argc >= 4) {
    auto plugin = LoadLibraryA(argv[2]);
    CHECK(plugin);
    Fn<void (*)()>(plugin, "Constructor")();
    Fn<void (*)(std::string)>(plugin, "Set_Paths")(resources.string());
    Fn<void (*)(std::string, std::string, int, int)>(plugin, "Add_Window")(
        "Assets", "Appeal Human v0.3 asset preview", 960, 768);
    Fn<void (*)(std::string, float, float, float, float, float, float)>(
        plugin, "Set_Ortho")("Assets", -1.8f, 1.8f, -.51f, 2.37f, -10, 10);
    Fn<void (*)(std::string, float, float, float)>(
        plugin, "Set_Camera_Location")("Assets", 0, 0, 0);
    // A retained asset-test target avoids compositor-dependent window capture.
    auto gen = reinterpret_cast<PFNGLGENFRAMEBUFFERSPROC>(
        SDL_GL_GetProcAddress("glGenFramebuffers"));
    auto bind = reinterpret_cast<PFNGLBINDFRAMEBUFFERPROC>(
        SDL_GL_GetProcAddress("glBindFramebuffer"));
    auto attach = reinterpret_cast<PFNGLFRAMEBUFFERTEXTURE2DPROC>(
        SDL_GL_GetProcAddress("glFramebufferTexture2D"));
    auto status = reinterpret_cast<PFNGLCHECKFRAMEBUFFERSTATUSPROC>(
        SDL_GL_GetProcAddress("glCheckFramebufferStatus"));
    auto destroy = reinterpret_cast<PFNGLDELETEFRAMEBUFFERSPROC>(
        SDL_GL_GetProcAddress("glDeleteFramebuffers"));
    CHECK(gen && bind && attach && status && destroy);
    GLuint fbo = 0, color = 0, depth = 0;
    gen(1, &fbo);
    bind(GL_FRAMEBUFFER, fbo);
    glGenTextures(1, &color);
    glBindTexture(GL_TEXTURE_2D, color);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 960, 768, 0, GL_RGBA,
                 GL_UNSIGNED_BYTE, nullptr);
    attach(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, color, 0);
    glGenTextures(1, &depth);
    glBindTexture(GL_TEXTURE_2D, depth);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT24, 960, 768, 0,
                 GL_DEPTH_COMPONENT, GL_UNSIGNED_INT, nullptr);
    attach(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, depth, 0);
    glDrawBuffer(GL_COLOR_ATTACHMENT0);
    CHECK(status(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE);
    auto load = Fn<bool (*)(std::string, std::string)>(plugin, "Load_Actor");
    auto orient = Fn<void (*)(std::string, float, float, float)>(
        plugin, "Set_Orientation");
    auto play = Fn<bool (*)(std::string, std::string, double)>(
        plugin, "Play_Actor_Clip");
    auto seek = Fn<void (*)(std::string, double)>(plugin, "Seek_Actor");
    auto render = Fn<void (*)()>(plugin, "Render");
    CHECK(load("Male", "Male_v0_3.glb"));
    CHECK(load("Female", "Female_v0_3.glb"));
    Fn<void (*)(std::string, float, float, float)>(plugin, "Set_Location")(
        "Male", -.9f, 0, 0);
    Fn<void (*)(std::string, float, float, float)>(plugin, "Set_Location")(
        "Female", .9f, 0, 0);
    std::filesystem::path output(argv[3]);
    std::filesystem::create_directories(output);
    for (auto view : std::vector<std::pair<std::string, float>>{
             {"Front", 180}, {"ThreeQuarter", 215}, {"Side", 270}}) {
      for (const auto &name : {"Male", "Female"})
        orient(name, view.second, 0, 0);
      render();
      screenshot(output / (view.first + ".ppm"));
    }
    Fn<void (*)(std::string, float, float, float, float, float, float)>(
        plugin, "Set_Ortho")("Assets", -1.9f, 1.9f, -.2f, 2.84f, -10, 10);
    for (const auto &name : {"Male", "Female"}) {
      orient(name, 195, 0, 0);
      play(name, "Wave", 0);
      seek(name, .9);
    }
    render();
    screenshot(output / "Wave.ppm");
    for (const auto &name : {"Male", "Female"}) {
      play(name, "Hand_Open_Close", 0);
      seek(name, 0);
    }
    render();
    screenshot(output / "Hands_Open.ppm");
    for (const auto &name : {"Male", "Female"})
      seek(name, 1);
    render();
    screenshot(output / "Hands_Closed.ppm");
    // Close-up of the male right hand. Other actor is outside this viewport.
    Fn<void (*)(std::string, float, float, float)>(plugin, "Set_Location")(
        "Male", 0, 0, 0);
    orient("Male", 180, 0, 0);
    orient("Female", 180, 0, 0);
    Fn<void (*)(std::string, float, float, float, float, float, float)>(
        plugin, "Set_Ortho")("Assets", -.96f, -.60f, .86f, 1.148f, -10, 10);
    seek("Male", 0);
    render();
    screenshot(output / "Hand_Detail_Open.ppm");
    seek("Male", 1);
    render();
    screenshot(output / "Hand_Detail_Closed.ppm");
    Fn<void (*)(std::string, float, float, float)>(plugin, "Set_Location")(
        "Male", -.9f, 0, 0);
    for (const auto &name : {"Male", "Female"})
      orient(name, 195, 0, 0);
    Fn<void (*)(std::string, float, float, float, float, float, float)>(
        plugin, "Set_Ortho")("Assets", -1.9f, 1.9f, -.2f, 2.84f, -10, 10);
    if (argc >= 5) {
      auto video = LoadLibraryA(argv[4]);
      CHECK(video);
      Fn<void (*)()>(video, "Constructor")();
      auto path = (output / "Hand_Open_Close_Preview.mkv").string();
      CHECK(Fn<bool (*)(const char *, int, int, int)>(video, "Record_Start")(
          path.c_str(), 960, 768, 24));
      std::vector<unsigned char> first, middle;
      for (int frame = 0; frame < 48; ++frame) {
        for (const auto &name : {"Male", "Female"})
          seek(name, double(frame) / 24);
        render();
        auto p = pixels();
        if (frame == 0)
          first = p;
        if (frame == 24)
          middle = p;
        Video_Frame input;
        input.Width = 960;
        input.Height = 768;
        input.Stride = 960 * 4;
        input.Pixels = p.data();
        CHECK(Fn<bool (*)(const Video_Frame *)>(video, "Record_Frame")(&input));
      }
      CHECK(Fn<bool (*)()>(video, "Record_Stop")());
      CHECK(first != middle);
      CHECK(Fn<bool (*)(std::string, std::string)>(video, "Load")("Preview",
                                                                  path));
      auto compare = [&](const std::vector<unsigned char> &expected) {
        Video_Frame actual;
        CHECK(Fn<bool (*)(std::string, Video_Frame *)>(video, "Get_Frame")(
            "Preview", &actual));
        CHECK(actual.Width == 960 && actual.Height == 768);
        for (int y = 0; y < 768; ++y)
          for (int x = 0; x < 960 * 4; ++x)
            CHECK(actual.Pixels[y * actual.Stride + x] ==
                  expected[size_t(y) * 960 * 4 + x]);
      };
      compare(first);
      CHECK(Fn<bool (*)(double)>(video, "Seek")(1));
      Fn<void (*)()>(video, "Update")();
      compare(middle);
      std::cout << "RENDERED_PREVIEW_DECODED_PIXEL_ROUNDTRIP_PASSED\n";
      Fn<void (*)()>(video, "Destructor")();
      FreeLibrary(video);
    }
    for (const auto &name : {"Male", "Female"}) {
      play(name, "Walk_InPlace", 0);
      seek(name, .25);
    }
    render();
    screenshot(output / "Walk_InPlace.ppm");
    bind(GL_FRAMEBUFFER, 0);
    destroy(1, &fbo);
    glDeleteTextures(1, &color);
    glDeleteTextures(1, &depth);
    Fn<void (*)()>(plugin, "Close_All")();
    Fn<void (*)()>(plugin, "Destructor")();
    FreeLibrary(plugin);
    std::cout << "HUMAN_V0_3_RUNTIME_RENDER_PASSED\n";
  }
#endif
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
