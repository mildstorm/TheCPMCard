"""Turn DDAPPLE.PRL (280x192) into DDDHGR.PRL (560x192, double hi-res).

Everything DDAPPLE draws goes through a few small routines: pixel address,
read a byte, write a byte, clear, open and close.  Only those are replaced;
the line, text, marker and fill code of the original is kept.

Screen memory is still reached through the BIOS entries DDAPPLE uses (peek,
poke and call-6502), so the bus is handed over exactly as before.  Needs an
Apple //e with 128K: even byte columns live in auxiliary memory.  80STORE is
on, so PAGE2 picks auxiliary or main memory for $2000-$3FFF.
"""
ORG = 0x100                 # link address of the PRL image

# DDAPPLE routines and variables, link addresses
PEEK, POKE = 0x1A74, 0x1A78     # A <- Apple (HL); Apple (HL) <- A
CLEAR = 0x18E9                  # clear $2000-$3FFF

# New code.  Each line: optional label, bytes, comment.  'NAME' in the bytes
# is an address in the driver (two bytes, relocated).
CODE = '''
PIXADR: C5 D5          ; push bc / push de     BC = x, DE = y (up)
        21 D0 FD       ; ld hl,-560
        09             ; add hl,bc
        30 03          ; jr nc,x ok
        01 2F 02       ; ld bc,559
        7A B7 20 05    ; ld a,d / or a / jr nz,top
        3E BF 93       ; ld a,191 / sub e
        30 01          ; jr nc,y ok
        AF             ; top: xor a
        57             ; ld d,a                D = row from the top
        60 69 06 08    ; ld h,b / ld l,c / ld b,8
        29 7C D6 07    ; div: add hl,hl / ld a,h / sub 7
        38 02 67 2C    ; jr c,$+4 / ld h,a / inc l
        10 F6          ; djnz div              L = x / 7, H = x mod 7
        44 62          ; ld b,h / ld h,d       H = row, L = byte column 0-79
        3E 01 04       ; ld a,1 / inc b
        18 01 87 10 FD ; jr $+3 / add a,a / djnz $-1   A = bit, bit 0 leftmost
        D1 C1 C9       ; pop de / pop bc / ret

ADDR:   D5 5D          ; push de / ld e,l      row H, column L -> address HL
        7C E6 07 07 07 ; ld a,h / and 7 / rlca / rlca
        F6 20 57       ; or 20h / ld d,a
        7C 0F 0F 0F    ; ld a,h / rrca x3
        E6 07 0F 6F    ; and 7 / rrca / ld l,a
        E6 03 82 57    ; and 3 / add a,d / ld d,a
        7D E6 80 6F    ; ld a,l / and 80h / ld l,a
        7C E6 C0       ; ld a,h / and 0C0h
        0F 0F 0F 67    ; rrca x3 / ld h,a
        87 87 84       ; add a,a / add a,a / add a,h   third of the screen * 40
        85 6F          ; add a,l / ld l,a
        7B CB 3F       ; ld a,e / srl a
        62 85 6F       ; ld h,d / add a,l / ld l,a
        CB 43          ; bit 0,e               Z = even column = auxiliary
        D1 C9          ; pop de / ret

PEEKV:  CD ADDR        ; call addr
        C2 PEEK        ; jp nz,peek
        E5 CD AUX E1   ; push hl / call aux / pop hl
        CD PEEK        ; call peek
        F5 CD MAIN F1  ; push af / call main / pop af
        C9             ; ret

POKEV:  F5 CD ADDR     ; push af / call addr
        28 04          ; jr z,aux memory
        F1 C3 POKE     ; pop af / jp poke
        E5 CD AUX E1   ; push hl / call aux / pop hl
        F1 CD POKE     ; pop af / call poke
MAIN:   21 54 C0       ; ld hl,$C054
        C3 POKE        ; jp poke
AUX:    21 55 C0       ; ld hl,$C055
        C3 POKE        ; jp poke

CLEAR2: CD MAIN CD CLEAR   ; both halves of the screen
        CD AUX CD CLEAR
        C3 MAIN

OPEN:   CD POKE        ; call poke             (the $C057 it replaces)
        21 18 C0 CD PEEK 32 STORE80    ; remember 80STORE
        21 1F C0 CD PEEK 32 COL80      ; and 80COL
        21 01 C0 CD POKE               ; 80STORE on
        21 0D C0 CD POKE               ; 80COL on
        21 5E C0 C3 POKE               ; double hi-res on

CLOSE:  CD POKE        ; call poke             (the $C056 it replaces)
        21 5F C0 CD POKE               ; double hi-res off
        3A COL80 B7                    ; ld a,(col80) / or a
        21 0C C0 F4 POKE               ; 80COL off if it was: call p,poke
        3A STORE80 B7
        21 00 C0 F4 POKE               ; 80STORE off if it was
        C9
STORE80: 00
COL80:  00
'''


def assemble(org):
    """-> (code, offsets of the high bytes to relocate, symbols)"""
    names = dict(PEEK=PEEK, POKE=POKE, CLEAR=CLEAR)
    items, at = [], org
    for line in CODE.splitlines():
        for word in line.split(';')[0].split():
            if word.endswith(':'):
                names[word[:-1]] = at
            elif len(word) == 2:
                items.append(int(word, 16))
                at += 1
            else:
                items.append(word)
                at += 2
    code, reloc = bytearray(), []
    for item in items:
        if isinstance(item, int):
            code.append(item)
        else:
            code += names[item].to_bytes(2, 'little')
            reloc.append(len(code) - 1)
    return code, reloc, names


def convert(prl):
    size = prl[1] | prl[2] << 8
    image = bytearray(prl[256:256 + size])
    bitmap = prl[256 + size:256 + size + (size + 7) // 8]
    reloc = {i for i in range(size) if bitmap[i >> 3] >> (7 - (i & 7)) & 1}
    code, more, names = assemble(ORG + size)

    def put(at, old, new):
        i = at - ORG
        assert image[i:i + len(old)] == bytes(old), hex(at)
        image[i:i + len(new)] = bytes(new)

    def call(at, old, name):                # call old -> call name
        put(at, (0xCD, old & 255, old >> 8), (0xCD, names[name] & 255, names[name] >> 8))
        assert at + 2 - ORG in reloc

    word = lambda n: n.to_bytes(2, 'little')
    put(0x1843, word(279), word(559))       # largest x, for the cursor
    put(0x1847, word(279), word(559))       # largest x, reported to GSX
    put(0x184D, word(771), word(386))       # pixel width in microns
    put(0x1972, (0x21, 0x18, 0x01), (0xC3, names['PIXADR'] & 255, names['PIXADR'] >> 8))
    reloc.add(0x1974 - ORG)
    for at in (0x17A9, 0x193D, 0x1954):
        call(at, PEEK, 'PEEKV')
    for at in (0x17EA, 0x195E):
        call(at, POKE, 'POKEV')
    for at in (0x1515, 0x15D8):
        call(at, CLEAR, 'CLEAR2')
    call(0x1512, POKE, 'OPEN')
    call(0x15A6, POKE, 'CLOSE')

    reloc |= {size + i for i in more}
    image += code
    size = len(image)
    bits = bytearray((size + 7) // 8)
    for i in reloc:
        bits[i >> 3] |= 0x80 >> (i & 7)
    header = bytearray(prl[:256])
    header[1:3] = word(size)
    out = header + image + bits
    return bytes(out + bytes(-len(out) % 128))
