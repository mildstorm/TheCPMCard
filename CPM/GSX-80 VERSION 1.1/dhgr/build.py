#!/usr/bin/env python3
"""Build GSX80D1-DHGR.DSK: GSX80D1.DSK with a 560x192 screen driver and samples.

    python build.py [output.dsk]        (default: ../GSX80D1-DHGR.DSK)

DDDHGR.PRL is made from the DDAPPLE.PRL on the disk (see driver.py) and
ASSIGN.SYS is changed to use it as device 1.  GSXROSE, GSXCHART and GSXDRAW are
the programs of ../samples drawn on the 560-dot grid.  DDFXLR7.PRL, a printer driver
ASSIGN.SYS does not use, is left out to make room; it is still on GSX80D1.DSK.
Needs only the Python standard library.
"""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
import driver


def load_samples():
    # its file is called build.py too, so load it by path
    folder = os.path.join(HERE, '..', 'samples')
    sys.path.append(folder)             # for its 'import pictures'
    spec = importlib.util.spec_from_file_location('samples_build', os.path.join(folder, 'build.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


samples = load_samples()
Disk = samples.Disk

SOURCE = os.path.join(HERE, '..', 'GSX80D1.DSK')
OUTPUT = os.path.join(HERE, '..', 'GSX80D1-DHGR.DSK')


def remove(disk, name):
    found = False
    for b, i in disk.entries():
        e = disk.dir[b][i:i + 32]
        if e[0] == 0 and bytes(c & 127 for c in e[1:12]) == name:
            disk.dir[b][i] = 0xe5
            disk.put(b, disk.dir[b])
            found = True
    assert found, name


def main():
    disk = Disk(SOURCE)
    prl = driver.convert(disk.read(b'DDAPPLE PRL'))
    assign = disk.read(b'ASSIGN  SYS')
    assert assign.count(b'DDAPPLE') == 1
    remove(disk, b'DDFXLR7 PRL')
    remove(disk, b'ASSIGN  SYS')
    disk.add(b'ASSIGN  SYS', assign.replace(b'DDAPPLE', b'DDDHGR'))
    disk.add(b'DDDHGR  PRL', prl)
    print('DDDHGR.PRL', len(prl), 'bytes')
    samples.use(2)
    samples.add_programs(disk)
    with open(sys.argv[1] if len(sys.argv) > 1 else OUTPUT, 'wb') as f:
        f.write(disk.d)


if __name__ == '__main__':
    main()
