#pragma once
#include <string>

// Packages source; does not execute the project or load its modules.
void Compile_Script(const std::string &Input, const std::string &Output,
                    const std::string &Resource_Folder);
