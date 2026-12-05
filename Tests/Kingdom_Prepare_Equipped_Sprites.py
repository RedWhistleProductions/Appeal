"""Generate game-used actor bases without covered body/underwear pixels.

Source actor/head/wardrobe masters are preserved. The independent head+atlas
neckline mask is reused by the AND validator. All equipped frames must compose
identically to the originals before any generated sprite is installed.
"""
from pathlib import Path
import datetime,hashlib,importlib.util,json,shutil
ROOT=Path(__file__).resolve().parent.parent


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def run():
    masks=load('bitmask',ROOT/'Tests/Kingdom_Sprite_Bitmask_Check.py')
    decoder=load('alignment',ROOT/'Tests/Kingdom_Sprite_Alignment_Tests.py')
    sprites=masks.SPRITES;prepared=[];source_hashes={};frames_checked=0;removed=0
    for sex in ['Female','Male']:
        outfits=[(p,decoder.rgba(p)) for p in sorted((sprites/'Trades').glob(f'*/Wardrobe/{sex}/Wardrobe.png'))]
        assert len(outfits)==15
        for path in sorted((sprites/'Actors'/sex).glob('*/Actor.png')):
            actor=decoder.rgba(path);head_path=path.with_name('Head.png');head=decoder.rgba(head_path)
            atlas=json.loads(path.with_suffix('.json').read_text());base=masks.protected_frames(actor,head,atlas)
            for p in [path,path.with_suffix('.json'),head_path,head_path.with_suffix('.json')]+[p for p,_ in outfits]:
                source_hashes[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
            for outfit,wardrobe in outfits:
                for frame,(original,protected,cloth) in enumerate(zip(actor,base,wardrobe)):
                    assert not (masks.mask(protected)&masks.mask(cloth)),('Protected overlap',path,outfit,frame)
                    old=[w if w[3] else a for a,w in zip(original,cloth)]
                    new=[w if w[3] else a for a,w in zip(protected,cloth)]
                    assert new==old,('Removing visible body pixels',path,outfit,frame)
                    frames_checked+=1
            removed+=sum(bool(a[3]) and not b[3] for af,bf in zip(actor,base) for a,b in zip(af,bf))
            meta=dict(atlas,image='Equipped_Base.png',type='equipped_actor_base',source_actor='Actor.png',protection_mask='Head.png plus neckline_cutout',requires_wardrobe=True)
            prepared.append((path.with_name('Equipped_Base.png'),base,meta))
    assert len(prepared)==8 and frames_checked==1920
    backup=ROOT/'Obj'/('Equipped_Sprites_Backup_'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));backup.mkdir()
    for path,base,meta in prepared:
        for old in [path,path.with_suffix('.json')]:
            if old.exists():
                target=backup/old.relative_to(sprites);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(old,target)
        masks.png(path,base);path.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n')
    for p,digest in source_hashes.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest,p
    report={'equipped_bases':8,'actor_outfit_frames_unchanged':frames_checked,'covered_pixels_cleared':removed,'source_masters_unchanged':True,'source_sha256':source_hashes}
    (backup/'Report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('EQUIPPED_BASES_PREPARED:',frames_checked,'dressed frames pixel-identical;',removed,'covered pixels cleared; masters unchanged')
    print(backup)


if __name__=='__main__':run()
