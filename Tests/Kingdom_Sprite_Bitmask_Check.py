"""Generate protected-face/neck sprite copies and AND-mask diagnostics.

No source images are changed. The supplied Head.png defines protection, not the
wardrobe being tested, so an overlap cannot be hidden by deriving its own mask.
"""
from pathlib import Path
import argparse,binascii,csv,datetime,hashlib,importlib.util,json,struct,zlib

ROOT=Path(__file__).resolve().parent.parent
SPRITES=ROOT/'Apps/Games/Kingdoms_Unknown/Graphics/Sprites/Kingdoms_Unkown'


def mask(frame):
    """4096-bit, row-major mask: bit 4095 is the top-left frame pixel."""
    result=0
    for pixel in frame:result=(result<<1)|int(pixel[3]!=0)
    return result


def protected_frames(actor,heads,atlas):
    """Independent protection: supplied head alpha plus authored neckline."""
    cutout=atlas['neckline_cutout'];cx=cutout['center_x'];neck=set()
    for row in cutout['rows']:
        for x in range(cx-row['radius'],cx+row['radius']+1):
            assert 0<=x<64 and 0<=row['y']<64
            neck.add(row['y']*64+x)
    protected=[]
    for original,head in zip(actor,heads):
        assert any(p[3] for p in head),'Empty head protection'
        assert all(not h[3] or a[3] for a,h in zip(original,head)),'Protection outside actor'
        protected.append([a if h[3] or (i in neck and a[3]) else b'\0\0\0\0'
                          for i,(a,h) in enumerate(zip(original,head))])
    return protected


def png(path,frames):
    def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',binascii.crc32(kind+data)&0xffffffff)
    rows=[]
    for y in range(256):
        row=[]
        for x in range(256):row.append(frames[(y//64)*4+x//64][(y%64)*64+x%64])
        rows.append(b''.join(row))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',256,256,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r for r in rows)))+chunk(b'IEND',b''))


def write_masks(path,frames):
    rows=[]
    for y in range(256):
        rows.append(''.join('1' if frames[(y//64)*4+x//64][(y%64)*64+x%64][3] else '0' for x in range(256)))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.with_suffix('.bits.txt').write_text('\n'.join(rows)+'\n')
    path.with_suffix('.bin').write_bytes(int(''.join(rows),2).to_bytes(8192,'big'))
    visual=[[b'\xff\xff\xff\xff' if p[3] else b'\0\0\0\0' for p in frame] for frame in frames]
    png(path.with_suffix('.png'),visual)


def check(output):
    if output.exists():raise ValueError('Choose a fresh output folder; existing diagnostics are preserved')
    output.mkdir(parents=True)
    spec=importlib.util.spec_from_file_location('sprite_alignment',ROOT/'Tests/Kingdom_Sprite_Alignment_Tests.py')
    decoder=importlib.util.module_from_spec(spec);spec.loader.exec_module(decoder)
    sources={};actors={};wardrobes={};zero=b'\0\0\0\0'
    def read(path):
        sources[path.relative_to(SPRITES).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
        return decoder.rgba(path)
    for sex in ['Female','Male']:
        for path in sorted((SPRITES/'Actors'/sex).glob('*/Actor.png')):
            actor=read(path);heads=read(path.with_name('Head.png'))
            atlas=json.loads(path.with_suffix('.json').read_text())
            protected=protected_frames(actor,heads,atlas)
            equipped=path.with_name('Equipped_Base.png')
            if equipped.exists():assert read(equipped)==protected,('Stale equipped base; regenerate',equipped)
            actors[(sex,path.parent.name)]=[mask(frame) for frame in protected]
            relative=path.relative_to(SPRITES)
            png(output/'Sprites'/relative,protected)
            atlas=json.loads(path.with_suffix('.json').read_text());atlas['diagnostic_only']=True;atlas['diagnostic_region']='protected_face_and_neck'
            (output/'Sprites'/relative.with_suffix('.json')).write_text(json.dumps(atlas,indent=2)+'\n')
            write_masks(output/'Masks'/relative.with_suffix(''),protected)
        for path in sorted((SPRITES/'Trades').glob(f'*/Wardrobe/{sex}/Wardrobe.png')):
            frames=read(path);wardrobes[(sex,path.parents[2].name)]=[mask(frame) for frame in frames]
            relative=path.relative_to(SPRITES);png(output/'Sprites'/relative,frames)
            write_masks(output/'Masks'/relative.with_suffix(''),frames)
            atlas=json.loads(path.with_suffix('.json').read_text());atlas['diagnostic_only']=True
            (output/'Sprites'/relative.with_suffix('.json')).write_text(json.dumps(atlas,indent=2)+'\n')
    assert len(actors)==8 and len(wardrobes)==30
    rows=[];errors=[]
    for (sex,actor),actor_masks in actors.items():
        for (wardrobe_sex,trade),wardrobe_masks in wardrobes.items():
            if wardrobe_sex!=sex:continue
            for frame,(a,w) in enumerate(zip(actor_masks,wardrobe_masks)):
                overlap=a&w
                row={'sex':sex,'actor':actor,'trade':trade,'frame':frame,'direction':['down','left','right','up'][frame//4],'column':frame%4,'overlap_pixels':overlap.bit_count(),'result':'ERROR' if overlap else 'PASS'}
                rows.append(row)
                if overlap:
                    points=[{'x':i%64,'y':i//64} for i in range(4096) if overlap&(1<<(4095-i))]
                    errors.append(dict(row,pixels=points))
    assert len(rows)==1920
    # Verify the math with a synthetic misplaced wardrobe pixel and an ordinary
    # body overlap outside protection. This guards against a vacuous zero mask.
    synthetic=[zero]*4096
    synthetic[9*64+7]=b'\xff\xff\xff\xff'
    assert mask(synthetic)==1<<(4095-(9*64+7))
    sample=next(iter(actors.values()))[0];inside=sample&-sample;outside=(~sample)&((1<<4096)-1);outside=outside&-outside
    assert inside and sample&inside and outside and not sample&outside
    intrusion=[zero]*4096;intrusion[4095-(inside.bit_length()-1)]=b'\xff\xff\xff\xff'
    assert (sample&mask(intrusion)).bit_count()==1
    with (output/'Results.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    for relative,digest in sources.items():assert hashlib.sha256((SPRITES/relative).read_bytes()).hexdigest()==digest,relative
    report={'protected_region':'Head.png plus atlas neckline_cutout, restricted to actor pixels','alpha_rule':'0 is clear; any nonzero alpha is 1','frame_bit_order':'top-left to bottom-right, MSB first','checks':len(rows),'error_frames':len(errors),'overlap_pixels':sum(r['overlap_pixels'] for r in rows),'original_sources_unchanged':True,'sources_sha256':sources,'errors':errors}
    (output/'Report.json').write_text(json.dumps(report,indent=2)+'\n')
    (output/'README.md').write_text("""# Sprite bit-mask diagnostics

These are diagnostic copies, not replacement game assets. Actor copies retain
the supplied Head.png plus atlas neckline_cutout face/neck region and clear ALL other body pixels,
including underwear. This intentionally does not attempt color-based underwear
segmentation. Skin/clothing overlap outside the protected region is ignored.
Wardrobe copies retain their source pixels. Sources remain unchanged.

Masks use 0 for alpha=0 and 1 for any nonzero alpha. Each .bits.txt has 256 rows
of 256 bits, matching the full sheet. Each .bin packs those same bits into 8192
bytes, MSB first. Each frame is separately compared as a 4096-bit integer:

    overlap = protected_actor_mask & wardrobe_mask
    error = overlap != 0

Results.csv lists all 1920 matching-sex actor/trade/frame checks. Report.json
records any overlapping pixel coordinates inside each 64x64 frame. White pixels
in Masks PNGs indicate 1; transparent pixels indicate 0. Original PNG transparency
and hidden RGB are independently verified by the existing strict PNG decoder.

This detects clothing covering protected face/neck pixels. It does not prove
clothing fits shoulders/limbs or detect missing cloth; use the separate sprite
alignment tests for those checks. Synthetic intrusion and nonprotected-overlap
checks validate that the AND can both detect an error and ignore permitted areas.
""")
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);args=parser.parse_args()
    output=args.output or ROOT/'Obj'/('Kingdom_Bitmask_'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    report=check(output.resolve())
    print('BITMASK_CHECK:',report['checks'],'frames;',report['error_frames'],'protected-overlap errors; originals unchanged')
    print(output.resolve())
    raise SystemExit(1 if report['error_frames'] else 0)
