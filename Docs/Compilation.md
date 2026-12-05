# Compiling a project

The first Appeal compiler packages a project's reachable scripts into one text
file with the `.AppealC` extension. It is a compiled script, not a native
executable or bytecode. Run it with the rebuilt Appeal interpreter.

```powershell
.\Appeal.exe --compile "C:\Games\MyGame"
.\Appeal.exe --compile "C:\Games\MyGame\Main.Appeal" "C:\Games\MyGame\Game.AppealC"
.\Appeal.exe "C:\Games\MyGame\Game.AppealC"
```

A directory input selects `Main.Appeal`. Without an output argument, the compiler
replaces the entry script's extension with `.AppealC`. Existing output files and
source files are never overwritten. Compiler failures return exit code 1.

The output starts with the main script's content. Each literal `Run` is replaced
at its original position with the called script's contents, recursively. Only
reachable scripts are included; unused files are not appended. The generated
`Compiled_Run { ... }` command preserves the original source boundary: an early
`Return` exits the included script, `Return_Value` can publish expression results,
and `Done` still stops the program. Functions and conditional bodies remain
deferred until execution. File-based `Loop` targets become inline loop blocks.

For project-local references the compiler checks the project entry directory,
then the including script's directory, then the working directory, then the
configured resource `Appeal` directory. `Libraries/...` references first use the
resource root. Absolute paths and optional `.Appeal` suffixes are supported.
`APPEAL_RESOURCE_FOLDER` selects the resource root just as it does for execution.
Keep references unambiguous: the interpreter's existing resource/cwd lookup does
not automatically resolve paths relative to the entry script.

## Preprocessing

Constant `Add`, `Subtract`, `Multiply`, `Divide`, and `Return_Value` expressions
are replaced with the existing preprocessor's output, including nested constant
expressions. For example:

```text
Print (Multiply (Add 1 2) 4)
```

becomes:

```text
Print "12"
```

Variables, input, clocks, globals, function calls, and module expressions retain
runtime evaluation. A nested constant expression inside a dynamic expression
can still be folded. Compilation never launches the game, loads plugins, or
executes arbitrary project expressions. This avoids freezing live game state
or triggering side effects during a build.

## Initial limits

- `Run` and file-based `Loop` targets must be literal paths. Computed targets
  report a compile error; they are not silently left as external dependencies.
- Recursive file includes report an error. Repeated nonrecursive includes work.
- Use quotes around literal command words in module arguments (for example,
  a button caption `"Run"`). The initial compiler transforms reserved command
  tokens without loading third-party module argument grammars.
- Assets, modules, plugins, and their configuration/dependencies remain external.
  The compiled script is not a standalone game package.
- `.AppealC` remains readable source; it provides no encryption or obfuscation.

## Verification

```powershell
make
make test
python Tests/Script_Compiler_Tests.py
```

Compiler tests compare source/compiled execution, remove original scripts before
running the compiled file, and check folding, live variables, early returns,
functions, loops, returned values, termination, and failure handling.
