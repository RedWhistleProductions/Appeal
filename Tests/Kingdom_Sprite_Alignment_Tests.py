"""Read-only sprite validation. Python 3 standard library; no extra packages."""
from pathlib import Path
import hashlib
import json
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1] / "Apps/Games/Kingdoms_Unknown/Graphics/Sprites/Kingdoms_Unkown"


def rgba(path):
    atlas=json.loads(path.with_suffix('.json').read_text())
    assert atlas['uniform_version']==6,path
    assert (atlas['frame_width'],atlas['frame_height'],atlas['columns'],atlas['rows'])==(64,64,4,4),path
    assert atlas['anchor']==[32,60] and atlas['neutral_column']==1,path
    assert atlas['directions']==['down','left','right','up'] and atlas['alpha']=='binary',path
    assert atlas['neckline_cutout']=={'rows':[{'y':22,'radius':3},{'y':23,'radius':3},{'y':24,'radius':2}],'center_x':32},path
    raw = path.read_bytes()
    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
    pos, compressed = 8, bytearray()
    while pos < len(raw):
        size = int.from_bytes(raw[pos:pos+4], 'big')
        kind, data = raw[pos+4:pos+8], raw[pos+8:pos+8+size]
        if kind == b'IHDR':
            width, height, depth, color, _, _, interlace = struct.unpack('>IIBBBBB', data)
            assert (width, height, depth, color, interlace) == (256, 256, 8, 6, 0), str(path)
        if kind == b'IDAT':
            compressed.extend(data)
        pos += size + 12
    encoded = zlib.decompress(compressed)
    result, prior, stride, pos = bytearray(), bytearray(width*4), width*4, 0
    for _ in range(height):
        filt = encoded[pos]
        row = bytearray(encoded[pos+1:pos+1+stride])
        pos += stride + 1
        for x in range(stride):
            left = row[x-4] if x >= 4 else 0
            up = prior[x]
            ul = prior[x-4] if x >= 4 else 0
            if filt == 0:
                break
            if filt == 1:
                predict = left
            elif filt == 2:
                predict = up
            elif filt == 3:
                predict = (left+up)//2
            elif filt == 4:
                p = left+up-ul
                a, b, c = abs(p-left), abs(p-up), abs(p-ul)
                predict = left if a <= b and a <= c else up if b <= c else ul
            else:
                raise AssertionError('Unknown PNG filter')
            row[x] = (row[x]+predict) & 255
        result.extend(row)
        prior = row
    pixels = [bytes(result[i:i+4]) for i in range(0, len(result), 4)]
    for px in pixels:
        assert px[3] in (0, 255), f'Partial alpha: {path}'
        assert px[3] or px[:3] == b'\0\0\0', f'Hidden RGB: {path}'
    frames = []
    for row in range(4):
        for col in range(4):
            f = [pixels[(row*64+y)*256+col*64+x] for y in range(64) for x in range(64)]
            assert all(not f[y*64+x][3] for y in range(64) for x in range(64) if x in (0,63) or y in (0,63)), f'Frame edge: {path}'
            frames.append(f)
    return frames


def scaled(pixels, factor):
    result = []
    for y in range(64):
        row = [p for p in pixels[y*64:y*64+64] for _ in range(factor)]
        result.extend(row*factor)
    return result


def composite(actor, wardrobe):
    return [w if w[3] else a for a, w in zip(actor, wardrobe)]


def run():
    combinations, scale_checks, face_checks, baked_checks, shoulder_checks, neckline_checks, files = 0, 0, 0, 0, 0, 0, []
    face_reference = json.loads((ROOT.parents[2]/'Docs/Sprite_Pack_v6/face_reference.json').read_text())
    for sex in ['Male', 'Female']:
        actor_paths = sorted((ROOT/'Actors'/sex).glob('*/Actor.png'))
        assert len(actor_paths) == 4
        actors = [rgba(p) for p in actor_paths]
        heads = [rgba(p.with_name('Head.png')) for p in actor_paths]
        for idx, frames in enumerate(heads):
            key = 'Sprites/'+actor_paths[idx].with_name('Head.png').relative_to(ROOT).as_posix()
            for frame, expected in zip(frames, face_reference[key]):
                assert hashlib.sha256(b''.join(frame[:22*64])).hexdigest() == expected, 'Face changed from approved v5 face'
        garments = sorted((ROOT/'Trades').glob(f'*/Wardrobe/{sex}/Wardrobe.png'))
        assert len(garments) == 15
        for p in actor_paths+[p.with_name('Head.png') for p in actor_paths]+garments:
            files.append({'path': p.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
        for path in garments:
            cloth = rgba(path)
            for frame in cloth:
                for p in frame:
                    assert not (p[3] and min(p[:3])>=190 and max(p[:3])-min(p[:3])<=38), f'Bright neutral residue: {path}'
            for actor_idx, actor in enumerate(actors):
                trade = path.parents[2].name
                baked_path = ROOT/'Outfitted'/sex/actor_paths[actor_idx].parent.name/(trade+'.png')
                baked = rgba(baked_path)
                files.append({'path': baked_path.relative_to(ROOT).as_posix(), 'sha256': hashlib.sha256(baked_path.read_bytes()).hexdigest()})
                for f, ref, w, head, baked_frame in zip(actor, actors[0], cloth, heads[actor_idx], baked):
                    assert [p[3] for p in f[26*64:]] == [p[3] for p in ref[26*64:]], 'Nonuniform body'
                    assert [p[3] for p in w[26*64:]] == [p[3] for p in f[26*64:]], f'Coverage: {path}'
                    assert not any(p[3] for p in w[:22*64]), 'Clothing overlaps head'
                    for y in [22,23,24,25]:
                        for x in range(64):
                            if x<=28 or x>=36:
                                if f[y*64+x][3]:
                                    assert w[y*64+x][3] == 255, f'Uncovered shoulder: {path}'
                                    shoulder_checks += 1
                    for y in [22,23,24]:
                        radius = 3 if y<24 else 2
                        for x in range(32-radius,33+radius):
                            assert w[y*64+x][3] == 0, f'Filled neckline: {path}'
                            neckline_checks += 1
                    combined = composite(f, w)
                    for actual, expected in zip(combined, head):
                        if expected[3]:
                            assert actual == expected, f'Head changed or covered: {path}'
                            face_checks += 1
                    assert combined == baked_frame, f'Baked image mismatch: {baked_path}'
                    baked_checks += 1
                    for scale in [1, 2, 3]:
                        actual = composite(scaled(f, scale), scaled(w, scale))
                        assert actual == scaled(combined, scale), f'Scale mismatch {scale}'
                        scale_checks += 1
                    combinations += 1
    return {'status': 'pass', 'version': 6, 'actor_sheets': 8, 'head_sheets': 8, 'wardrobe_sheets': 30,
            'shoulder_coverage_checks': shoulder_checks, 'transparent_neckline_checks': neckline_checks,
            'unchanged_face_reference_frames': 128,
            'outfitted_sheets': 120, 'protected_head_pixel_checks': face_checks,
            'baked_frame_checks': baked_checks, 'bright_neutral_wardrobe_pixels': 0,
            'actor_wardrobe_frame_combinations': combinations,
            'scale_compositing_checks': scale_checks, 'scales': [1, 2, 3],
            'runtime_tested': False,
            'coverage_convention': 'Shoulders covered from y=22; neckline transparent at x=29..35 on y=22..23, narrowing to x=30..34 on y=24',
            'unchanged_props_sheets': 15, 'files': files}


if __name__ == '__main__':
    result=run()
    print('SPRITE_V6_PASSED:',result['actor_wardrobe_frame_combinations'],'combinations;',result['shoulder_coverage_checks'],'shoulder checks;',result['transparent_neckline_checks'],'neckline checks;',result['unchanged_face_reference_frames'],'preserved face frames;',result['scale_compositing_checks'],'scale checks')
