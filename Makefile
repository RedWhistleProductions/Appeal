# Compiler
CXX ?= g++
WINDRES ?= windres

# Compiler flags
CXXFLAGS = -g -Wall -pthread
LDFLAGS =
LDLIBS =

# Directories
SRC_DIR = ./Source
OBJ_ROOT = ./Obj
BIN_DIR = .
PREFIX ?= /usr/local
BINDIR ?= $(PREFIX)/bin
LIBDIR ?= $(PREFIX)/lib/appeal
DATADIR ?= $(PREFIX)/share/appeal
DESTDIR ?=

# Source files
SRC_FILES = $(wildcard $(SRC_DIR)/*.cpp)

# Object files
OBJ_FILES = $(patsubst $(SRC_DIR)/%.cpp, $(OBJ_DIR)/%.o, $(SRC_FILES))
RES_FILES =

# Executable
ifeq ($(OS),Windows_NT)
	EXE_EXT = .exe
	OBJ_DIR = $(OBJ_ROOT)/Windows
	RC_FILES = $(wildcard $(SRC_DIR)/*.rc)
	RES_FILES = $(patsubst $(SRC_DIR)/%.rc, $(OBJ_DIR)/%.res, $(RC_FILES))
else
	EXE_EXT =
	OBJ_DIR = $(OBJ_ROOT)/Linux
	LDLIBS += -ldl
endif
TARGET = $(BIN_DIR)/Appeal$(EXE_EXT)

# Default target
all: $(TARGET)

install: $(TARGET)
	mkdir -p $(DESTDIR)$(LIBDIR) $(DESTDIR)$(BINDIR)
	cp $(TARGET) $(DESTDIR)$(LIBDIR)/Appeal$(EXE_EXT)
	cp -R Modules Plugins Extensions Resources Apps $(DESTDIR)$(LIBDIR)/
	printf '#!/bin/sh\nAPPEAL_HOME="$(LIBDIR)" exec "$(LIBDIR)/Appeal$(EXE_EXT)" "$$@"\n' > $(DESTDIR)$(BINDIR)/appeal
	chmod +x $(DESTDIR)$(BINDIR)/appeal

# Link object files to create the executable
$(TARGET): $(OBJ_FILES) $(RES_FILES)
	$(CXX) $(CXXFLAGS) $(LDFLAGS) -o $@ $^ $(LDLIBS)

# Compile source files to object files
$(OBJ_DIR)/%.o: $(SRC_DIR)/%.cpp
	@mkdir -p $(OBJ_DIR)
	$(CXX) $(CXXFLAGS) -MMD -MP -c -o $@ $<

# Headers define the shared interpreter interface, so changes must rebuild all
# affected objects, not just the cpp file that happened to be edited.
-include $(OBJ_FILES:.o=.d)

$(OBJ_DIR)/Preprocessor_Tests$(EXE_EXT): Tests/Preprocessor_Tests.cpp $(filter-out $(OBJ_DIR)/main.o,$(OBJ_FILES)) $(wildcard Source/*.h)
	$(CXX) $(CXXFLAGS) -I$(SRC_DIR) -o $@ $< $(filter-out $(OBJ_DIR)/main.o,$(OBJ_FILES)) $(LDLIBS)

$(OBJ_DIR)/Named_List_Memory_Tests$(EXE_EXT): Tests/Named_List_Memory_Tests.cpp $(wildcard Source/*.h)
	$(CXX) $(CXXFLAGS) -I$(SRC_DIR) -o $@ $<

test: $(OBJ_DIR)/Preprocessor_Tests$(EXE_EXT) $(OBJ_DIR)/Named_List_Memory_Tests$(EXE_EXT)
	./$(OBJ_DIR)/Preprocessor_Tests$(EXE_EXT)
	./$(OBJ_DIR)/Named_List_Memory_Tests$(EXE_EXT)

# Runtime is native Appeal; Python is only the integration-test runner.
storyboard-components:
	$(MAKE) -C Modules/Appeal_Module_Graphics -f Makefile
	$(MAKE) -C Plugins/Graphics/Appeal_SDL2_Legacy_OpenGL_Graphics -f Makefile
	$(MAKE) -C Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics -f Makefile

test-storyboard: $(TARGET) storyboard-components
	python Tests/Storyboard_Tests.py

storyboard: $(TARGET) storyboard-components
	./$(TARGET) --storyboard

# Compile Windows resource files
$(OBJ_DIR)/AppIcon.res: $(SRC_DIR)/AppIcon.ico

$(OBJ_DIR)/%.res: $(SRC_DIR)/%.rc
	@mkdir -p $(OBJ_DIR)
	$(WINDRES) $< -O coff -o $@

# Clean up
clean:
	rm -rf $(OBJ_ROOT) $(TARGET)

.PHONY: all install clean test test-storyboard storyboard storyboard-components

# Native desktop App Browser (GTK 3 + SDL2 development packages on Linux).
ifeq ($(OS),Windows_NT)
NATIVE_GUI_PLUGIN = Appeal_Win32_Native_GUI
else
NATIVE_GUI_PLUGIN = Appeal_GTK_Native_GUI
endif
native-gui-components:
	$(MAKE) -C Modules/Appeal_Module_Native_GUI -f Makefile
	$(MAKE) -C Plugins/Native_GUI/$(NATIVE_GUI_PLUGIN) -f Makefile
app-browser: $(TARGET) native-gui-components
	./$(TARGET) Apps/Utility/App_Browser
.PHONY: native-gui-components app-browser

test-native-gui: $(TARGET) native-gui-components
	python Tests/Native_GUI_Tests.py
.PHONY: test-native-gui
