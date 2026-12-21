#!/usr/bin/env python3
"""Audit result export NIDs and direct references across the local EU PRXs."""
from hashlib import sha256
from pathlib import Path
from struct import iter_unpack, unpack, unpack_from

from elftools.elf.elffile import ELFFile


ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / 'originals/gmodule'
LIBRARY = 'libduel_eng'
EU_SHA256 = "6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91"
EXPORTS = {
    0x52FB6BAD: 0xF6F80,
    0xDE18996F: 0xF6F8C,
    0x0563BCF7: 0xF6F98,
    0xD80437E0: 0xF6FA4,
    0xF109A0CE: 0x483C4,
    0x9A4F9E12: 0x47A1C,
}
EXPECTED = {
    'libduel_draw.prx': (0x65BA8, 0x65BB0, 0x65BB8, 0x65BC0, 0x65CD0, 0x65CE0),
    'libduel_mgr.prx': (0x14244, 0x1424C, 0x14254, 0x1425C, 0x1436C, 0x1437C),
    'libtutorial.prx': (0x9BFC, 0x9C04, 0x9C0C, 0x9C14, 0x9D24, 0x9D34),
}
CALLS = {
    ('libduel_mgr.prx', 0x483C4): (0xB8C, 0xBF0),
    ('libduel_mgr.prx', 0x47A1C): (0x1EC0, 0x1ED4, 0x1FE8, 0x1FFC),
    ('libtutorial.prx', 0xF6F8C): (0x4B38,),
    ('libtutorial.prx', 0xF6FA4): (0x4B28, 0x4B74, 0x5490),
}


def mapped(elf, address, size):
    for section in elf.iter_sections():
        offset = address - section['sh_addr']
        if (section['sh_flags'] & 2 and section['sh_type'] != 'SHT_NOBITS'
                and 0 <= offset and offset + size <= section['sh_size']):
            return section.data()[offset:offset + size]
    raise AssertionError(f'Unmapped PSP address {address:#x}')


def words(elf, address, count):
    return unpack(f'<{count}I', mapped(elf, address, 4 * count))


def descriptors(elf, section_name, size):
    section = elf.get_section_by_name(section_name)
    if section is None:
        return
    data = section.data()
    for offset in range(0, len(data), size):
        assert offset + size <= len(data)
        yield unpack_from(f'<{size // 4}I', data, offset)


def target_library(elf, address):
    return address != 0 and mapped(elf, address, len(LIBRARY) + 1) == b'libduel_eng\0'


def scan_exports(path):
    assert sha256(path.read_bytes()).hexdigest() == EU_SHA256
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        for lib, _, meta, table in descriptors(elf, '.lib.ent', 16):
            assert meta & 0xFF == 4
            if target_library(elf, lib):
                count = (meta >> 16) + ((meta >> 8) & 0xFF)
                index = dict(zip(words(elf, table, count), words(elf, table + 4 * count, count)))
                assert all(index.get(nid) == target for nid, target in EXPORTS.items())
                return
    raise AssertionError(f'{LIBRARY} export descriptor missing')


def scan_imports(path):
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        imports = {}
        section = elf.get_section_by_name('.lib.stub')
        data = section.data() if section is not None else b''
        offset = 0
        while offset < len(data):
            lib, _, meta, table, stubs = unpack_from('<5I', data, offset)
            size = 4 * (meta & 0xFF)
            assert size >= 20 and offset + size <= len(data), path.name
            offset += size
            if target_library(elf, lib):
                imports.update((nid, stubs + 8 * i)
                               for i, nid in enumerate(words(elf, table, meta >> 16))
                               if nid in EXPORTS)
        if path.name not in EXPECTED:
            assert not imports, path.name
            return
        assert tuple(imports[nid] for nid in EXPORTS) == EXPECTED[path.name]
        text = elf.get_section_by_name('.text')
        instructions = tuple(word for word, in iter_unpack('<I', text.data()))
        relocations = dict(iter_unpack('<II', elf.get_section_by_name('.rel.text').data()))
        for nid, stub in imports.items():
            direct = tuple(text['sh_addr'] + 4 * i for i, word in enumerate(instructions)
                           if word in (0x08000000 | (stub >> 2), 0x0C000000 | (stub >> 2)))
            assert direct == CALLS.get((path.name, EXPORTS[nid]), ())
            assert all(relocations[pc] & 0xFF == 4 for pc in direct)
            if EXPORTS[nid] in (0xF6F80, 0xF6F98):
                for name in ('.data', '.rodata'):
                    data_section = elf.get_section_by_name(name)
                    if data_section is not None:
                        data = data_section.data()
                        assert all(word != stub for word, in iter_unpack('<I', data[:len(data) & ~3]))


def main():
    scan_exports(MODULES / 'libduel_eng.prx')
    modules = sorted((ROOT / 'originals').rglob('*.prx'))
    assert EXPECTED.keys() <= {path.name for path in modules}
    for path in modules:
        scan_imports(path)
    print(f'PASS duel result linkage: six NIDs, three importing PRXs, {len(modules)} modules scanned')


if __name__ == '__main__':
    main()
