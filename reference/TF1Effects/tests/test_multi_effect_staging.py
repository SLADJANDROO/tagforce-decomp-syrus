#!/usr/bin/env python3
"""Host-only multi-file effect staging, capacity and release ZIP regressions."""
import importlib.util
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from stage_cards import StageError, effect_files, stage_cards
spec = importlib.util.spec_from_file_location('tf1_multi_package', ROOT/'scripts/codex/package_release.py')
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


def write(path, data='return effect { on={EVENT.NORMAL_SUMMON}, resolve=function(ctx) ctx:gain_lp(1) end }\n'):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data)


def card(root, name, cid):
    folder = root/'cards'/name
    write(folder/'card.toml', f'schema_version = 2\nid = {cid}\nmode = "vanilla_effect"\n')
    return folder


def invalid_preserves(root, out):
    marker = out/'keep.txt'
    marker.write_text('prior release')
    try:
        stage_cards(root, out, False, True)
    except StageError:
        pass
    else:
        raise AssertionError('Invalid effect authoring accepted')
    assert marker.read_text() == 'prior release'


def main():
    with tempfile.TemporaryDirectory(prefix='tf1-multi-stage-') as tmp:
        root=Path(tmp)/'project'; root.mkdir()
        folder=card(root,'hero-avian',6310)
        write(folder/'effects'/'normal.lua')
        write(folder/'effects'/'flip.lua')
        out=root/package.PLUGIN/'cards'
        assert stage_cards(root,out,False,True)==[(6310,'hero-avian')]
        assert effect_files(out/'hero-avian')==['effects/flip.lua','effects/normal.lua']
        assert not (out/'hero-avian'/'effect.lua').exists()
        # Legacy and bundle cannot both be active; errors retain prior release.
        write(folder/'effect.lua')
        invalid_preserves(root,out)
        (folder/'effect.lua').unlink()
        # Both spellings reserve filesystem objects, not merely readable files.
        # A directory at effect.lua and a regular file at effects are malformed.
        (folder/'effect.lua').mkdir()
        invalid_preserves(root,out)
        (folder/'effect.lua').rmdir()
        shutil.rmtree(folder/'effects')
        write(folder/'effects','not a directory')
        invalid_preserves(root,out)
        (folder/'effects').unlink()
        write(folder/'effects'/'normal.lua')
        write(folder/'effects'/'flip.lua')
        exact_name='x'*59+'.lua'
        write(folder/'effects'/exact_name)
        assert len(exact_name)==63
        assert stage_cards(root,out,False,True)==[(6310,'hero-avian')]
        (folder/'effects'/exact_name).unlink()
        for filename in ('not-lua.txt','.hidden.lua','space name.lua','x'*60+'.lua'):
            write(folder/'effects'/filename)
            invalid_preserves(root,out)
            (folder/'effects'/filename).unlink()
        (folder/'effects'/'nested').mkdir()
        invalid_preserves(root,out)
        (folder/'effects'/'nested').rmdir()
        (folder/'effects'/'link.lua').symlink_to(folder/'effects'/'normal.lua')
        invalid_preserves(root,out)
        (folder/'effects'/'link.lua').unlink()
        for size in (0,16385):
            (folder/'effects'/'normal.lua').write_bytes(b'x'*size)
            invalid_preserves(root,out)
        (folder/'effects'/'normal.lua').write_bytes(b'x'*16384)
        assert stage_cards(root,out,False,True)==[(6310,'hero-avian')]
        write(folder/'effects'/'normal.lua')
        # Exactly eight effects are legal; the ninth fails before publication.
        for i in range(6): write(folder/'effects'/f'extra-{i}.lua')
        assert len(effect_files(folder))==8
        assert stage_cards(root,out,False,True)==[(6310,'hero-avian')]
        write(folder/'effects'/'ninth.lua')
        invalid_preserves(root,out)
        (folder/'effects'/'ninth.lua').unlink()
        # Removing all effects must not silently create an inert vanilla override.
        shutil.rmtree(folder/'effects'); (folder/'effects').mkdir()
        invalid_preserves(root,out)
        (folder/'effects').rmdir()
        write(folder/'effect.lua')
        assert stage_cards(root,out,False,True)==[(6310,'hero-avian')]
        # Capacity counts physical cards, not the number of Lua files.
        (folder/'effect.lua').unlink()
        for i in range(8): write(folder/'effects'/f'effect-{i}.lua')
        for i in range(23):
            other=card(root,f'card-{i}',6400+i)
            for j in range(8):write(other/'effects'/f'effect-{j}.lua')
        assert len(stage_cards(root,out,False,True))==24
        other=card(root,'one-too-many',6450);write(other/'effects'/'normal.lua')
        invalid_preserves(root,out)
        shutil.rmtree(other)
        # Package the exact staged bundle, still requiring five default HERO IDs.
        for i,hero in enumerate(package.HEROES[1:]):
            other=card(root,hero,6500+i);write(other/'effect.lua')
        # Remove extra capacity fixtures first, preserving only HERO fixtures.
        for path in (root/'cards').glob('card-*'):shutil.rmtree(path)
        stage_cards(root,out,False,True)
        for name in ('Makefile','Makefile.psp','config/plugin.ini'):write(root/name,'source\n')
        archive=package.package(root)
        with zipfile.ZipFile(archive) as z:
            prefix=str(package.PLUGIN/'cards'/'hero-avian')
            assert z.read(prefix+'/effects/effect-0.lua')==(folder/'effects'/'effect-0.lua').read_bytes()
            assert len([n for n in z.namelist() if n.startswith(prefix+'/effects/')])==8
            assert prefix+'/effect.lua' not in z.namelist()
        # Packaging refuses a malformed staged effects dir rather than ignoring it.
        write(out/'hero-avian'/'effects'/'unexpected.txt')
        try:package.package(root)
        except ValueError:pass
        else:raise AssertionError('Malformed staged bundle packaged')
    print('PASS host-only: multi-effect staging/ZIP, legacy compatibility, byte/name/count bounds, capacity per card, failed publication preserved')


if __name__=='__main__':main()
