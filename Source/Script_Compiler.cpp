#include "Script_Compiler.h"
#include "File_Data_Source.h"
#include "Appeal.h"
#include <filesystem>
#include <fstream>
#include <map>
#include <set>
#include <sstream>
#include <vector>

namespace
{
    namespace fs = std::filesystem;
    using Tokens = std::vector<std::string>;

    size_t Value_End(const Tokens &Source, size_t I)
    {
        if(I >= Source.size()) throw std::runtime_error("Missing compiler argument");
        if(Source[I] == "Var")
        {
            if(I + 1 >= Source.size()) throw std::runtime_error("Missing variable name");
            return I + 2;
        }
        if(Source[I] != "(") return I + 1;
        int Depth = 0;
        for(; I < Source.size(); ++I)
        {
            if(Source[I] == "(") ++Depth;
            if(Source[I] == ")" && --Depth == 0) return I + 1;
        }
        throw std::runtime_error("Missing ) in compiled source");
    }

    // Use Appeal's own arithmetic and expression evaluator, but only for a
    // deliberately small, side-effect-free subset. Never execute project code.
    bool Constant_Value(const Tokens &Source, size_t &I)
    {
        if(I == Source.size()) return false;
        std::string Token = Source[I++];
        if(Token == "(")
        {
            if(I == Source.size()) return false;
            std::string Op = Source[I++];
            if(Op != "Add" && Op != "Subtract" && Op != "Multiply" && Op != "Divide" &&
               Op != "Return_Value") return false;
            if(!Constant_Value(Source, I)) return false;
            if(Op != "Return_Value" && !Constant_Value(Source, I)) return false;
            return I < Source.size() && Source[I++] == ")";
        }
        return Token != "Var" && Token != ")" && Token != "Return" && Token != "Done";
    }

    Tokens Fold(const Tokens &Source)
    {
        Tokens Result;
        for(size_t I = 0; I < Source.size();)
        {
            size_t End = I;
            if(Source[I] == "(" && Constant_Value(Source, End))
            {
                Appeal App;
                Tokens Expression(Source.begin() + I + 1, Source.begin() + End - 1);
                auto Values = App.Preprocess_Expression(Expression);
                if(Values.size() != 1) throw std::runtime_error("Constant expression must return one value");
                // Re-quote results: a literal Run, Var, or '(' remains data.
                if(Values[0].find('"') != std::string::npos)
                    throw std::runtime_error("Cannot serialize a quote in a constant result");
                Result.push_back('"' + Values[0] + '"');
                I = End;
            }
            else Result.push_back(Source[I++]);
        }
        return Result;
    }

    std::string Literal(const std::string &Token)
    {
        if(Token.size() >= 2 && Token.front() == '"' && Token.back() == '"')
            return Token.substr(1, Token.size() - 2);
        return Token;
    }

    Tokens Read(const fs::path &Path)
    {
        File_Data_Source File(Path.string());
        Tokens Result;
        while(true)
        {
            std::string Raw = File.Get_Data();
            if(File.End_Of_Source()) break;
            bool Quoted = false;
            std::string Part;
            for(char C : Raw)
            {
                if(C == '"') Quoted = !Quoted;
                if(!Quoted && (C == '(' || C == ')'))
                {
                    if(!Part.empty()) Result.push_back(Part);
                    Part.clear();
                    Result.emplace_back(1, C);
                }
                else Part += C;
            }
            if(!Part.empty()) Result.push_back(Part);
        }
        return Result;
    }

    struct Compiler
    {
        fs::path Root, Resources;
        std::set<fs::path> Active, Inputs;

        fs::path Resolve(std::string Name, const fs::path &Parent)
        {
            for(char &C : Name) if(C == '\\') C = '/';
            fs::path Path(Name);
            if(!Path.has_extension()) Path += ".Appeal";
            std::vector<fs::path> Candidates;
            if(Path.is_absolute()) Candidates.push_back(Path);
            else
            {
                if(fs::is_regular_file(Resources/"App.json")||fs::is_regular_file(Resources/"Appeal/Main.Appeal"))Candidates={Resources/"Appeal"/Path,Root/Path,Parent/Path,Resources/Path};
                else Candidates = {Root / Path, Parent / Path, Path, Resources / "Appeal" / Path};
                if(Name.rfind("Libraries/", 0) == 0)
                    Candidates.insert(Candidates.begin(), Resources / "Appeal" / Path);
            }
            for(const auto &Candidate : Candidates)
                if(fs::is_regular_file(Candidate)) return fs::canonical(Candidate);
            throw std::runtime_error("Script not found: " + Name);
        }

        std::string Expand(const fs::path &Path)
        {
            if(!Active.insert(Path).second)
                throw std::runtime_error("Recursive Run cannot be flattened: " + Path.string());
            Inputs.insert(Path);
            Tokens Source = Fold(Read(Path));
            std::ostringstream Result;
            Result << "\n# Source: " << Path.filename().string() << '\n';
            Result << Transform(Source, Path);
            Active.erase(Path);
            return Result.str();
        }

        std::string Transform(const Tokens &Source, const fs::path &Path)
        {
            static const std::map<std::string, int> Arguments = {
                {"Print", 1}, {"Return_Value", 1}, {"Set_Var", 2},
                {"Define_Function", 1}, {"Call", 1}, {"If", 3},
                {"Random", 2}, {"Add", 2}, {"Subtract", 2}, {"Multiply", 2}, {"Divide", 2},
                {"Debug", 1}, {"Delay", 1}, {"Read_Line", 2},
                {"Del_Var", 1}, {"Print_Global", 1}, {"Set_Var_Global", 2},
                {"Add_Dynamic_Module", 2}, {"Add_Module", 1},
                {"Add_Extension", 1}, {"Add_Dynamic_Extension", 1}, {"Add_Data_Source", 1}
            };
            std::ostringstream Result;
            for(size_t I = 0; I < Source.size(); ++I)
            {
                if(Source[I] == "Loop" && I + 1 < Source.size() &&
                   (Source[I + 1] == "While" || Source[I + 1] == "Until"))
                {
                    size_t Target = I + 2; // Loop While/Until value operator value target
                    Target = Value_End(Source, Target);
                    ++Target;
                    Target = Value_End(Source, Target);
                    if(Target >= Source.size()) throw std::runtime_error("Missing Loop target");
                    Result << "Loop " << Source[I + 1] << ' ';
                    Tokens Condition(Source.begin() + I + 2, Source.begin() + Target);
                    Result << Transform(Condition, Path);
                    I = Target;
                    if(Source[I] == "{") Result << "{ ";
                    else
                    {
                        if(Source[I] == "Var" || Source[I] == "(")
                            throw std::runtime_error("Loop requires a literal script path or block");
                        Result << "{ " << Expand(Resolve(Literal(Source[I]), Path.parent_path())) << "\n} ";
                    }
                }
                else if(Source[I] == "Run")
                {
                    if(++I == Source.size() || Source[I] == "Var" || Source[I] == "(" ||
                       Source[I] == ")" || Source[I] == "Return" || Source[I] == "Done")
                        throw std::runtime_error("Run requires a literal script path in " + Path.string());
                    auto Child = Resolve(Literal(Source[I]), Path.parent_path());
                    // A source boundary is essential: Return exits only this include.
                    Result << "Compiled_Run { " << Expand(Child) << "\n} ";
                }
                else if(Arguments.count(Source[I]))
                {
                    int Count = Arguments.at(Source[I]);
                    Result << Source[I++] << ' ';
                    for(int Argument = 0; Argument < Count; ++Argument)
                    {
                        size_t End = Value_End(Source, I);
                        if(Source[I] == "(")
                        {
                            Tokens Expression(Source.begin() + I + 1, Source.begin() + End - 1);
                            Result << "( " << Transform(Expression, Path) << ") ";
                            I = End;
                        }
                        else for(; I < End; ++I) Result << Source[I] << ' ';
                    }
                    --I;
                }
                else Result << Source[I] << ' ';
            }
            return Result.str();
        }
    };
}

void Compile_Script(const std::string &Input, const std::string &Output,
                    const std::string &Resource_Folder)
{
    namespace fs = std::filesystem;
    fs::path Entry(Input);
    if(fs::is_directory(Entry)) Entry /= fs::is_regular_file(Entry/"Appeal/Main.Appeal")?"Appeal/Main.Appeal":"Main.Appeal";
    Compiler Build;
    Build.Resources = fs::absolute(Resource_Folder);
    Build.Root = fs::absolute(Entry).parent_path();
    Entry = Build.Resolve(Entry.string(), Build.Root);
    std::string Content = Build.Expand(Entry);
    auto Target = fs::weakly_canonical(fs::absolute(Output));
    if(Build.Inputs.count(Target)) throw std::runtime_error("Output would overwrite a source script");
    if(fs::exists(Target)) throw std::runtime_error("Output already exists: " + Output);
    std::ofstream File(Target, std::ios::binary);
    if(!File) throw std::runtime_error("Cannot create compiled script: " + Output);
    File << "# Appeal compiled script v1\n" << Content << '\n';
    File.close();
    if(!File) throw std::runtime_error("Cannot write compiled script: " + Output);
}
