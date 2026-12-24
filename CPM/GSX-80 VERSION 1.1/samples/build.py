#!/usr/bin/env python3
"""Build GSXROSE, GSXCHART and GSXDRAW and add them to a copy of GSX80D1.DSK.

    python build.py [output.dsk]        (default: ../GSX80D1-ROSE.DSK)

Each .COM is the 380h-byte GSX loader that GENGRAF put in front of ALSDEMO.COM,
followed by a small Z80 player and the picture as a list of GSX calls.
Needs only the Python standard library.
"""
import os, struct, sys
import pictures

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', 'GSX80D1.DSK')
OUTPUT = os.path.join(HERE, '..', 'GSX80D1-ROSE.DSK')
H = 192


def words(*v):
    return b''.join(struct.pack('<H', int(x) & 0xffff) for x in v)


# ---- Apple CP/M disk: 3 system tracks, 1K blocks, directory in blocks 0-2
SKEW = [0, 6, 12, 3, 9, 15, 14, 5, 11, 2, 8, 7, 13, 4, 10, 1]
DIR_BLOCKS, BLOCKS = 3, 128


class Disk:
    def __init__(self, path):
        with open(path, 'rb') as f:
            self.d = bytearray(f.read())
        self.dir = [self.block(b) for b in range(DIR_BLOCKS)]

    def _sectors(self, blk):
        for n in range(blk * 4, blk * 4 + 4):
            yield ((3 + n // 16) * 16 + SKEW[n % 16]) * 256

    def block(self, blk):
        return bytearray(b''.join(self.d[o:o + 256] for o in self._sectors(blk)))

    def put(self, blk, data):
        for k, o in enumerate(self._sectors(blk)):
            self.d[o:o + 256] = data[k * 256:k * 256 + 256]

    def entries(self):
        return [(b, i) for b in range(DIR_BLOCKS) for i in range(0, 1024, 32)]

    def read(self, name):
        parts = {}
        for b, i in self.entries():
            e = self.dir[b][i:i + 32]
            if e[0] == 0 and bytes(c & 127 for c in e[1:12]) == name:
                parts[e[12]] = b''.join(self.block(q) for q in e[16:] if q)[:e[15] * 128]
        return b''.join(parts[k] for k in sorted(parts))

    def add(self, name, data):
        used = {q for b, i in self.entries() if self.dir[b][i] < 16
                for q in self.dir[b][i + 16:i + 32]}
        used.update(range(DIR_BLOCKS))
        data += b'\x1a' * (-len(data) % 128)
        count = -(-len(data) // 1024)
        blocks = [b for b in range(BLOCKS) if b not in used][:count]
        if len(blocks) < count:
            raise SystemExit('disk full')
        for k, b in enumerate(blocks):
            self.put(b, data[k * 1024:k * 1024 + 1024].ljust(1024, b'\x1a'))
        for x in range(0, count, 16):       # one directory entry per 16K
            b, i = next((b, i) for b, i in self.entries() if self.dir[b][i] == 0xe5)
            records = min(128, (len(data) - x * 1024) // 128)
            self.dir[b][i:i + 32] = (b'\0' + name + bytes([x // 16, 0, 0, records])
                                     + bytes(blocks[x:x + 16]).ljust(16, b'\0'))
            self.put(b, self.dir[b])


# ---- Picture list: GSX calls [op][points][ints][points...][ints...], plus
#      FE/FD [n] n*(x,y) = polyline in pixels (FD: x offset by W-256), FF = wait for Return, 0 = end
def use(k):
    """k = 1: 280x192 (DDAPPLE), k = 2: 560x192 (DDDHGR)"""
    global W, X
    pictures.K, W = k, 280 * k
    X = [(x + .5) * 32768 / W for x in range(W)]        # pixel -> GSX coordinate


use(1)
Y = [(H - 1 - y + .5) * 32768 / H for y in range(H)]


def call(op, pts=(), ints=()):
    return bytes([op, len(pts), len(ints)]) + words(*[c for p in pts for c in p]) + words(*ints)


def lines(pic):
    out = b''
    for line in pic.p:
        if isinstance(line, tuple):                     # text, bottom left corner
            x, y, text = line
            out += call(8, [(X[x], Y[y])], text.encode())
            continue
        xs = [x for x, _ in line]
        if max(xs) < 256:
            out += bytes([0xfe, len(line)] + [v for p in line for v in p])
        elif min(xs) >= W - 256:
            out += bytes([0xfd, len(line)] + [v for x, y in line for v in (x - W + 256, y)])
        else:
            out += call(6, [(X[x], Y[y]) for x, y in line])
    return out


def play_list(*pages):
    out = call(1, (), [1] * 10)                         # open workstation 1 (CRT)
    for page in pages:                                  # clear, draw, wait for Return
        out += call(3) + (b''.join(call(*c) for c in page) if isinstance(page, list) else lines(page)) + b'\xff'
    return out + call(2) + b'\0'                        # close workstation, end


# ---- Z80 player, ORG 100h.  (name, offset) is a 16-bit address.
def player(data):
    code = [
        0x31, ('stack', 0),             # LD   SP,stack
        0x21, ('list', 0),              # LD   HL,list
        'next',
        0x7e, 0xb7,                     # LD   A,(HL) / OR A
        0xca, 0, 0,                     # JP   Z,0            ; end: warm boot
        0xfe, 0xff, 0xca, ('wait', 0),  # CP   0FFh / JP Z,wait
        0x11, ('xtab', 0),              # LD   DE,xtab
        0xfe, 0xfe, 0xca, ('line', 0),  # CP   0FEh / JP Z,line
        0x11, ('xtab', 2 * (W - 256)),  # LD   DE,xtab+(W-256)*2
        0xfe, 0xfd, 0xca, ('line', 0),  # CP   0FDh / JP Z,line
        0x32, ('contrl', 0),            # LD   (contrl),A     ; opcode
        0x23, 0x7e,                     # INC  HL / LD A,(HL)
        0x32, ('contrl', 2),            # LD   (contrl+2),A   ; points
        0x23, 0x46, 0x23,               # INC  HL / LD B,(HL) / INC HL
        0x78, 0x32, ('contrl', 6),      # LD   A,B / LD (contrl+6),A ; integers
        0xc5,                           # PUSH BC
        0x3a, ('contrl', 2),            # LD   A,(contrl+2)
        0x87, 0x87,                     # ADD  A,A / ADD A,A  ; 4 bytes a point
        0x11, ('ptsin', 0),             # LD   DE,ptsin
        0xcd, ('copy', 0),              # CALL copy
        0xf1, 0x87,                     # POP  AF / ADD A,A   ; 2 bytes an integer
        0x11, ('intin', 0),             # LD   DE,intin
        0xcd, ('copy', 0),              # CALL copy
        'gsx',
        0xe5, 0x11, ('pb', 0),          # PUSH HL / LD DE,pb
        0x0e, 0x73, 0xcd, 5, 0,         # LD   C,115 / CALL 5 ; GSX
        0xe1, 0xc3, ('next', 0),        # POP  HL / JP next
        'copy',                         # A bytes, HL -> DE
        0xb7, 0xc8,                     # OR   A / RET Z
        0x4f, 0x06, 0,                  # LD   C,A / LD B,0
        0xed, 0xb0, 0xc9,               # LDIR / RET
        'wait',
        0x23, 0xe5, 0x11, ('conbuf', 0),  # INC HL / PUSH HL / LD DE,conbuf
        0x0e, 10, 0xcd, 5, 0,           # LD   C,10 / CALL 5  ; read console buffer
        0xe1, 0xc3, ('next', 0),        # POP  HL / JP next
        'line',                         # polyline in pixels, DE = x table
        0xed, 0x53, ('xbase', 0),       # LD   (xbase),DE
        0x23, 0x46, 0x23,               # INC  HL / LD B,(HL) / INC HL
        0x3e, 6, 0x32, ('contrl', 0),   # LD   A,6 / LD (contrl),A
        0x78, 0x32, ('contrl', 2),      # LD   A,B / LD (contrl+2),A
        0xaf, 0x32, ('contrl', 6),      # XOR  A / LD (contrl+6),A
        0x11, ('ptsin', 0),             # LD   DE,ptsin
        'point',
        0xc5,                           # PUSH BC
        0xed, 0x4b, ('xbase', 0),       # LD   BC,(xbase)
        0xcd, ('look', 0),              # CALL look
        0x01, ('ytab', 0),              # LD   BC,ytab
        0xcd, ('look', 0),              # CALL look
        0xc1, 0x05, 0xc2, ('point', 0),  # POP BC / DEC B / JP NZ,point
        0xc3, ('gsx', 0),               # JP   gsx
        'look',                         # word at BC+2*(HL+) -> (DE+)
        0x7e, 0x23, 0xe5,               # LD   A,(HL) / INC HL / PUSH HL
        0x6f, 0x26, 0, 0x29, 0x09,      # LD   L,A / LD H,0 / ADD HL,HL / ADD HL,BC
        0xed, 0xa0, 0xed, 0xa0,         # LDI / LDI
        0xe1, 0xc9,                     # POP  HL / RET
        'xbase', bytes(2),
        'pb', ('contrl', 0), ('intin', 0), ('ptsin', 0), ('intout', 0), ('ptsout', 0),
        'conbuf', bytes([1, 0, 0, 0, 0, 0]),
        'contrl', bytes(20), 'intin', bytes(180), 'ptsin', bytes(260),
        'intout', bytes(100), 'ptsout', bytes(200),
        bytes(128), 'stack',
        'xtab', words(*X), 'ytab', words(*Y),
        'list', data]
    labels = {}
    for _ in range(2):                  # pass 1 collects labels, pass 2 uses them
        out = bytearray()
        for c in code:
            if isinstance(c, str):
                labels[c] = 0x100 + len(out)
            elif isinstance(c, tuple):
                out += words(labels.get(c[0], 0) + c[1])
            else:
                out += c if isinstance(c, bytes) else bytes([c])
    return bytes(out)


def add_programs(disk):
    loader = disk.read(b'ALSDEMO COM')[:0x380]
    for name, pages in ((b'GSXROSE COM', (pictures.rose(), pictures.lissa(), pictures.strings(),
                                          pictures.axes(), pictures.bars())),
                        (b'GSXCHARTCOM', (pictures.chart(),)), (b'GSXDRAW COM', (pictures.draw(),))):
        com = loader + player(play_list(*pages))
        disk.add(name, com)
        print(name.decode(), len(com), 'bytes')


def main():
    output = sys.argv[1] if len(sys.argv) > 1 else OUTPUT
    disk = Disk(SOURCE)
    add_programs(disk)
    with open(output, 'wb') as f:
        f.write(disk.d)


if __name__ == '__main__':
    main()
