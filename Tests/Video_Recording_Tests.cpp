#define APPEAL_VIDEO_BRIDGE
#include "../Modules/Appeal_Module_Video/src/Video_Plugin_API.h"
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <windows.h>
#define CHECK(x)                                                               \
  do {                                                                         \
    if (!(x))                                                                  \
      throw std::runtime_error("Failed: " #x);                                 \
  } while (0)
template <class T> T Fn(HMODULE p, const char *n) {
  auto f = GetProcAddress(p, n);
  CHECK(f);
  return reinterpret_cast<T>(f);
}
int main(int argc, char **argv) try {
  CHECK(argc == 3);
  auto p = LoadLibraryA(argv[1]);
  CHECK(p);
  Fn<void (*)()>(p, "Constructor")();
  auto start = Fn<bool (*)(const char *, int, int, int)>(p, "Record_Start");
  auto frame = Fn<bool (*)(const Video_Frame *)>(p, "Record_Frame");
  auto stop = Fn<bool (*)()>(p, "Record_Stop");
  auto error = Fn<std::string (*)()>(p, "Last_Error");
  CHECK(!start(argv[2], 0, 32, 24));
  CHECK(start(argv[2], 32, 24, 24));
  CHECK(!start(argv[2], 32, 24, 24));
  std::vector<uint8_t> pixels(32 * 24 * 4);
  for (size_t i = 0; i < pixels.size(); ++i)
    pixels[i] = uint8_t((i * 37) % 251);
  Video_Frame input;
  input.Width = 32;
  input.Height = 24;
  input.Stride = 128;
  input.Pixels = pixels.data();
  for (int i = 0; i < 12; ++i) {
    CHECK(frame(&input));
    CHECK(std::abs(Fn<double (*)()>(p, "Record_Time")() - double(i + 1) / 24) <
          1e-9);
  }
  CHECK(stop());
  CHECK(!stop());
  CHECK(Fn<bool (*)(std::string, std::string)>(p, "Load")("Result", argv[2]));
  Video_Frame decoded;
  CHECK(Fn<bool (*)(std::string, Video_Frame *)>(p, "Get_Frame")("Result",
                                                                 &decoded));
  CHECK(decoded.Width == 32 && decoded.Height == 24);
  for (int y = 0; y < 24; ++y)
    for (int x = 0; x < 128; ++x)
      CHECK(decoded.Pixels[y * decoded.Stride + x] == pixels[y * 128 + x]);
  auto info = Fn<std::string (*)(std::string, std::string)>(p, "Info");
  CHECK(std::abs(std::stod(info("Result", "Duration")) - .5) < .05);
  CHECK(info("Result", "Has_Audio") == "0");
  Fn<void (*)()>(p, "Destructor")();
  FreeLibrary(p);
  std::cout << "VIDEO_RECORDING_LOSSLESS_ROUNDTRIP_PASSED\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
