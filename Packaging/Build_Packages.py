"""Build reviewable Windows runtime, component and app ZIPs without publishing."""
from pathlib import Path
import argparse,json,shutil,zipfile,datetime
ROOT=Path(__file__).resolve().parent.parent
SKIP={'.git','.deps','obj','OBJ','Obj','build','__pycache__','Dev_Docs','Dev Docs'}
def copy(source,target):
    shutil.copytree(source,target,ignore=shutil.ignore_patterns(*SKIP,'*.appealdb-wal','*.appealdb-shm'),dirs_exist_ok=True)
def zip_tree(source,target):
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as out:
        for file in sorted(source.rglob('*')):
            if file.is_file():out.write(file,file.relative_to(source).as_posix())
def windows_x64(file):
    with file.open('rb') as stream:
        if stream.read(2)!=b'MZ':return False
        stream.seek(60);offset=int.from_bytes(stream.read(4),'little')
        stream.seek(offset)
        return stream.read(6)==b'PE\0\0\x64\x86'

def component(source,stage):
    data=json.loads((source/'Package.json').read_text());binary=source/(data['id']+'.dll')
    if not binary.is_file():raise RuntimeError(f'Missing binary: {binary}')
    stage.mkdir(parents=True);shutil.copy2(binary,stage/binary.name)
    shutil.copy2(source/'Package.json',stage/'Package.json')
    for folder in ['Docs','src']:
        if (source/folder).exists():
            if folder=='src':
                (stage/'src').mkdir()
                for file in (source/'src').glob('*.h'):shutil.copy2(file,stage/'src'/file.name)
            else:copy(source/folder,stage/folder)
    examples=data.get('examples')
    if examples and (source/examples).exists():copy(source/examples,stage/examples)
    if data['type']=='Plugin':
        # Dependencies remain beside their owning plugin; the loader searches it.
        candidates={}
        for file in sorted((source/'.deps').rglob('*.dll'),key=lambda p:(0 if 'windows-x64/bin' in p.as_posix() else 1,p.as_posix())):
            if file.name.lower()==binary.name.lower() or file.name.startswith('Appeal_Module_') or not windows_x64(file):continue
            candidates.setdefault(file.name.lower(),file)
        metadata=source/'plugin.json'
        if metadata.exists():
            shutil.copy2(metadata,stage/'plugin.json')
            for name in json.loads(metadata.read_text()).get('runtime_dependencies',{}).get('windows',[]):
                found=source/name
                if not found.is_file():found=ROOT/name
                if not found.is_file():raise RuntimeError(f'Missing declared dependency: {source.name}/{name}')
                candidates.setdefault(name.lower(),found)
        for file in candidates.values():
            # Match the runtime DLL set already exercised by this checkout.
            canonical=source/file.name
            if not canonical.is_file():canonical=ROOT/file.name
            chosen=canonical if canonical.is_file() else file
            if not windows_x64(chosen):raise RuntimeError(f'Expected Windows x64 dependency: {chosen}')
            shutil.copy2(chosen,stage/file.name)
    for name in ['LICENSE','README.md']:
        if (source/name).exists():shutil.copy2(source/name,stage/name)
    if not (stage/'LICENSE').exists():shutil.copy2(ROOT/'LICENSE',stage/'LICENSE')
    if (source/'.deps').exists():
        for file in (source/'.deps').rglob('*'):
            if file.is_file() and file.name.lower().startswith(('license','copying','copyright','notice')) and file.stat().st_size<1048576:
                target=stage/'Licenses'/file.relative_to(source/'.deps');target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(file,target)
    return data

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);args=parser.parse_args()
    version=(ROOT/'VERSION').read_text().strip();output=(args.output or ROOT/'Dist'/('Release-'+version+'-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))).resolve()
    if output.exists():raise RuntimeError('Output already exists; choose a fresh release folder')
    output.mkdir(parents=True);stage=output/'Staging';stage.mkdir();records=[]
    for source in sorted((ROOT/'Modules').glob('Appeal_Module_*'))+sorted((ROOT/'Plugins').glob('*/*')):
        if not (source/'Package.json').exists():continue
        data=json.loads((source/'Package.json').read_text());dest=stage/data['id'];component(source,dest)
        archive=output/(data['id']+'-'+data.get('version',version)+'.zip');zip_tree(dest,archive);records.append({'kind':data['type'],'id':data['id'],'archive':archive.name})
    runtime=stage/'Appeal';runtime.mkdir();shutil.copy2(ROOT/'Appeal.exe',runtime/'Appeal.exe')
    for file in ['libstdc++-6.dll','libgcc_s_seh-1.dll','libwinpthread-1.dll','libssp-0.dll']:
        if (ROOT/file).exists():shutil.copy2(ROOT/file,runtime/file)
    for file in ['README.md','LICENSE','VERSION']:shutil.copy2(ROOT/file,runtime/file)
    copy(ROOT/'Resources/Examples/Getting_Started',runtime/'Resources/Examples/Getting_Started')
    for module,plugin in [('Graphics','Appeal_SDL2_Legacy_OpenGL_Graphics'),('Input','Appeal_SDL2_Input'),('Files','Appeal_Standard_Files')]:
        mod='Appeal_Module_'+module;copy(stage/mod,runtime/'Modules'/mod)
        copy(stage/plugin,runtime/'Plugins'/module/plugin)
        examples=module+'_Examples'
        if (ROOT/'Resources/Examples'/examples).exists():copy(ROOT/'Resources/Examples'/examples,runtime/'Resources/Examples'/examples)
    for utility in ['Browser','Package_Manager']:copy(ROOT/'Apps/Utility'/utility,runtime/'Apps/Utility'/utility)
    archive=output/('Appeal-'+version+'-windows-x64.zip');zip_tree(runtime,archive);records.append({'kind':'Runtime','id':'Appeal','archive':archive.name})
    for source in sorted((ROOT/'Apps').glob('*/*')):
        manifest=source/'App.json'
        if not manifest.exists():continue
        data=json.loads(manifest.read_text())
        if not (source/(data.get('entry') or 'Appeal/Main.Appeal')).is_file():records.append({'kind':'AssetsOnly','id':data['id'],'status':'Not packaged; no gameplay entry script'});continue
        dest=stage/('App-'+data['id']);copy(source,dest);archive=output/(data['id']+'-'+data.get('version',version)+'.zip');zip_tree(dest,archive);records.append({'kind':'App','id':data['id'],'archive':archive.name})
    (output/'Packages.json').write_text(json.dumps({'version':version,'status':'local-release-candidates-not-published','packages':records},indent=2)+'\n')
    print(output)
if __name__=='__main__':main()
