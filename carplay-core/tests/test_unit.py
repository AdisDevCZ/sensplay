#!/usr/bin/env python3
"""Runs CarPlayExample.exe, the very file for the unit, in an ARM emulator. Or that of your app, if it has the example's shell.cpp and
the same names for what goes between that and the page: APP_PKG=path/to/MyApp/build/pkg

  python build.py && python build.py --fake30 && python tests/test_unit.py [story] [-v] [--shard 2/6]        needs: pip install "unicorn>=2"

Windows CE, Qt, OpenGL ES and the decoder are stand-ins, from SensusAuto's tests/emulate.py (GPL 2.0). The unit's CarPlay program, its menu,
its player and the iPhone are stand-ins too, made after what the programs of an IHU 3.2 do; in the stories with _30, those of a 3.0, where a stand-in
takes the place of core/graph30.c as well (test_graph30.py is for that). So this shows that the program does what it
should with them, not that the unit behaves like them. Time is made up."""
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

STORIES = ["show", "small", "menu", "jam", "silent", "nothing", "gone", "stale", "other", "closed", "refused", "back", "busy", "leave", "own", "faster", "clock", "swipes", "broken", "early", "again", "tile", "smalltile", "rival", "connecting", "wrongplaces", "show_new", "menu_new", "leave_new", "tile_new", "other_new", "connecting_new", "wrongplaces_new",
           "map", "mapchip", "mapchipfar", "mapchipfarbad", "mapchipfarkept", "mapchipfarslow", "mapadapter", "mapkeys", "mapslow", "mapother", "map_new", "mapdown", "mapdownkept", "mapfuse", "mapfuseshort", "mapfusedipo", "maptries", "mapback", "mapwrong", "mapdeaf", "songstripfar", "maphold", "mapstep", "mapbusy", "dialhold", "diallook", "diallookkept", "dialold", "dialsong", "dialfirst", "language", "languageunit", "languagenone", "mapfarslow", "mapfarslowkept", "mapfarfew", "maptaken", "share", "shareknown", "shareother", "sharedown", "sharetwice", "early4", "direct", "directother", "directfew", "directstart", "sorting", "reverse", "reverse_call", "reverse_dark", "reverse_short", "reverse_end", "reverse_new", "lateword", "replug", "nextphone", "sametime", "lateend", "lastcall", "swapped", "secondchance", "fullline", "oldtouches", "camerareplug", "camerareplugsoon", "camerareplugafter", "camerareplugmoment", "stopcopy", "mapthreads", "twice", "twice_word", "queuelock"]
STORIES += [s + unit for s in ("freedgone", "pinch", "pinchpulled", "pinchuntied", "pinchlate", "pinchother", "together", "otherleft") for unit in ("", "_new", "_30")]
STORIES += ["freed", "freed_30", "manytimes", "badhandle", "badstate", "badidle", "badbuffers"]
STORIES += ["unasked", "unaskedfirst", "unaskedquick", "unaskedtile", "unaskedopen", "unaskedlate", "unaskedbusy", "unaskedleft", "unaskedagain", "unaskedthere", "unaskedaway", "unaskedown", "unaskedshut", "unaskedshutold", "unaskedshutown", "unaskedloan", "unaskedmore", "unaskedend", "unaskedendlarge", "waitsasked", "waitsleft", "adapterfirst", "cableonly", "leftcall", "leftcallnot", "leftcall_30", "leftcallnot_30", "mapsockets", "camerathen", "camerathensame", "maproomkept", "maproomother", "maproomotherdipo", "mapcallconnect", "mapsession", "burst", "fewslots", "mapburst"]
STORIES += ["ringearly", "ringhalf", "ringhalflater", "mapsame"]
STORIES += ["shareoff", "shareoffsame", "shareoffnone", "mapoff", "mapchipbad", "mapchipbuffers", "mapchipstops"]
STORIES += ["ghost", "ghost_new", "ghost_30"]
STORIES += ["song", "songnext", "songheld", "songmoved", "songnone", "songfalse", "songtwo", "songnocode", "songwrong", "songthe", "songstrip", "songdial", "songdump", "songdumpless", "libdump", "libdumpnone", "devpart", "devpartkept", "theme", "themekept", "themebad", "dialswap", "dialswapold", "rangeline", "rangelinekept", "menuicon", "menuiconfill", "menuiconkept", "artdump", "artdumpnone", "maplow", "dialface", "dialfacekept", "dialfacebad", "mapfar", "mapfarkept", "mapfarthrough", "mapfar30_30", "mapshows", "mapshowslater", "mapshown", "sizekept", "sizekeptnext", "sizekept30_30", "wheel", "wheelless", "songwordless", "bootswitch", "bootnot", "bootbad", "songother_new"]
STORIES += ["starterprobe", "starterprobeless", "starteroff", "starterfirst", "starterdead", "starterbad", "starterbadwell", "starterbadfour", "starterstick", "startersticklate", "startercamera", "startercall", "starternodipo", "starterother_new", "starterhand", "starteropen", "starterupdate", "boothidden", "boothiddenoff", "starterhidden", "logstickstart", "cablelaunch", "adapterforgot"]      # V60 0.6
STORIES += ["owncar", "owncarkept", "owncarcrash", "owncarlost", "carvalues", "carkept", "carother", "carboth", "carodd", "carmissing", "carleft", "carhang", "carhanglater", "carhangdll", "carhangphone", "logstick", "logstickfull", "logstickcrash", "logstickphone", "hole", "dock", "dockstill", "dockless", "dockmixless", "firststart", "firstbad", "maphome", "homequick", "homequick_new", "camerahold", "camerastays", "camerablips", "otherservice", "parkwindows", "dial", "dialguide", "dialoff", "dialalone", "openapp", "secondword", "crash", "crash_30", "ringlater", "mapend", "mapcamera", "mapcamerakey", "mapsilent", "mapreturn", "cameramap", "camerapages", "unitends", "unitendscovered", "unitendstile", "unitendscamera"]
STORIES += [s + "_30" for s in ("older", "map", "mapthreads", "mapother", "mapdown", "maptries", "mapback", "mapwrong", "mapdeaf", "mapslow", "maptaken", "mapover", "mapforced", "mapnospare", "mapneeds", "mapdriver", "plane", "small", "menu", "jam", "playerless", "lateend", "silent", "nothing", "gone", "stale", "other", "wrongplaces", "closed", "refused", "back", "busy", "leave", "own", "faster", "clock", "swipes", "broken", "early", "again",
                                "rival", "connecting", "swapped", "secondchance", "nextphone", "away", "strange", "handed", "nolist", "toolate", "slow", "race", "race2", "covered", "coveredlong", "camerareplug", "camerareplugsoon", "camerareplugafter", "camerareplughome", "camerareplugend", "camerareplugcall", "camerareplugmoment", "camerastream", "camerarace", "cameratwice", "camerafirst", "reverse", "reverse_call", "reverse_short", "reverse_end", "reverse_late", "reverse_twice", "reverse_left", "reverse_cross", "reverse_pending", "owner2", "reverse_gap", "reverse_jam", "reverse_popup", "camerahomesees", "camerahome", "camerahomeback", "camerahomecall", "camerahomeend", "camerahomeother", "camerahomeunplug", "saysno", "notjoined", "nokey", "opening", "twice", "notmade", "queuelock",
                                "rejoin", "rejoinpause", "rejoinsilent", "rejoinmutekept", "rejoinagain", "rejoinagain2", "rejoinagain3", "rejoinagain4", "rejoinagain5", "rejoinagain6", "rejoinagain7", "rejoincall", "rejoinlost", "rejoinself", "rejoinpulled", "rejoinend", "rejoinyank", "rejoinlate", "rejoinjam", "rejointired", "rejoinmark", "rejoinmend", "rejoinmend2", "stillfull", "notfull", "beginjam", "beginlost", "crossed", "rejoincamera", "rejoinpending", "rejoincovered", "rejoinring", "rejoinonce", "rejoinoff", "rejoinother", "otherphone", "rejoinendjam",
                                "drawnwell", "drawncut", "drawnturn", "drawnpile", "drawnfails", "drawnslower",
                                "takes", "takescamera", "takescall", "takesmenu", "takesend", "takesnew", "takeslate", "noyes", "noyessoon", "noyeslate", "noyesnever", "noyesafter", "noyescamera", "noyescall", "noyesmenu", "noyesend", "noyescovered", "noyesnew",
                                "adapter", "adaptersoon", "adapterlate", "adapterterms", "adaptertwice", "adapternever", "adapteralways", "adaptercamera", "adaptercall", "adaptercovered", "adaptermenu", "adapterend", "adapterpulled", "adapterhome", "adapterleft", "adapterstop", "adapterstopgo", "adapterslow", "adapternew", "adapterseen")] + ["race", "race2"]
if "--shard" in sys.argv:                                                     # 2/6: only the second sixth of them, for several PCs at once
    i = sys.argv.index("--shard"); at, of = map(int, sys.argv[i + 1].split("/")); del sys.argv[i:i + 2]
    if not 1 <= at <= of: sys.exit("--shard is like 2/6")
    STORIES = STORIES[at - 1::of]
if len(sys.argv) < 2 or sys.argv[1] not in STORIES + ["speed"]:              # speed: for test_speed.py
    with ThreadPoolExecutor(min(len(STORIES), os.cpu_count() or 1)) as pool:       # each story is a program of its own
        done = list(pool.map(lambda s: subprocess.run([sys.executable, __file__, s] + sys.argv[1:], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT), STORIES))
    print("".join(d.stdout for d in done), end="")
    sys.exit("FAILED" if any(d.returncode for d in done) else 0)

from unicorn import Uc, UcError, UC_ARCH_ARM, UC_HOOK_BLOCK, UC_HOOK_CODE, UC_HOOK_MEM_WRITE, UC_MODE_THUMB  # noqa: E402
from unicorn.arm_const import *  # noqa: E402, F403

CASE, VERBOSE = sys.argv[1], "-v" in sys.argv
STORY, NEW, OLD = CASE.removesuffix("_new").removesuffix("_30"), CASE.endswith("_new"), CASE.endswith("_30")      # _new: with the other DiPO.exe of a 3.2 that is known, 0F5D5C05; _30: with a 3.0's
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.abspath(os.environ.get("APP_PKG") or os.path.join(ROOT, "build", "pkg"))      # another app on this core: its build/pkg
if OLD:
    PKG = os.path.join(os.path.dirname(PKG), "fake30", "pkg")
    if not os.path.isdir(PKG): sys.exit("FAILED %s: there is no %s, run build.py --fake30 first" % (CASE, PKG))
UNIT = os.path.join(os.path.dirname(PKG), "test", CASE)
MANIFEST = open(os.path.join(PKG, "ManifestFile.ini"), "rb").read().decode("utf-16")
EXE, APP_ID = re.search(r'ViewProcessName\s*= "([^"]+)"', MANIFEST).group(1), re.search(r"PackageID\s*= (0x\w+)", MANIFEST).group(1)
HOME = "\\HDD3\\Qt\\%s\\" % APP_ID
STARTER = STORY.startswith("starter")                                          # V60 0.6: the small program that the unit starts by itself is the one that runs here
if STARTER: EXE = re.search(r'erviceProcessName1 = "([^"]+)"', MANIFEST).group(1)
STUBS, HEAP, HEAP_SIZE, STACKS, STACK, BACK, SHARED = 0x70000000, 0x20000000, 0x08000000, 0x60000000, 0x100000, 0x700FFF00, 0x58000000
R = [UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3]
NEVER = float("inf")


def real(path): return os.path.join(UNIT, *[p for p in path.split("\\") if p])


def put(path, data=b""):
    os.makedirs(os.path.dirname(real(path)), exist_ok=True)
    open(real(path), "wb").write(data)


shutil.rmtree(UNIT, ignore_errors=True)
shutil.copytree(PKG, real(HOME + "app"))

# ---- the processor and its memory ----
uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
uc.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_A9 if OLD else UC_CPU_ARM_CORTEX_A15)      # a 3.0's refuses sdiv, udiv and vfma
uc.reg_write(UC_ARM_REG_C1_C0_2, uc.reg_read(UC_ARM_REG_C1_C0_2) | (0xF << 20))
uc.reg_write(UC_ARM_REG_FPEXC, 0x40000000)
u32 = lambda a: struct.unpack("<I", uc.mem_read(a, 4))[0]
i32 = lambda a: struct.unpack("<i", uc.mem_read(a, 4))[0]
s32 = lambda v: v - (1 << 32) if v >> 31 else v
w32 = lambda a, *v: uc.mem_write(a, struct.pack("<%dI" % len(v), *[x & 0xFFFFFFFF for x in v]))
wput = lambda a, t: uc.mem_write(a, t.encode("utf-16le", "surrogatepass") + b"\0\0")
for at, n in ((HEAP, HEAP_SIZE), (STUBS, 0x100000), (STACKS, 32 * STACK), (SHARED, 0x100000)): uc.mem_map(at, n)
heap_at, sizes, spare = HEAP, {}, {}


def cstr(a):
    b = b""
    while b"\0" not in b: b += bytes(uc.mem_read(a + len(b), 16))
    return b[:b.index(b"\0")].decode("latin-1")


def wstr(a, n=None):
    out = ""
    while n is None or len(out) < n:
        c = struct.unpack("<H", uc.mem_read(a + 2 * len(out), 2))[0]
        if n is None and not c: break
        out += chr(c)
    return out


def alloc(n):
    global heap_at
    n = max(16, (n + 15) & ~15)
    if spare.get(n): a = spare[n].pop(); uc.mem_write(a, b"\0" * n)
    else:
        a, heap_at = heap_at, heap_at + n + 16
        assert heap_at < HEAP + HEAP_SIZE, "out of memory"
        uc.mem_write(a + n, b"\xA5" * 16)                # a fence behind each block
    sizes[a] = n
    return a


# ---- the program ----
exe = open(os.path.join(PKG, EXE), "rb").read()
pe = struct.unpack_from("<I", exe, 0x3C)[0]
opt = pe + 24
entry, base = struct.unpack_from("<I", exe, opt + 16)[0], struct.unpack_from("<I", exe, opt + 28)[0]
IMAGE = (struct.unpack_from("<I", exe, opt + 56)[0] + 0xFFF) & ~0xFFF; uc.mem_map(base, IMAGE)
for i in range(struct.unpack_from("<H", exe, pe + 6)[0]):
    vs, va, rs, ro = struct.unpack_from("<4I", exe, opt + struct.unpack_from("<H", exe, pe + 20)[0] + 40 * i + 8)
    uc.mem_write(base + va, exe[ro:ro + min(rs, vs)])
names, by_name = [], {}


def stub(name):
    if name not in by_name:
        by_name[name] = STUBS + 4 * len(names)
        uc.mem_write(by_name[name], b"\x70\x47\x00\xbf")      # bx lr
        names.append(name)
    return by_name[name] | 1


o = base + struct.unpack_from("<I", exe, opt + 104)[0]
while u32(o + 12):
    ilt, iat, k = base + (u32(o) or u32(o + 16)), base + u32(o + 16), 0
    while u32(ilt + 4 * k):
        n = cstr(base + u32(ilt + 4 * k) + 2)
        w32(iat + 4 * k, alloc(32) if n.startswith("?staticMetaObject") else stub(n))
        k += 1
    o += 20

# ---- threads: one runs until it waits ----
now, stop, in_call, ended = 1000.0, None, 0, None
threads, current, stacks, born, pending = [], None, list(range(32)), [], []      # born: function, argument, handle


def fresh():
    """V60 0.6. Unicorn 2.1.4 keeps what it has translated of the program, and after a while ran a piece of it that began two bytes late: in ViewShell::onBeat the constant for `beats % 20` was not loaded
    any more (the instruction at b0d96 of 0.3.3 was left out, though nothing had written there and nothing jumps past it), so what the page is told five times a second was not done in the tile and with
    the app closed. A real processor cannot do that. So what was translated is thrown away each time a thread goes on."""
    uc.ctl_remove_cache(base, base + IMAGE)


class Thread:
    def __init__(self, fn, args, name):
        self.name, self.wake, self.on, self.then, self.waits_for, self.handle = name, now, None, None, None, 0
        self.place = stacks.pop(0)
        for r in R: uc.reg_write(r, 0)
        for r, a in zip(R, args): uc.reg_write(r, a & 0xFFFFFFFF)
        sp = STACKS + STACK * (self.place + 1) - 64
        for i, a in enumerate(args[4:]): w32(sp + 4 * i, a)
        uc.reg_write(UC_ARM_REG_SP, sp)
        uc.reg_write(UC_ARM_REG_LR, BACK | 1)
        uc.reg_write(UC_ARM_REG_PC, fn)
        self.ctx, self.pc = uc.context_save(), fn


def run(t, result=None):
    global current, stop
    current, stop = t, None
    work["wakes"] += 1
    uc.context_restore(t.ctx); fresh()
    if result is not None: uc.reg_write(R[0], result & 0xFFFFFFFF)
    try: uc.emu_start(t.pc, BACK)
    except UcError as e:
        print("CRASH in", t.name, e, "pc %x lr %x sp %x" % tuple(uc.reg_read(r) for r in (UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP)))
        raise
    if stop is None:
        t.wake = NEVER
        if t in threads: threads.remove(t)
        stacks.append(t.place); events[t.handle] = True
        return "ended"
    t.pc, t.ctx = uc.reg_read(UC_ARM_REG_LR), uc.context_save()
    if stop != "Wait": t.waits_for = None
    return stop


def pause(why, until_, on=None, then=None):
    global stop
    assert not in_call, "the first thread waits in " + why
    assert not held, "asleep with the unit's lock %s" % held
    stop = why
    current.wake, current.on, current.then = until_, on, then
    uc.emu_stop()


def call(fn, *args):
    """a function of the program on the first thread, which waits in exec()"""
    global in_call, current
    before, current = current, gui
    uc.context_restore(gui.ctx); fresh()
    for r, v in zip(R, args): uc.reg_write(r, v & 0xFFFFFFFF)
    uc.reg_write(UC_ARM_REG_LR, BACK | 1)
    in_call = 1
    uc.emu_start(fn, BACK)
    in_call = 0; current = before
    return uc.reg_read(R[0])


# ---- the stand-ins ----
work = dict.fromkeys(("wakes", "calls", "gl", "written", "uploaded", "looks", "log", "code", "redraws"), 0)      # what the program did, for speed()
files, events, next_handle, locks, last_error, held, soon_done = {}, {}, 100, {}, 0, [], []
abandoned = set()                       # locks that a program of the car's had when it ended
props, links, timers, drawn, updates, tiles = {}, {}, {}, {}, 0, []
texts, filters = set(), []                                                   # V60 0.6: values of the page that are texts; who is told of keys


class Starter:
    """what the unit and its app manager see of the small program"""
    reported, text, asked, comes, answers, code = None, None, [], None, 300, None


class Boot:
    """the small program that the app tries before it lets the unit start it"""
    probes, loads, hangs, code = [], True, False, 43
came, out_at, late, rows = 0, None, [], []                                   # signals on their way to the window's thread; when a picture was decoded; how long each took to be drawn
layout = (0, 0, 0, 0, 0, 0, 0)
running, free_mb = ["nk.exe", "QtArbiter.exe", "DiPO.exe", EXE], 2000
owned = []                                                                   # names that other programs have
SHARED_LOGS = "\\HDD3\\homebrew\\logs\\" + EXE[:-4]                         # ihu/applog.h
MENU = int(os.environ.get("MENU_WORD", "0x1E0000"), 0)   # the first word of the menu's calls: iPlayView (de3eba9) has it that the upper half is the number of the service, and only the lower one that of the function; 0 is what was taken for it before
MAY_WRITE = re.compile(r"^\\SD\\Qt\\(APPICON|OTAICON)(\\%s001\.png)?$|" % APP_ID + re.escape(HOME) + r"data|" + re.escape(HOME) + r"app\\ManifestFile\.ini$|^\\UH\d\\CarPlayV60-zaznam\\(dipo-[0-9a-f]{8}\.(bin|txt)|(dipoclient|obal|sdilena)-[0-9a-f]{8}\.bin)$|^\\UH\d\\CarPlayV60-zaznam(\\(view-\d+\.log|start\.log|restart-\d{14}_R-(HL\.TXT|Exception\.log|Error\.log|SER_MSG\.LOG)))?$|^\\HDD3\\homebrew(\\logs(\\%s(\\view(\.\d)?\.log)?)?)?$" % EXE[:-4], re.I)


class Share:
    """memory that the graphics read too, and what they make of it: each dot of a texture is four bytes of it"""
    AT, STEP, SIZE = 0x94000000, 0x200000, 0x800000
    high, uniform, two_bytes = {}, {}, False
    pieces, images, textures, order, frame, last, seen, rows, failed, asked, beside = {}, {}, {}, "", 0, 0, [], [], [], [], []

    def off(i, rows): return 0xA00 if i >= 2 and STORY in ("shareoff", "shareoffsame", "shareoffnone") else 0      # as in a car: the third and all after it do not begin with a page
    def begins(i): return Share.AT + i * Share.STEP + Share.off(i, 0)
    def make():
        w, h, about = arg(0), arg(1), arg(2); i = next(i for i in range(4) if i not in Share.pieces); assert (w, h) == (192, 1344) or Share.off(i, h) and (w, h) == (192, 1350), (w, h)
        Share.asked.append(h)
        if h > 1344 and STORY == "shareoffnone": return 0
        if h > 1344 and STORY == "shareoffsame": Share.off = lambda i, rows: 0      # the larger one has room elsewhere, and begins with a page
        Share.pieces[i] = h; at = Share.begins(i); uc.mem_write(Share.AT + i * Share.STEP, b"\x5A" * Share.STEP); w32(about, w, h, 0, at, at, 0x41BF7384); return 0x7B000010 + i
    def end(i):
        h, at, whole = Share.pieces.pop(i), Share.begins(i), bytes(uc.mem_read(Share.AT + i * Share.STEP, Share.STEP)); at -= Share.AT + i * Share.STEP
        if whole[:at].strip(b"\x5A") or whole[at + h * 768:].strip(b"\x5A"): Share.beside.append(i)      # written outside of what was given
    def image():
        assert (arg(1), arg(2)) == (0, 0x30B0); w, h, kind, at = struct.unpack("<4I", uc.mem_read(arg(3), 16)); assert w == 192 and not at & 15; Share.high[at] = h; Share.two_bytes = kind != 2; Share.images[at + 1] = at; return at + 1
    def written(at):                                     # not one that is on the screen or was until just now
        if at in Share.images.values() and at in Share.seen[-2:]: Share.failed.append(at)
    def read(w, h):
        """what the program for shared pictures makes of the texture, dot by dot"""
        a = Share.textures[Share.last]; all_ = bytes(uc.mem_read(a, 768 * Share.high[a])); top, end = Share.high[a] * 2 // 3, round(Share.uniform[2][1]); up = end - round(end * Share.uniform[1][1]); assert Share.uniform[3] == (top, Share.high[a]); m = lambda x, y: all_[y * 768 + x]
        swap = STORY == "shareknown"                     # these graphics have red and blue the other way round
        def byte(x, y): i = x & 3; i = i if (Share.order == "rgba") == swap else (2, 1, 0, 3)[i]; return m((x & ~3) + i, y) if STORY != "shareother" and not Share.two_bytes and not (STORY == "directother" and a < Share.AT) else 9
        limit, out = (lambda v: max(0, min(255, round(v)))), bytearray()
        Y = [[byte(x, up + y) for x in range(w)] for y in range(h)]; C = {y: [byte(x, top + y) for x in range(w)] for y in range(max(0, up // 2 - 1), end // 2)}
        def colour(x, y, k):
            px, py = x // 2, (up + y) // 2; qx, qy = max(0, min(w // 2 - 1, px + (1 if x & 1 else -1))), max(0, min(end // 2 - 1, py + (1 if y & 1 else -1)))
            return (9 * C[py][2 * px + k] + 3 * C[py][2 * qx + k] + 3 * C[qy][2 * px + k] + C[qy][2 * qx + k]) / 16 - 128
        for y in reversed(range(h)):
            for x in range(w):
                l, u, v = (Y[y][x] - 16) * 1.1644, colour(x, y, 0), colour(x, y, 1)
                out += bytes((limit(l + 1.596 * v), limit(l - .3918 * u - .813 * v), limit(l + 2.0172 * u), 255))
        return bytes(out)


uc.mem_map(Share.AT, Share.SIZE)


class Held:
    """a thread that loses the processor in the middle of copying out of one of the decoder's buffers, and whether that buffer goes meanwhile"""
    wanted, at, gone = False, 0, False
    def done(): Held.at = 0; return 0


class Decoder:
    opened, inits, deinits, bad = 0, 0, 0, ""
    first = 0                                                                 # how long it takes until it comes to its first picture
    comp, cb, state, ports, buffers, inputs, free_out, given, made, freed, delay, deaf, ready = 0, 0, 1, {}, {0: [], 1: []}, [], [], [], 0, 0, 0, False, 0
    use, open_ = "", 0
    dock = None                                                               # V60: rows 758 to 855 of each picture, see dock_picture()


class Vehicle:
    """V60: the car's own values, as car.c asks for them"""
    live, average, recent, tyres = [0] * 10, 202, 185, [96, 96, 94, 96]
    calls, asked, missing, long, hangs, ended, marked = [], 0, "", 0, "", None, []

    def begin():
        put("\\Windows\\DDI_RGX.dll"); Vehicle.live[3:6] = [0, 0, 0]; Vehicle.live[9] = 90
    def called(n):
        assert "GetInfoExtension" not in n, "the doors are not wanted"; what = "live" if "GetInfo@" in n else "settings"
        assert in_call or current is gui, "asked on another thread"
        if what not in Vehicle.calls: Vehicle.marked.append(os.path.exists(real(HOME + "data\\asking-" + what)))
        Vehicle.calls.append(what); Vehicle.asked = now
        if Vehicle.hangs == what: timers.clear(); uc.emu_stop(); return 0      # the window is stuck from here on
        if what == "live": uc.mem_write(arg(1), struct.pack("<10i", *Vehicle.live) + bytes(range(1, 1 + Vehicle.long)))
        elif "Tire" in n: return 0x55555500 | Vehicle.tyres[arg(1)]      # only the low byte counts
        elif "AvgFuel" in n: return Vehicle.average
        elif "CurrentFuel" in n: return Vehicle.recent
        return 0




def arg(i): return uc.reg_read(R[i]) if i < 4 else u32(uc.reg_read(UC_ARM_REG_SP) + 4 * (i - 4))


def handle(v):
    global next_handle
    next_handle += 4
    files[next_handle] = v
    return next_handle


def changes(path):
    assert MAY_WRITE.match(path), "it writes to " + path
    return real(path)


def find_data(a, d, name):
    p = os.path.join(d, name)
    uc.mem_write(a, b"\0" * 560)
    w32(a, 0x10 if os.path.isdir(p) else 0x80); w32(a + 28, 0, os.stat(p).st_size); w32(a + 20, os.stat(p).st_mtime_ns // 100 & 0xFFFFFFFF, os.stat(p).st_mtime_ns // 100 >> 32)
    wput(a + 40, name)


def omx_state(d, new): d.state = new; pending.append((u32(d.cb), (d.comp, 0, 0, 0, new, 0)))


def on_call(_uc, at, _size, _):
    global updates, last_error, came, out_at, now
    n = names[(at - STUBS) // 4]
    r = 0
    if n not in ("EnterCriticalSection", "LeaveCriticalSection"): work["calls"] += 1
    if n[:2] == "gl": work["gl"] += 1
    if n == "memcpy":
        work["written"] += arg(2)
        if Share.AT <= arg(0) < Share.AT + Share.SIZE: Share.written(arg(0))
    elif n == "glTexSubImage2D": work["uploaded"] += arg(4) * arg(5) * {0x1909: 1, 0x190A: 2}.get(arg(6), 4)
    elif n == "ReadProcessMemory": work["looks"] += 1
    elif n == "WriteFile": work["log"] += arg(2)
    if n.startswith("omx."): dec = Decoder; assert dec.use and dec.comp == arg(0)
    elif n == "OMX_Deinit": assert not Decoder.use; Decoder.deinits += 1
    elif n == "OMX_Init": Decoder.inits += 1
    if n == "EnterCriticalSection":
        o = locks.get(arg(0))
        assert o is None or o[0] is current, "%s waits for a lock that %s holds while it sleeps" % (current.name, o[0].name)
        locks[arg(0)] = (current, (o[1] if o else 0) + 1); return
    if n == "LeaveCriticalSection":
        o = locks[arg(0)]; assert o[0] is current
        locks[arg(0)] = (current, o[1] - 1) if o[1] > 1 else None; return
    if n == "GetTickCount": r = int(now)
    elif n == "LocalAlloc": r = alloc(arg(1))
    elif n == "LocalFree": spare.setdefault(sizes.pop(arg(0)), []).append(arg(0))
    elif n == "memcpy":
        uc.mem_write(arg(0), bytes(uc.mem_read(arg(1), arg(2))))
        if Held.wanted and not in_call and any(u32(b + 8) <= arg(1) < u32(b + 8) + sizes[u32(b + 8)] for b in Decoder.buffers[1]):
            Held.wanted, Held.at = False, arg(1); return pause("memcpy", now + 400, None, Held.done)
        return
    elif n == "Sleep": return pause("Sleep", now + max(1, arg(0)))
    elif n == "CreateEventW":
        r = handle("event " + (wstr(arg(3)) if arg(3) else "")); events[r] = bool(arg(2))
        if arg(3) and wstr(arg(3)) in owned: last_error = 183                  # another program has one of that name
    elif n == "CreateMutexW": r = handle("mutex " + (wstr(arg(2)) if arg(2) else "")); last_error = 183 if arg(2) and wstr(arg(2)) in owned else 0
    elif n == "ReleaseMutex": held.remove(files[arg(0)]); r = 1
    elif n == "EventModify":
        events[arg(0)] = arg(1) == 3; r = 1
        if files[arg(0)] == "event DIPOQUEUEEVENT": events[arg(0)] = False; Car.signal()
        if files[arg(0)] == "event UI_FUNCDB_SERVER_FUNCWAIT_07": Car.signalled = True
        if files[arg(0)] == "event EVHANDLER_EVNAME_7": Car.woken = True
    elif n == "WaitForSingleObject":
        e, ms = arg(0), arg(1)
        if files[e] == "mutex UI_FUNCDB_QUEUE_SYNC_FUNCTION_07" and Car.locked:
            def ours(): held.append(files[e]); return 0
            return pause("Wait", now + ms, lambda: not Car.locked, lambda: 258 if Car.locked else ours())
        if files[e][:5] == "mutex": held.append(files[e]); uc.reg_write(R[0], 0x80 if any(files[e].endswith(n) for n in abandoned) else 0); return      # pause() sees to it that none is held in sleep

        def end():
            if events.get(e): events[e] = False; return 0
            return 258
        current.waits_for = files[e]
        return pause("Wait", NEVER if ms == 0xFFFFFFFF else now + ms, lambda: events.get(e), end)
    elif n in ("GetLocalTime", "GetSystemTime"): uc.mem_write(arg(0), struct.pack("<8H", *local_time))
    elif n in ("GetUserDefaultUILanguage", "GetSystemDefaultLangID"): r = LANGUAGE
    elif n == "GetLastError": r = last_error
    elif n == "SetLastError": last_error = arg(0)
    elif n == "GetDiskFreeSpaceExW": uc.mem_write(arg(1), struct.pack("<Q", free_mb << 20)); r = 1
    elif n == "GetModuleFileNameW": wput(arg(1), HOME + "app\\" + EXE); r = len(HOME) + 4 + len(EXE)
    elif n == "CreateFileMappingW": r = handle(wstr(arg(5))); last_error = 183 if files[r] in Car.shared else 0
    elif n == "MapViewOfFile": r = Car.shared[files[arg(0)]]
    elif n == "UnmapViewOfFile": assert arg(0) in Car.shared.values(); r = 1
    # files
    elif n == "CreateFileW":
        name, w, how = wstr(arg(0)), arg(1) & 0x40000000, arg(4)
        if name == "DTD1:": assert OLD and STORY[:3] == "map"; uc.reg_write(R[0], handle(name)); return
        p = changes(name) if w else real(name)
        try:
            if w and how == 1 and os.path.exists(p): raise FileExistsError      # CREATE_NEW never opens a file that is there
            r = handle(open(p, "rb" if not w else "r+b" if how == 3 or how == 4 and os.path.exists(p) else "w+b"))
        except FileExistsError: r, last_error = 0xFFFFFFFF, 80
        except OSError: r, last_error = 0xFFFFFFFF, 3 if not os.path.isdir(os.path.dirname(p)) else 2
    elif n == "ReadFile": d = files[arg(0)].read(arg(2)); uc.mem_write(arg(1), d); w32(arg(3), len(d)); r = 1
    elif n == "WriteFile":
        text = bytes(uc.mem_read(arg(1), arg(2))); files[arg(0)].write(text); w32(arg(3), arg(2)); r = 1
        if STORY == "rejoinpending" and b"session is to end" in text and not Car.pended:      # the menu says "camera", and DiPO.exe has not come to it yet. It never does if the app's call takes its place
            Car.pended = True; w32(Car.QUEUE + 20, MENU, 0); soon_done.append((now + 60, lambda: Car.said(0) if (u32(Car.QUEUE + 20), u32(Car.QUEUE + 24)) == (MENU, 0) else Car.wiped.append(now)))
        if STORY == "rejoinyank" and b"next session is to begin" in text and Car.get(Car.SESSION) == 2: Car.unplug()
    elif n == "SetFilePointer": files[arg(0)].seek(s32(arg(1)), arg(3)); r = files[arg(0)].tell()
    elif n == "GetFileSize":
        f = files[arg(0)]
        if f.writable(): f.flush()
        r = os.fstat(f.fileno()).st_size
    elif n == "FlushFileBuffers": files[arg(0)].flush(); r = 1
    elif n in ("CloseHandle", "CloseToolhelp32Snapshot", "FindClose"):
        f = files.pop(arg(0), None); r = 1
        if hasattr(f, "close"): f.close()
    elif n in ("DeleteFileW", "MoveFileW", "CreateDirectoryW"):
        p = changes(wstr(arg(0)))
        try: os.remove(p) if n[0] == "D" else os.mkdir(p) if n[0] == "C" else os.rename(p, changes(wstr(arg(1)))); r = 1
        except OSError: pass
        if STORY == "rejoinendjam" and p.endswith("rejoin-try"): return pause("DeleteFileW", now + 60, None, lambda: 1)      # the worker does not get the processor for a while
    elif n == "GetFileAttributesW": p = real(wstr(arg(0))); r = 0xFFFFFFFF if not os.path.exists(p) else 0x10 if os.path.isdir(p) else 0x80
    elif n == "FindFirstFileW":
        d, _, pat = wstr(arg(0)).rpartition("\\")
        d = real(d); pat = pat.rstrip("*").lower()
        got = sorted(f for f in os.listdir(d) if f.lower().startswith(pat)) if os.path.isdir(d) else []
        if got: find_data(arg(1), d, got[0]); r = handle([d, got[1:]])
        else: r = 0xFFFFFFFF
    elif n == "FindNextFileW":
        d, rest = files[arg(0)]
        if rest: find_data(arg(1), d, rest.pop(0)); r = 1
    elif n == "wsprintfW":
        f, k, out, i = wstr(arg(1)), 2, "", 0
        while i < len(f):
            if f[i] != "%": out += f[i]; i += 1; continue
            j = i + 1
            while f[j] in "0123456789": j += 1
            out += wstr(arg(k)) if f[j] == "s" else ("%" + f[i + 1:j + 1]) % arg(k); k += 1; i = j + 1
        wput(arg(0), out); r = len(out)
    # programs and libraries
    elif n == "CreateThread": r = handle("thread"); events[r] = False; born.append((arg(2), arg(3), r)); arg(5) and w32(arg(5), 0x500)
    elif n in ("CeSetThreadPriority", "AddVectoredExceptionHandler"): r = 1; links[n] = arg(1)
    elif n == "LoadLibraryW":
        if Vehicle.hangs == "dll" and wstr(arg(0)) == "QtVictoriaIF.dll": Vehicle.calls.append("dll"); timers.clear(); uc.emu_stop(); return
        r = handle(wstr(arg(0)))
    elif n == "GetProcAddressW": r = 0 if Vehicle.missing and Vehicle.missing in wstr(arg(1)) else stub(wstr(arg(1)))
    elif n == "TerminateProcess": assert arg(0) == 0x42; Vehicle.ended = now; Starter.code = arg(1); return pause("TerminateProcess", NEVER)
    elif n.startswith("??0QCoreApplication@"): Starter.reported = (now, u32(arg(1)))
    elif n == "??0NString@@QAA@PB_W@Z": Starter.text = wstr(arg(1)); r = arg(0)
    elif n.startswith("?RequestActivateQtApplication@IPI_QtArbiter@"):
        assert Car.interface, "asked without the unit's interface: that ends the program in a car"
        Starter.asked.append((now, Starter.text, arg(1)))
        if Starter.comes is not None: soon_done.append((now + Starter.comes, lambda: owned.append("CarPlayV60IsOpen")))
        return pause("RequestActivateQtApplication", now + Starter.answers, None, lambda: 0)
    elif "QVICIFCarSignal@@QBA" in n or n.startswith(("?GetTire", "?GetAvgFuel", "?GetCurrentFuel")): r = Vehicle.called(n)
    elif n == "??_FIPI_ExternalInterface@@QAAXXZ": uc.mem_write(arg(0), b"\1" * 0x600); Car.interface = arg(0)
    elif n == "?GetInstance@IPI_ExternalInterface@@KAPAV1@XZ": r = Car.interface
    elif n == "CreateToolhelp32Snapshot": r = handle([list(enumerate(running)), 0])
    elif n in ("Process32First", "Process32Next"):
        have, i = s = files[arg(0)]
        s[1] += 1
        if i < len(have): a = arg(1); assert u32(a) == 564, u32(a); r = 1; w32(a + 8, 0x100 + have[i][0]); wput(a + 36, have[i][1])
    # the unit's CarPlay program
    elif n == "OpenProcess": assert arg(2) == Car.ID; r = 0 if STORY == "closed" else handle("DiPO.exe"); last_error = 5
    elif n == "ReadProcessMemory":
        a, size = arg(1), arg(3); Car.copied.append(size)
        if arg(0) == 0x42 and n == "ReadProcessMemory":              # the program itself: is that memory there?
            try: uc.mem_write(arg(2), bytes(uc.mem_read(arg(1), arg(3)))); arg(4) and w32(arg(4), arg(3)); r = 1
            except UcError: r = 0
            uc.reg_write(R[0], r); return
        assert files[arg(0)] == "DiPO.exe"
        if Car.lives and Dim.LIB <= a and a + size <= Dim.END:
            try: uc.mem_write(arg(2), bytes(uc.mem_read(a, size))); w32(arg(4), size); r = 1
            except UcError: r = 0                                       # V60: a part of that range where nothing is: it cannot be read, as in the unit
        elif Car.lives and Car.LOW <= a and a + size <= Car.HIGH:
            Car.read_at.append((a, size))
            if Car.pending and a == Car.INPUT + 0x38 and Car.get(a) == 1:       # the menu says "camera", and DiPO.exe has not come to it yet. It never does if the app's call takes its place
                Car.pending = False; w32(Car.QUEUE + 20, MENU, 0); soon_done.append((now + 60, lambda: Car.said(0) if (u32(Car.QUEUE + 20), u32(Car.QUEUE + 24)) == (MENU, 0) else Car.wiped.append(now)))
            uc.mem_write(arg(2), bytes(Car.mem[a:a + size])); w32(arg(4), size); r = 1
    elif n == "WriteProcessMemory":
        a, size = arg(1), arg(3); assert files[arg(0)] == "DiPO.exe"
        if a >= Dim.LIB:
            assert Dim.may_write(a, size), "it writes to %x, %d bytes" % (a, size)
            uc.mem_write(a, bytes(uc.mem_read(arg(2), size))); w32(arg(4), size); uc.reg_write(R[0], 1); return
        assert not OLD or a != Car.INPUT + 0x40, "nobody has read what that place is on a 3.0"
        assert a >= Car.CLIENT or (a, size) in ((Car.STATUS, 4), (Car.ASK_KIND, 4), (Car.ASK, 1), (Car.ASK_NOT, 1)) or OLD and (a, size) in ((Car.KEY, 4), (Car.SESSION, 4)), "it writes to %x, %d bytes" % (a, size)
        assert not any(at <= a < at + 0x400 for at in (Car.STOP, Car.START)), "it writes into the library's code: %x" % a
        if Car.crossing and a == Car.INPUT + 0x38 and Car.get(Car.STATUS) == 1: Car.crossing = 0; w32(Car.QUEUE + 20, MENU, 2); Car.said(2)      # the menu says "media" right after the app has looked
        if a == Car.STATUS and Car.between and u32(arg(2)) != 3: Car.between.pop()()
        if Car.lives and Car.writable: Car.mem[a:a + size] = uc.mem_read(arg(2), size); Car.written.append((a, size)); w32(arg(4), size); r = 1
        if Car.camera_at and Car.camera_at == {(Car.STATUS, 3): "poked", (Car.ASK, 1): "asked"}.get((a, Car.mem[a])): Car.camera_at = None; Car.event(lambda: Car.said(0))
        if Car.crossed and a == Car.KEY and Car.get(a) != Car.BUTTON:       # the menu says something right now: it does not ask for the lock
            Car.crossed = False; w32(Car.QUEUE + 20, MENU, Car.get(Car.STATUS)); w32(Car.QUEUE + 8, 8, 0, 1); Car.woken = Car.signalled = True
            soon_done.append((now + 40, lambda: (w32(Car.QUEUE + 16, 0), setattr(Car, "signalled", True), setattr(Car, "woken", True))))      # it has its answer
    elif n == "?NotifyTouchEvent@IPI_DiPO@@SA?AW4IPI_RESULT@@EPAKK@Z":
        assert Car.interface, "IPILib without its object: the program would end here"
        Car.name_finger(arg(0), u32(arg(1)), arg(2))
    # the driver display and what the map needs
    elif n in Dim.CALLS:
        r = Dim.CALLS[n]()
        if r is None: return
    # the decoder
    elif n == "OMX_FreeHandle": dec = Decoder; assert dec.comp == arg(0); assert not any(dec.buffers.values()); dec.freed += 1; dec.use = ""; spare.setdefault(sizes.pop(dec.comp), []).append(dec.comp)
    elif n == "OMX_GetHandle" and Decoder.bad == "handle": r = 0x80001000
    elif n == "OMX_GetHandle":
        Decoder.opened += 1
        assert cstr(arg(1)) == "OMX.RENESAS.VIDEO.DECODER.H264"
        dec = Decoder; assert not dec.use; dec.use = "used"; dec.ready = now + dec.first
        c = dec.comp = alloc(0x80); dec.cb = arg(3); dec.state = 1; dec.broken_ = False; dec.sorts = 1; dec.kept = None; dec.inputs = []; dec.free_out = []; dec.buffers = {0: [], 1: []}
        dec.ports = {0: [0x60, 0, 0, 0, 4, 2, 0x80000] + [0] * 17, 1: [0x60, 0, 1, 1, 6, 4, 1 << 20] + [0] * 17}
        for off, f in ((0x14, "omx.command"), (0x18, "omx.get"), (0x1C, "omx.set"), (0x38, "omx.allocate"), (0x3C, "omx.free"), (0x40, "omx.empty"), (0x44, "omx.fill")): w32(c + off, stub(f))
        w32(arg(0), c)
    elif n == "omx.command" and dec.broken_: r = 0x8000100A
    elif n == "omx.command" and arg(2) == 2 and dec.state == 3 and dec.bad == "idle": pass      # it takes the command and never gets there
    elif n == "omx.command": omx_state(dec, arg(2)) if arg(2) != 2 or dec.state == 3 else setattr(dec, "want_idle", True)
    elif n in ("omx.get", "omx.set"):
        what, a = arg(1), arg(2)
        if what == 0x01000004: w32(a + 8, 2, 0)
        elif what == 0x02000001:
            p = dec.ports[u32(a + 8)]
            if n == "omx.get": w32(a, *p)
            else:
                if u32(a + 8) == 1 and u32(a + 16) > 6 and STORY in ("share", "shareknown", "directfew"): r = 0x80001005
                else: p[:] = struct.unpack("<24I", uc.mem_read(a, 96))
                if p[2]: p[6] = p[14] * p[15] * 3 // 2
        elif what == 0x7F004000:
            assert u32(a) == 0x10 and u32(a + 8) == 1 and dec.state == 1
            if STORY == "sorting": r = 0x80001019
            elif n == "omx.get": w32(a + 12, 1)
            else: dec.sorts = u32(a + 12)
    elif n == "omx.allocate" and dec.bad == "buffers" and len(dec.buffers[1]) == 3: r = 0x80001000
    elif n == "omx.allocate":
        b = alloc(0x4C); w32(b, 0x4C, 0, alloc(arg(4)), arg(4)); w32(arg(1), b); dec.buffers[arg(2)].append(b)
        if sum(len(x) for x in dec.buffers.values()) == dec.ports[0][4] + dec.ports[1][4]: omx_state(dec, 2)
    elif n == "omx.free": assert dec.state == 1 or dec.broken_ or dec.bad == "idle"; b = arg(2); assert u32(b + 8) not in Share.images.values(), "a buffer goes while the graphics have it"; dec.buffers[arg(1)].remove(b); Held.gone |= u32(b + 8) <= Held.at < u32(b + 8) + sizes[u32(b + 8)]; [spare.setdefault(sizes.pop(x), []).append(x) for x in (u32(b + 8), b)]
    elif n == "omx.fill":
        assert arg(1) not in dec.free_out; dec.free_out.append(arg(1))
        if u32(arg(1) + 8) in Share.seen[-2:]: Share.failed.append(u32(arg(1) + 8))
    elif n == "omx.empty" and (dec.broken_ or dec.bad == "state" and len(dec.given) % 200 == 199):
        r = 0x8000100A
        if not dec.broken_: dec.broken_ = True; pending.append((u32(dec.cb), (dec.comp, 0, 1, 0x8000100A, 0, 0)))
    elif n == "omx.empty": b = arg(1); assert dec.state == 3; dec.inputs.append((bytes(uc.mem_read(u32(b + 8), u32(b + 0x10))), b)); assert u32(b + 0x40) == 0x10
    # Qt
    elif n == "?fromWCharArray@QString@@SA?AV1@PBGH@Z": t = wstr(arg(1), arg(2)); a = alloc(2 * len(t) + 2); wput(a, t); w32(arg(0), a); r = arg(0)
    elif n.startswith("?utf16@"): r = u32(arg(0))
    elif n.startswith("?fromLocalFile"): w32(arg(0), u32(arg(1))); r = arg(0)
    elif n.startswith("?setSource"): props["source"] = wstr(u32(arg(1)))
    elif n == "??0QVariant@@QAA@H@Z": w32(arg(0), arg(1)); texts.discard(arg(0)); r = arg(0)
    elif n == "??0QVariant@@QAA@ABVQString@@@Z": w32(arg(0), u32(arg(1))); texts.add(arg(0)); r = arg(0)
    # V60 0.6: keys, and the small program that the unit is to start by itself
    elif n.startswith("?installEventFilter"): filters.append(arg(1))
    elif n.startswith("?type@QEvent"): r = u32(arg(0))
    elif n.startswith("?key@QKeyEvent"): r = u32(arg(0) + 4)
    elif n.startswith("?isAutoRepeat"): r = u32(arg(0) + 8)
    elif n == "CreateProcessW":
        Boot.probes.append((wstr(arg(0)), wstr(arg(1)))); r = int(Boot.loads)
        if r: h = handle("process"); events[h] = not Boot.hangs; w32(arg(9), h, 0, 0x777, 0)
        last_error = 193
    elif n == "GetExitCodeProcess": w32(arg(1), Boot.code); r = 1
    # the unit's network framework
    elif n.startswith("?GetInstance@QVICIF"): r = 0x7000F100
    elif n.startswith("?setProperty"): props[cstr(arg(1))] = wstr(u32(arg(2))) if arg(2) in texts else i32(arg(2)); r = int(b"property int " + cstr(arg(1)).encode() + b":" in QML or b"property string " + cstr(arg(1)).encode() + b":" in QML)
    elif n.startswith("?rootObject"): r = 0x7000F000
    elif n.startswith("?connect@"): links[cstr(arg(2))[1:]] = (arg(3), cstr(arg(4))[1:], arg(5)); w32(arg(0), 1); r = arg(0)
    elif n.startswith("?startTimer"): timers[len(timers) + 1] = [arg(1), now + arg(1), arg(0)]; r = len(timers)
    elif n.startswith("?killTimer"): timers[arg(1)][1] = NEVER
    elif n.startswith("?timerId"): r = u32(arg(0))
    elif n.startswith("?update@"): updates += 1; work["redraws"] += 1
    elif n.startswith("?activate@"): assert links["came()"][2] == 2, "not queued: it would run on the decoder's thread"; came += 1
    elif n.startswith("?exec@"): return pause("exec", NEVER)
    elif n == "?getWidgetAttribute@QIVIBuiltInSystemUI@@QBA?AUSystemUI_LayoutInfo@@XZ": w32(arg(1), *layout); r = arg(1)
    elif n.startswith("?requestGetStartUp"): w32(arg(1), 0, 0, 0, 0); r = arg(1)
    elif n.startswith("?requestFullScreenView"): full_asked.append(now)
    elif n.startswith("?registerApp"): tiles.append(wstr(u32(arg(1))))
    elif n.startswith("??0"): r = arg(0)
    # OpenGL ES, and memory shared with it
    elif n == "eglCreateImageKHR": r = Share.image()
    elif n == "eglDestroyImageKHR": gone = Share.images.pop(arg(1)); r = 1; Share.seen[-2:] = [0 if x == gone and gone < Share.AT else x for x in Share.seen[-2:]]      # let go: another decoder may have that memory next
    elif n == "glEGLImageTargetTexture2DOES": Share.textures[drawn["bound"]] = Share.images[arg(1)]
    elif n == "glShaderSource": t = cstr(u32(arg(2))); Share.order = t[14:18] if t.startswith("#define BYTES ") else Share.order
    elif n == "glGetUniformLocation": r = {"part": 1, "size": 2, "rows": 3, "hole": 4, "y": 5, "c": 6}[cstr(arg(1))]
    elif n == "glGenFramebuffers": w32(arg(1), 9)
    elif n == "glBindFramebuffer": Share.frame = arg(1) if arg(1) == 9 else 0
    elif n == "glCheckFramebufferStatus": r = 0x8CD5
    elif n == "glReadPixels": assert Share.frame; uc.mem_write(u32(uc.reg_read(UC_ARM_REG_SP) + 8), Share.read(arg(2), arg(3)))
    elif n in ("glGetShaderiv", "glGetProgramiv"): w32(arg(2), 1)
    elif n == "glGetIntegerv": w32(arg(1), *((0, 0, 768, 1024) if arg(0) == 0x0BA2 else (4,) if arg(0) == 0x0CF5 else (7,)))
    elif n in ("glGetString", "eglQueryString"):       # a long list, as real ones are
        t = b" ".join(b"GL_TEST_extension_%d" % i for i in range(60)) + b"\0"; r = alloc(len(t)); uc.mem_write(r, t)
    elif n == "eglGetCurrentDisplay": r = 1
    elif n == "eglGetProcAddress": r = stub(cstr(arg(0))) if "Image" in cstr(arg(0)) else 0
    elif n == "glGetVertexAttribiv": w32(arg(2), 0)
    elif n in ("glCreateShader", "glCreateProgram"): r = 5
    elif n == "glGenTextures": drawn["textures"] = drawn.get("textures", 10) + 1; assert arg(0) == 1; w32(arg(1), drawn["textures"])
    elif n == "glBindTexture": drawn["bound"] = arg(1)
    elif n == "glFinish": drawn["finished"] = drawn.get("finished", 0) + 1
    elif n == "glTexImage2D" and (arg(3), arg(4), arg(6)) == (58, 58, 0x1908): drawn.setdefault("icon_textures", []).append(drawn["bound"])
    elif n == "glTexImage2D": drawn[arg(6)] = (arg(3), arg(4), bytes(uc.mem_read(arg(8), 8)) if arg(8) else b"")
    elif n == "glTexSubImage2D":
        if STORY == "share": now += 4                    # as it is in a car
        drawn.setdefault("into", []).append(drawn["bound"]); arg(6) != 0x1908 and rows.append(bytes(uc.mem_read(arg(8) + 748 * 3, 748)))
    elif n.startswith("?setSamples@"): props["samples"] = arg(1)
    elif n == "glUniform3fv": drawn["hole"] = struct.unpack("<3f", uc.mem_read(arg(2), 12))
    elif n == "glUniform2fv":
        Share.uniform[arg(0)] = struct.unpack("<2f", uc.mem_read(arg(2), 8))
        if arg(0) == 1 and not Share.frame: drawn["part"] = Share.uniform[1]
    elif n == "glViewport": drawn["last"] = tuple(arg(i) for i in range(4))
    elif n == "glVertexAttribPointer": drawn["points"] = arg(5)
    elif n == "glDrawArrays" and Share.frame: Share.last = drawn["bound"]
    elif n == "glBlendFuncSeparate": drawn.setdefault("mixed", []).append(tuple(arg(i) for i in range(4))); drawn["mixed"] = drawn["mixed"][-2:]
    elif n == "glDrawArrays" and drawn["bound"] in drawn.get("icon_textures", ()): drawn["icon"] = drawn["last"]; drawn["icons"] = drawn.get("icons", 0) + 1; drawn["pressed"] = drawn["bound"] == drawn["icon_textures"][1]
    elif n == "glDrawArrays":
        a = Share.textures.get(drawn["bound"])
        if a:
            if a not in Share.seen[-1:]: Share.seen.append(a); rows.append(bytes(uc.mem_read(a + 768 * 3, 748)))
        drawn["shape"] = struct.unpack("<%df" % (2 * arg(2)), uc.mem_read(drawn["points"], 8 * arg(2))); drawn["shared"] = bool(a); drawn["at"] = drawn["last"]; drawn["n"] = drawn.get("n", 0) + 1; drawn["when"] = now; out_at is not None and late.append(now - out_at); out_at = None
    uc.reg_write(R[0], int(r) & 0xFFFFFFFF)


# ---- the unit's CarPlay program DiPO.exe, the menu, the player, and an iPhone ----
def bits(*parts): return "".join(format(v, "0%db" % n) for v, n in parts)
def ue(v): return "0" * (len(bin(v + 1)) - 3) + bin(v + 1)[2:]


def settings(w, h):
    """H.264's settings (SPS, PPS) for this size, as an iPhone made them"""
    mw, mh = (w + 15) // 16, (h + 15) // 16
    b = bits((100, 8), (0, 8), (31, 8)) + ue(0) + ue(1) + ue(0) + ue(0) + "00" + ue(0) + ue(2) + ue(4) + "0" + ue(mw - 1) + ue(mh - 1) + "11" + "1" + ue(0) + ue((mw * 16 - w) // 2) + ue(0) + ue((mh * 16 - h) // 2) + "0" + "1"
    b += "0" * (-len(b) % 8)
    raw = bytes(int(b[i:i + 8], 2) for i in range(0, len(b), 8))
    return [b"\x27" + re.sub(b"\0\0(?=[\0-\3])", b"\0\0\3", raw), b"\x28\xee\x3c\x80"]


QML = open(os.path.join(PKG, "qml", "main.qml"), "rb").read()


class Car:
    SUM, PLACES = (0x08B3C81F if STORY == "older" else 0xD9E75D0D, [0xBBA60, 0xC9150, 0xC9154, 0xC915C, 0xC916C, 0xC9170, 0xC917D, 0xC9180, 0xC91B1]) if OLD else (0x0F5D5C05, [0xC2ACC, 0xD037C, 0xD0380, 0xD0388, 0xD0398, 0xD039C, 0xD03A9, 0xD03AC, 0xD03DD]) if NEW else (0x4971FD1F, [0xC2ADC, 0xD038C, 0xD0390, 0xD0398, 0xD03A8, 0xD03AC, 0xD03B9, 0xD03BC, 0xD03ED])
    STATUS, AT_CLIENT, SESSION, ASK_KIND, AT_SCREEN, AT_INPUT, ASK, ASK_NOT, STREAM = PLACES
    AT_TOLD, AT_SETTINGS, OTHER, RATE = (0x24, 0x34, 4, 60) if OLD else (0x2C, 0x3C, 6, 60)       # OTHER: "something else is on the screen", as the menu says it
    camera_at = None                                                # when the menu says that the camera is on: see camerafirst()
    never, relaxed, IN_LIBRARY, LIBRARY, LISTED_TOLD = False, 0, 0xB810C, 0x220000, 0x206000       # a 3.0: the phone may not take the screen; how often the car has allowed it, unasked by the menu; where its library lists what its iPhones were told
    LOW, HIGH, ID, RING = 0x10000, 0x300000, 0x102, 0x70800
    CLIENT, SCREEN, INPUT, THREAD, LIST, TOLD = 0x200000, 0x201000, 0x202000, 0x203000, 0x204000, 0x205000
    # a 3.0's DipoClient.dll, for rejoin(): where it is loaded, its stop and start, whose session runs. Only the stories of rejoin() have its code
    DLL = LIBRARY - 0x3B644
    KEY, BUTTON, STOP, START, BUSY, CALLS = 0xB8120, DLL + 0x3B480, DLL + 0x3E950, DLL + 0x40254, DLL + 0x5A0D4, 0x207000
    keys, lib, returns, by_itself, stop_ms, notes, at_start, deaf_to_start, crossed = [], [], True, False, 400, [], [], 0, False
    # seen in a car: a phone that had less than needs_ms between two sessions takes part in everything, and never sends a picture. once_more: see begins_again()
    needs_ms, ended, pauses, once_more = 3000, 0, [], []
    pended, wiped, crossing, pending = False, [], 0, False
    PHONE_SAYS, eager, took_at = 0xC9134, [], []                    # a 3.0's: the phone's last word of who has the screen, 1: it has it itself. eager: so many ms after each permission it takes the screen by itself; took_at: when it did, and who was noted as the owner
    UNIT, OURS = (748, 480, 134, 86, 8, 60), (748, 856, 134, 153, 8, RATE)
    read_at = []
    mem, lives, written, says, asked_menu, asked_phone, fingers, sent, lost = bytearray(HIGH), True, [], [], [], [], [], [], 0
    whole = False                                                            # a whole picture is sent next
    copied = []                                                              # how much each read of it was
    writable, listed = STORY != "refused", 0xBF124 if not OLD and not NEW else 0      # listed: what leads into the library of a 3.2
    signalled, woken, locked, waits, todo, busy, slow = False, False, False, False, [], 0, 0
    answers, plays, phone_sends, stream, size, touches = True, True, True, False, None, []
    interface, event_set, player, played = 0, False, "none", 0      # player: "waits" for the ring's event, "reads", "failed", "none"
    shared = {"UI_FUNCDB_SHAREDINFO_MEMORY": SHARED, "UI_FUNCDB_QUEUE_FUNCTION_07": SHARED + 0x8000, "DIPOQUEUEMEM": SHARED + 0x20000}
    LISTED, QUEUE, DATA = SHARED + 4, SHARED + 0x8000, SHARED + 0x20000

    def get(a): return struct.unpack_from("<I", Car.mem, a)[0]
    def put(a, *v): struct.pack_into("<%dI" % len(v), Car.mem, a, *v)

    def begin():
        c, total = Car, 0x811C9DC5
        c.put(0x1E100, *c.PLACES[:-1], 0 if STORY == "wrongplaces" else c.PLACES[-1])                 # its code is zeros here, the places that it uses, and a last word that makes the sum right
        for i in range(0x1A000 // 4 - 1): total = (total ^ c.get(0x1E000 + 4 * i)) * 0x01000193 & 0xFFFFFFFF
        c.put(0x38000 - 4, total ^ (c.SUM * pow(0x01000193, -1, 1 << 32) & 0xFFFFFFFF) if STORY != "other" else 1)
        c.put(Car.STATUS, c.OTHER); c.put(Car.AT_CLIENT, c.CLIENT); c.put(Car.SESSION, 1); c.put(Car.AT_SCREEN, c.SCREEN, c.INPUT); c.mem[Car.ASK_NOT] = 1
        if OLD: c.put(c.IN_LIBRARY, c.LIBRARY); c.put(c.LIBRARY + 0x1E8E8, 0); c.put(c.KEY, c.BUTTON); c.put(0xC9280, c.CALLS); c.put(c.CALLS, c.CALLS + 0x100); c.put(c.CALLS + 0x220, 0x1000, 0x1000)
        c.put(c.LISTED_TOLD + 0x1C, 0)
        if c.listed and not c.get(c.listed): c.put(c.listed, c.LIBRARY + 0x730E8); c.put(c.LIBRARY + 0xA24FC, 0)
        c.put(c.CLIENT + c.AT_TOLD, 0); c.put(c.CLIENT + c.AT_SETTINGS, c.CLIENT + 0x100); c.put(c.CLIENT + 0x160, *c.UNIT); c.put(c.INPUT + 0xC, 10, 424, 748, 480)
        c.locked, c.waits, c.todo = False, False, []; c.hum()
        w32(c.LISTED + 0x80, 9)
        for i in range(9): wput(c.LISTED + 0x88 + 128 * i, "DIPO" if i == 7 else "PROGRAM%d" % i); wput(c.LISTED + 0x1488 + 128 * i, "EVHANDLER_EVNAME_%d" % i); w32(c.LISTED + 0x2888 + 4 * i, c.ID if i == 7 else 0x200 + i)
        w32(c.QUEUE, 0x10410, 0x10400, 12, 12, 0)                   # as the last call left it
        if OLD: w32(c.QUEUE + 20, MENU, c.OTHER)                       # what was said last is what is noted
        w32(c.DATA, 0x11435612, 0x70700, 0x70700, 0, 2)             # so that the first pictures go over its end

    def has_code():
        """its stop and start are zeros here, and a last word that makes the sum right"""
        for at, n, target in ((Car.STOP, 0x32C, 0xE0D2F859), (Car.START, 0x2EC, 0x72482408)):
            total = 0x811C9DC5
            for i in range(n // 4 - 1): total = total * 0x01000193 & 0xFFFFFFFF
            Car.put(at + n - 4, total ^ (target * pow(0x01000193, -1, 1 << 32) & 0xFFFFFFFF))

    def session(state, busy): Car.put(Car.CLIENT + 0x5C, state); Car.put(Car.BUSY, busy)

    def lib_stop():
        """_Stop of DipoClient.dll: at once in state 3; when the phone has let go, DiPO.exe is told (4: disconnectSession), then the session's thread ends"""
        c = Car
        if c.get(c.CLIENT + 0x5C) == 3 or not c.get(c.BUSY): return
        c.put(c.CLIENT + 0x5C, 3)

        def told_4():
            if c.get(c.SESSION) != 1: c.put(c.SESSION, 2)
            c.put(c.SCREEN + 0x1C, 0); c.stop()

        def thread_ends():
            c.session(0, 0); c.ended = now
            if c.by_itself: c.lib_start()
        soon_done.append((now + c.stop_ms, told_4)); soon_done.append((now + c.stop_ms + 60, thread_ends))

    def lib_start():
        """_Start: only if none runs. The phone finds the car again, and DiPO.exe accepts it only in state 2 (completeCarPlayAuth)"""
        c = Car
        assert c.get(c.CLIENT + 0x5C) != 3, "a start in a stop: DiPO.exe's thread waits for up to ten seconds"
        if c.get(c.CLIENT + 0x5C) or c.get(c.BUSY): return
        c.pauses.append(now - c.ended); c.phone_sends = c.by_itself or c.pauses[-1] >= c.needs_ms
        c.at_start.append(c.get(c.TOLD + 0x1C)); c.put(c.CLIENT + 0x5C, 1); soon_done.append((now + 80, lambda: c.session(2, c.CLIENT)))

        def accepted():
            c.notes.append(c.get(c.SESSION))
            if c.returns and c.get(c.SESSION) == 2: c.tell(); c.put(c.SESSION, 3); soon_done.append((now + 900, lambda: c.phone() and c.put(c.SESSION, 4))); soon_done.append((now + 900 + c.word_after, c.first_word)); drops()
        def drops():
            if not c.once_more: return
            after, away = c.once_more.pop(0)
            def drop():
                if not c.phone(): return
                if not away: c.tell(); drops(); return                                                               # only told anew, "never" among it: seen between two words of the app
                c.put(c.SESSION, 2); c.put(c.SCREEN + 0x1C, 0); c.stop(); soon_done.append((now + away, again))
            def again(): c.tell(); c.put(c.SESSION, 4); soon_done.append((now + c.word_after, c.first_word)); drops()
            soon_done.append((now + after, drop))
        def too_late(): c.returns or c.put(c.SESSION, 5)                                                     # _ConnectTimerProc: the iPhone has ten seconds
        soon_done.append((now + 1500, accepted)); soon_done.append((now + 10000, too_late))

    def key(kind, press):
        """notifyKeyEvent: taken only while an iPhone is there, and handed to the library through the pointer"""
        c = Car
        if not c.phone(): return
        to = c.get(c.KEY); c.keys.append((kind, press, to))
        assert to in (c.BUTTON, c.STOP, c.START), "DiPO.exe jumps to %x" % to
        if to == c.START and c.deaf_to_start: c.deaf_to_start -= 1; return                                   # it came to the key too late: the pointer leads to the keys again
        if to != c.BUTTON: c.lib.append("stop" if to == c.STOP else "start"); (c.lib_stop if to == c.STOP else c.lib_start)()

    def connect():
        """the first iPhone is told what the settings say; that is noted down (_SetupAirPlay), and all that follow are told what is noted"""
        c = Car
        c.is_adapter = False; c.tell(); c.session(2, c.CLIENT); c.put(Car.SESSION, 2)
        soon_done.append((now + 300, lambda: c.put(Car.SESSION, 4))); soon_done.append((now + 300 + c.word_after, c.first_word))
    def tell():
        c = Car
        at = c.LIBRARY + 0x1E8E8 if OLD else c.LIBRARY + 0xA24FC if c.listed and c.get(c.listed) == c.LIBRARY + 0x730E8 else 0
        n = at and c.get(at) and c.get(c.LISTED_TOLD + 0x1C)                       # the library adds one for each connection, and uses the first
        if at or not c.get(c.CLIENT + c.AT_TOLD):
            to = c.TOLD + 0x100 * n
            w, h, wm, hm, _, rate = struct.unpack_from("<6I", c.mem, c.CLIENT + 0x160); c.put(to + 0xC, 8, rate, 0, w, h, wm, hm); c.put(c.CLIENT + c.AT_TOLD, to)
            if at: c.put(at, c.LISTED_TOLD); c.put(c.LISTED_TOLD, 0x156); c.put(c.LISTED_TOLD + 0x1C, n + 1, c.LISTED_TOLD + 0x100); c.put(c.LISTED_TOLD + 0x100 + 4 * n, to)
        if OLD: c.never = True; c.put(c.SCREEN + 8, 1, 500, 1000, 500, 0)      # getInitialModeParam: the car has the screen, and the phone may never take it
        c.size = struct.unpack_from("<2I", c.mem, c.TOLD + 0x18)
    word_after = 60
    is_adapter, insists = False, None                                         # insists: an adapter takes the screen again by itself, so long after the car has taken it with the word "other": 0.52 and 0.55 s in the log of a car
    def unasked(first=None, after=120, lasts=200):
        """an adapter for CarPlay without a cable in the iPhone's place, with the times from the logs of a car: it is connecting (2) for 0.9 to 2.8 s and then (3) for 40 to 284 ms, or that is not seen at all, and takes the
        screen by itself 0.12 to 0.6 s after it has connected. first: so long after that it says, as an iPhone does, that the car has it. lasts: how long it is in state 3"""
        c = Car
        c.is_adapter = True; c.tell(); c.session(2, c.CLIENT); c.put(c.SESSION, 2)
        if lasts: soon_done.append((now + 1800, lambda: c.put(c.SESSION, 3)))
        soon_done.append((now + 1800 + lasts, lambda: c.put(c.SESSION, 4)))
        if first is not None: soon_done.append((now + 1800 + lasts + first, c.first_word))
        soon_done.append((now + 1800 + lasts + after, lambda: (c.put(c.INPUT + 0x40, 1), c.phone_takes())))


    once_more_after = None                                                    # it says once more that the car has the screen, so long after it was asked: seen once in a car, within 44 ms

    def first_word():
        """notifyModesChanged: the iPhone tells who has the screen, the car. What is noted otherwise is taken back"""
        c = Car
        if not c.phone(): return
        c.put(c.INPUT + 0x40, 1)
        if OLD: c.put(c.PHONE_SAYS, 2)
        if c.get(c.SCREEN + 0x1C) in (3, 4): c.put(c.SCREEN + 0x1C, 0)
    def unplug(): Car.session(0, 0); OLD and Car.put(Car.CLIENT + Car.AT_TOLD, 0); Car.put(Car.SESSION, 1); Car.put(Car.SCREEN + 0x1C, 0); Car.stop()
    def phone(): return Car.get(Car.SESSION) in (3, 4)
    def knows(): return Car.get(Car.STATUS) == 0 or Car.get(Car.STATUS) == 3 and Car.get(Car.SCREEN + 0x1C) == 1      # a 3.0's DiPO.exe, of the camera: its word, or the app's note while the screen is lent

    def round():
        """DiPO.exe's one thread for calls and events (UI_FunctionDBServer::DoAction, NEventHandler::EventWaitLoop). After a call it waits for the
        caller's second signal, without a limit, and does nothing else"""
        c, q = Car, Car.QUEUE
        if now < c.busy or c.locked or not c.answers: return
        if c.waits:
            if not c.signalled: return
            c.signalled = c.waits = False; c.woken = True
        if not c.woken: return
        if u32(q + 16):
            if OLD and u32(q + 16) == 1 and (u32(q + 8), u32(q + 12), u32(q + 20)) == (12, 0, 2):
                kind, let_go = u32(q + 24), u32(q + 28)
                assert (kind, let_go) == (2, 2), "a key that means something to the phone: %s" % ((kind, let_go),)
                c.todo.append(lambda: c.key(kind, let_go)); w32(q + 8, 0, 0); w32(q + 16, 4); c.locked = True; soon_done.append((now + 2, c.answered)); return
            assert u32(q + 16) == 1 and (u32(q + 8), u32(q + 12), u32(q + 20) & 0xFFFF) == (8, 0, 0), "another function: %s" % [u32(q + 4 * i) for i in range(7)]
            v = u32(q + 24); slow, c.slow = c.slow, 0
            if c.never and v == c.OTHER: c.relaxed += 1
            else: c.says.append(v)
            if c.camera_at == v: c.camera_at = None; c.todo.append(lambda: c.said(0))
            c.todo += [lambda: setattr(c, "busy", now + slow), lambda: c.said(v)]; w32(q + 8, 0, 0); w32(q + 16, 4)
            c.locked = True; soon_done.append((now + 2, c.answered)); return
        c.woken = False
        while c.todo and now >= c.busy: c.todo.pop(0)()
        c.woken = bool(c.todo)

    def hum(): Car.woken = True; soon_done.append((now + 700, Car.hum))      # there is always something else for it
    def answered(): Car.signalled = Car.locked = False; Car.waits = True
    def event(what): Car.todo.append(what); Car.woken = True
    def menu(v): Car.waits = False; w32(Car.QUEUE + 20, MENU, v); Car.event(lambda: Car.said(v))      # the menu's own call, with both signals

    def said(v):
        """notifyApplicationScreenStatus"""
        c, before = Car, Car.get(Car.STATUS)
        if OLD and v > 4: return                                    # "invalid number": it drops it
        if v != before:
            owner, popup = c.get(c.SCREEN + 0x1C), c.get(c.SCREEN + 0x58) == 3 and v == 5
            if popup: pass
            elif OLD and v in (0, 1, 2, 4):                         # FUN_000300b8, with the numbers that D9E75D0D has for each
                lent, what = v < 2, c.get(c.SCREEN + 8)
                if owner == 2 or owner != 3 and owner == int(not lent) and what == 3: c.never = True; c.put(c.SCREEN + 8, 3, 500, 0, 0, 1000 if lent else 500); c.car_takes(int(lent))
                elif owner == 3 or owner == int(not lent) and what == 1: c.never = lent; c.put(c.SCREEN + 8, 1, 500, *((1000, 1000, 0) if lent else (500, 100, 0))); c.car_takes(int(lent))      # not lent: the phone may take it if the user wants it
            elif v in (2, 6):
                c.car_takes(0)
                if v == 6 and c.is_adapter and c.insists is not None: taken = c.taken; soon_done.append((now + c.insists, lambda: taken == c.taken and c.event(c.phone_takes)))
            elif v in (4, 5): c.car_takes(1)
            elif v in (0, 1): c.car_takes(2)
            elif v == 3 and owner in (1, 2) and not OLD: c.put(c.SCREEN + 0x1C, 0); c.phone_takes()      # lent before: given back. The phone answers at once here, so that nobody can be quicker
            elif v == 3 and owner != 3:
                c.mem[Car.ASK] = 1
                if OLD:                                             # it gives the screen up. The phone answers twice: that the car has it, which undoes a note that it is the phone's, and then that it has it itself
                    c.never = False; c.put(c.SCREEN + 8, 2, 0, 0, 0, 0)
                    if owner == 1: c.put(c.SCREEN + 0x1C, 0); soon_done.append((now + 45, lambda: c.get(c.SCREEN + 0x1C) in (2, 3) and c.put(c.SCREEN + 0x1C, 0)))
            if not popup: c.put(c.SCREEN + 0x58, v)
            c.put(Car.STATUS, v)
        if not c.phone(): return
        c.put(c.INPUT + 0x38, int(v == 3))
        if v == 3 and not c.get(c.INPUT + 8): c.put(c.INPUT + 8, c.THREAD); c.mem[c.THREAD + 0xF0:c.THREAD + 0x100] = c.mem[c.INPUT + 0xC:c.INPUT + 0x1C]; c.put(c.THREAD + 0x108, c.LIST, c.LIST, c.LIST + 2000)
        if c.mem[Car.ASK]:
            c.mem[Car.ASK] = 0
            if not c.mem[Car.ASK_NOT] and c.get(Car.ASK_KIND) == 0: c.asked_phone.append(now); taken = c.taken; c.once_more_after is None or soon_done.append((now + c.once_more_after, c.first_word)); soon_done.append((now + 300, lambda: taken == c.taken and c.event(c.phone_takes)))      # unless the car has taken the screen since
        if v != 3 or not c.mem[Car.STREAM]: c.mem[Car.ASK_NOT] = 0

    burst = 0                                                                 # so many pictures come, all of them whole, and then nothing more: see by_adapter()
    fails_later = False                                                       # the unit's player also fails with a large picture in the middle of a stream. NOT seen in a car; the closing of this app has to be safe against it
    begins = 200                                                              # its first picture comes so long after the stream has begun: about 1 s in the logs of a car
    kept, heavy = 0, 1                                                        # an adapter has kept so many pictures, and sends them at once as its stream begins; how much larger than usual they are
    taken, between = 0, []                                                    # between: what the car does just before the app writes its word back
    def car_takes(owner):
        if OLD and not owner and Car.get(Car.SCREEN + 0x1C) in (2, 3) and Car.eager: soon_done.append((now + Car.eager.pop(0), lambda: Car.event(Car.phone_took)))
        if OLD: Car.put(Car.PHONE_SAYS, 2)
        Car.taken += 1; Car.put(Car.SCREEN + 0x1C, owner); Car.stop()

    def phone_took():
        """seen in a car by mazzarin: it may take the screen, and does so by itself. DiPO.exe passes over that while the screen is noted as lent, but the phone sends its picture"""
        c = Car
        if not c.phone() or c.never: return
        c.took_at.append((now, c.get(c.SCREEN + 0x1C))); c.phone_takes(True)      # asked_menu then tells that the car's own page would come

    def phone_takes(by_itself=False):
        """notifyModesChanged: the phone has the screen"""
        c = Car
        if not c.phone(): return
        if c.never:                                                 # seen in a car: the phone says that the car has it
            if c.get(c.SCREEN + 0x1C) in (2, 3): c.put(c.SCREEN + 0x1C, 0); c.put(c.SCREEN + 8, 3, 500, 0, 0, 500)
            return
        if OLD and not by_itself and c.get(c.SCREEN + 0x1C) == 1 and c.get(c.STATUS) != c.OTHER: return      # lent: that is only noted down in the log. If the menu has not said so it is the app's note, and the phone knows nothing of it
        if OLD: c.put(c.PHONE_SAYS, 1)
        if c.get(c.SCREEN + 0x1C) in ((0,) if OLD else (0, 1)): c.asked_menu.append(True); c.put(c.SCREEN + 0x1C, 3)      # the menu would switch to the unit's own CarPlay view
        if not c.phone_sends or c.stream: return
        c.stream, c.mem[Car.STREAM], c.player = True, 1, "waits"
        assert not u32(c.DATA + 20), "the player would end at once: the last one's stop is still set"
        sent = [0]

        def picture():
            if not c.stream: return
            n = sent[0]; sent[0] += 1
            if c.burst and n >= c.burst: return
            whole = not n or c.whole or c.burst; c.whole = False
            units = (settings(*c.size) if whole else []) + [(b"\x25" if whole else b"\x21") + bytes([1 + (len(c.sent) * 7 + i) % 255 for i in range(200)]) * ((n % 7 * 9 + 1 if n else 150) * c.heavy) + b"\7" * (n % 4)]
            wait = c.write(struct.pack("<Q", 0), b"".join(struct.pack(">I", len(u)) + u for u in units))      # each with its length in front
            if not wait: c.sent.append(b"".join(b"\0\0\0\1" + u for u in units))
            soon_done.append((now + (wait or (2 if c.burst else 1.8 if n < c.kept else 1000 / (c.get(c.TOLD + 0x10) or 60))), picture))
        soon_done.append((now + c.begins, picture))

    def stop():
        c = Car
        if c.stream and c.player == "waits": w32(c.DATA + 20, 1); c.signal(); soon_done.append((now + 40, c.stopped))
        c.stream = False; c.mem[Car.STREAM] = 0
    def stopped(): assert Car.player == "none" and not u32(Car.DATA + 20), "the player waits for its end for ever"

    def signal():
        """the ring's event: one of those who wait is woken, the most urgent one, and that is not the player"""
        mine = [t for t in threads if t.waits_for == "event DIPOQUEUEEVENT" and t.on]
        if mine: next(events.__setitem__(e, True) for e, f in files.items() if f == "event DIPOQUEUEEVENT")
        elif Car.player == "waits": Car.player = "reads"; soon_done.append((now + 1, Car.play))
        else: Car.event_set = True

    def play():
        """as DipoSourceFilter.dll reads the ring, and the unit's decoder what it gets"""
        c, h = Car, Car.DATA
        assert not [x for x in held if "DIPOQUEUE" in x]
        if not u32(h + 12):
            if u32(h + 20): w32(h + 20, 0); c.player = "none"; return
            c.player = "waits"
            if c.event_set: c.event_set = False; c.signal()
            return
        if not c.plays: return
        got, two = u32(h + 8), []
        for _ in range(2):
            got %= c.RING; n = u32(h + 24 + got); got += 4
            two.append(bytes(uc.mem_read(h + 24 + (got + i) % c.RING, 1)[0] for i in range(min(n, 40)))); got += n + 3 & ~3
            if got > c.RING: got -= c.RING
            w32(h + 12, u32(h + 12) - 4 - (n + 3 & ~3))
        assert len(two[0]) == 8 and len(two[1]) > 8, "half a pair for the player: %s" % two
        w32(h + 8, got); c.played += 1
        if two[1][4] == 0x27 and two[1][4:4 + len(settings(748, 480)[0])] != settings(748, 480)[0] or c.fails_later and c.stream and c.size[1] > 480: c.player = "failed"; return
        c.play()

    late = 0
    def write(*records):
        """as DipoClient.dll writes the ring"""
        c, h = Car, Car.DATA
        need = sum(4 + (len(r) + 3 & ~3) for r in records)
        assert not [x for x in held if "DIPOQUEUE" in x]
        if c.RING - u32(h + 12) < need: c.lost += 1; return 500
        for r in records:
            at = u32(h + 4)
            if at == c.RING: at = 0
            w32(h + 24 + at, len(r)); at += 4; w32(h + 4, at)
            pad, part = -len(r) % 4, c.RING - at
            w32(h + 12, u32(h + 12) + 4 + len(r) + pad)
            def data(at=at, r=r, part=part): uc.mem_write(h + 24 + at, r[:part]); uc.mem_write(h + 24, r[part:])
            if c.late: soon_done.append((now + c.late, data))               # a writer that is not the one we know
            else: data()
            w32(h + 4, at + len(r) + pad if len(r) <= part else len(r) + pad - part)
        c.signal()
        return 0

    def passed(down, x, y):
        """to the library, which has it sent on a thread of its own"""
        Car.touches.append((down, x, y))
        if Dim.listens: soon_done.append((now + 0.2, lambda: Dim.finger(down, x, y)))

    def touch(finger, *points):
        """a finger as the touch thread sees it: ten milliseconds from point to point, the last one lets go"""
        c, t = Car, Car.THREAD

        def one(x, y, down):
            ax, ay, w, h = struct.unpack_from("<4I", c.mem, t + 0xF0)
            if not (ax <= x <= ax + w and ay <= y <= ay + h): x, y, down = ax, ay, 0
            if c.get(t + 0x100) == finger:
                c.passed(down, x - ax, y - ay)
                if not down: c.put(t + 0x100, 0)
            else: end = c.get(t + 0x10C); c.put(end, finger, int(now) & 0xFFFF, down, x, y); c.put(t + 0x10C, end + 20)
            first, end = c.get(t + 0x108), c.get(t + 0x10C)
            if end - first > 1200: c.mem[first:end - 20] = c.mem[first + 20:end]; c.put(t + 0x10C, end - 20)      # it keeps the last 60
        for i, (x, y) in enumerate(points): soon_done.append((now + 10 * i, lambda x=x, y=y, d=int(i < len(points) - 1): one(x, y, d)))

    def name_finger(n, finger, since):
        c, t = Car, Car.THREAD
        assert n == 1 and c.get(c.INPUT + 0x38), "touches are not wanted"
        c.fingers.append(finger); ax, ay = struct.unpack_from("<2I", c.mem, c.INPUT + 0xC)
        if not c.get(t + 0x100): c.put(t + 0x100, finger)
        for at in range(c.get(t + 0x108), c.get(t + 0x10C), 20):
            f, when, down, x, y = struct.unpack_from("<5I", c.mem, at)
            if f == finger and when >= since:
                c.passed(down, x - ax, y - ay)
                if not down: c.put(t + 0x100, 0)
        c.put(t + 0x10C, c.get(t + 0x108))


class Dim:
    """DipoClient.dll as inside.c uses it, the iPhone's second stream, and the unit's display chip"""
    LIB, ROOM, END = 0x300000, 0x400000, 0x800000
    SERVER, SESSION, TOUCH, CONN = LIB + 0xA9000, LIB + 0xAA000, LIB + 0xAB000, LIB + 0xAB800
    OWN = bytes(range(1, 73))                                                    # the library's description of its touch screen: what it says does not matter here
    WORD = {0x7E460: "displays", 0x7E14C: "type", 0x7E39C: "uuid", 0x82050: "maxFPS", 0x82038: "widthPhysical", 0x82020: "heightPhysical", 0x8200C: "widthPixels", 0x81FF4: "heightPixels", 0x7EC34: "features",
            0x7E8F8: "streams", 0x7FC48: "streamConnectionID", 0x81A98: "dataPort", 0x7F5CC: "extendedFeatures", 0x811AC: "forceKeyFrame", 0x7F38C: "params", 0x80BFC: "url"}
    things, count, sent, commands, streams = {}, 0, [], [], []                # sent: what the stream has for its reader
    closes = []                                                                # the sockets that were closed since the last one was made
    given, alive, waits, taken, room_at, closed = 0, False, False, 0, ROOM, False
    DU, CAR, PIECE = 0xFEB00000, (0x80100000, 0x8022C000 if OLD else 0x80400000), 0x90000000
    SPARE = (0x81000000, 0x81300000)                                             # a 3.0's: a layer that is on no output, as large as the middle screen
    REG, reg, version = lambda layer, part: 0x197 + (layer - 1) * 22 + part, {}, True      # a 3.0's display is reached through its driver, which has a number for each register
    QUEUE, REQUESTS = LIB + 0xAE000, LIB + 0xAE100
    queued, in_queue, refs = [], False, 0                                         # a 3.0's: what waits in the library's queue; that one is at work
    led, pieces, order, PIECE_OFF, off = [], 0, 0, 0xA00 if STORY == "mapoff" else 0, None

    def may_write(a, size): return a >= Dim.ROOM or (a, size) in ((Dim.SERVER + 0x1C, 4), (Dim.SERVER + 0x24, 4))
    def begin():
        d = Dim
        uc.mem_map(d.LIB, d.END - d.LIB); uc.mem_map(d.DU, 0x70000); uc.mem_map(0xE6150000, 0x1000); uc.mem_map(0x80000000, 0x2000000); uc.mem_map(d.PIECE, 0x1000000)
        source = open(os.path.join(ROOT, "core", "into.c")).read(); unit = "30" if OLD else "32"; code = re.search(r"CODE_%s\[\] = \{(.*?)\n\};" % unit, source, re.S).group(1)
        d.at = {k: eval(v.replace("/", "//")) for k, v in re.findall(r"\.(\w+) = ([\w +/]+)", source[source.index("{ CODE_%s, sizeof" % unit):].split("} },")[0])}
        places_, total = [(int(a, 16), int(n)) for a, n in re.findall(r"\{ (0x\w+), (\d+) \}", code)], 0x811C9DC5
        d.names = {v: {"made": "SESSION"}.get(k, k.upper()) for k, v in d.at.items() if v >= 0x1000 and k[:2] != "k_" and k not in ("client", "asked", "asks", "answers", "hid", "screen", "own", "dict_keys", "dict_values", "list_values", "setup_from", "setup_caller", "requests")}
        called = {"fps": "maxFPS", "wide": "widthPhysical", "high": "heightPhysical", "width": "widthPixels", "height": "heightPixels", "id": "streamConnectionID", "port": "dataPort", "force_key": "forceKeyFrame"}
        d.WORD = {**{v: called.get(k[2:], k[2:]) for k, v in d.at.items() if k[:2] == "k_"}, d.at["hid"]: "hidDevices", d.at["screen"]: "hidDescriptor"}
        uc.mem_write(d.LIB + d.at["own"], d.OWN[:d.at["own_bytes"]])
        for a in d.names: w32(d.LIB + a, 0xE12FFF1E)                         # bx lr: the library is ARM code, not Thumb
        w32(d.LIB + d.at["setup_from"], 0xE51FF004, BACK | 1)                           # ldr pc, [pc, #-4]
        words = [a + 4 * k for a, n in places_ for k in range(n)]
        for a in words[:-1]: total = (total ^ u32(d.LIB + a)) * 0x01000193 & 0xFFFFFFFF
        want = int(re.search(r"SUM_%s (0x\w+)u" % unit, source).group(1), 16)
        w32(d.LIB + words[-1], total ^ (want * pow(0x01000193, -1, 1 << 32) & 0xFFFFFFFF) if STORY not in ("mapother", "pinchother") else 5)
        uc.mem_map(Car.CLIENT, 0x8000)                                       # DiPO.exe's own memory, for the code that runs there: see enter()
        OLD or struct.pack_into("<I", Car.mem, 0xBF124, d.LIB + 0x730E8)
        uc.hook_add(UC_HOOK_CODE, d.library, begin=d.LIB, end=d.LIB + 0x7FFFF)
        r = d.DU; w32(r + 0x11020, 0x50001, 0x20); w32(r + 0x40, 0, 768, 0, 1024); w32(r + 0x30040, 0, 640, 0, 480); w32(r + 0x51020, 0)
        for n, w, h, a, b in ((1, 768, 1024, 0x80700000, 0x80A00000), (5, 768, 1024, 0x80700000, 0x80A00000), (2, 640, 480, *d.CAR)):
            w32(r + n * 0x100, 0, w); w32(r + n * 0x100 + 0x10, w, h); w32(r + n * 0x100 + 0x20, a, b); w32(r + n * 0x100 + 0x90, 1)
        for a in d.CAR: uc.mem_write(a, b"\x77" * (640 * 480 * 4))
        d.before = bytes(uc.mem_read(d.DU, 0x70000))
        uc.hook_add(UC_HOOK_MEM_WRITE, lambda _u, _k, a, size, v, _: d.led.append((now, a - d.DU, v & 0xFFFFFFFF)), begin=d.DU, end=d.DU + 0x6FFFF)
        if OLD:
            w32(d.LIB + d.at["requests"], d.REQUESTS); w32(d.REQUESTS + 4, d.QUEUE); w32(d.QUEUE + 4, 1)
            d.reg = {0x272: 1, 0x273: 0x41, 0x274: 0x2}
            for n, w, h, a, b in ((1, 768, 1024, 0x80700000, 0x80A00000), (2, 640, 480, *d.CAR), (4, 748, 856, 0x80400000, 0x80500000), (7, 768, 1024, *d.SPARE)):
                for part, v in enumerate((1, w, 0, w, h, 0, 0, a, b, 0, 0, 0)): d.reg[d.REG(n, part)] = v
            d.before = dict(d.reg)
            for a in d.SPARE: uc.mem_write(a, b"\x33" * 0x300000)
    def driver():
        """a 3.0's DTD1:, as GraphicsLib.dll there asks it"""
        d = Dim; what, at, n, out = arg(1), arg(2), arg(3), arg(4); assert files[arg(0)] == "DTD1:"
        if what == 0x12090003: assert wstr(at) == "11.37" and n == 12; return int(d.version)
        assert d.version, "another driver is asked for something"
        if what == 0x8000000C: assert n == 4; w32(out, d.reg.get(u32(at), 0)); w32(arg(6), 4); return 1
        assert what == 0x80000008 and u32(at) == 2 and n == 28 and arg(5) == 16, (hex(what), n)
        for i in range(2): k, v, bits = u32(at + 4 + 12 * i), u32(at + 8 + 12 * i), u32(at + 12 + 12 * i); assert bits == 0xFFFFFFFF; d.reg[k] = v; d.led.append((now, k - d.REG(2, 7), v))
        return 1
    def untouched():
        """the driver display is the car's own, and all that was borrowed is as it was"""
        d = Dim
        return d.reg == d.before and all(bytes(uc.mem_read(a, 0x300000)) == b"\x33" * 0x300000 for a in d.SPARE) if OLD else bytes(uc.mem_read(d.DU, 0x70000)) == d.before
    def on_ours(): return Dim.shown() in ((Dim.SPARE + (Dim.PIECE, Dim.PIECE + 0x12D000)) if OLD else (Dim.PIECE, Dim.PIECE + 0x12C000))
    def lead_to(*at):
        if OLD: Dim.reg[Dim.REG(2, 7)], Dim.reg[Dim.REG(2, 8)] = at
        else: w32(Dim.DU + 0x220, *at)
    def server():
        """the library sets up a server for the next iPhone"""
        d = Dim; w32(d.LIB + d.at["client"], Car.CLIENT); Car.put(Car.CLIENT, d.SERVER); Car.put(Car.CLIENT + d.at["touch"], d.TOUCH); w32(d.SERVER + 0x1C, d.LIB + d.at["copy"], 0, d.LIB + d.at["made"])

    # the library's things: dictionaries, lists and words, counted as the library counts them
    class Data(bytes): h = 0                                                     # bytes, which stay the same thing in a dictionary
    def new(v):
        Dim.count += 1; h = 0x7A000000 + 16 * Dim.count; Dim.things[h] = [v, 1]
        if isinstance(v, Dim.Data): v.h = h
        return h
    def key(h): return Dim.WORD.get(h - Dim.LIB) or Dim.things[h][0]
    def value(h): return Dim.things[h][0] if h in Dim.things else Dim.WORD[h - Dim.LIB]
    def library(_uc, at, _size, _):
        d, n = Dim, Dim.names.get(at - Dim.LIB)
        if not n: return
        r, a, th = 0, [arg(i) for i in range(7)], Dim.things
        def error(p, e=0): w32(p, e)
        if n == "DICT_NEW": r = d.new({})
        elif n == "LIST_NEW": r = d.new([])
        elif n == "TEXT_NEW": assert a[2] == 0x08000100; r = d.new(cstr(a[1]))
        elif n == "RELEASE":
            th[a[0]][1] -= 1; assert th[a[0]][1] >= 0, "released once too often: %s" % th[a[0]]
        elif n == "DICT_SET": th[a[0]][0][d.key(a[1])] = d.value(a[2]); r = 0
        elif n == "DICT_SET_NUMBER": th[a[0]][0][d.key(a[1])] = a[2] | a[3] << 32
        elif n == "DICT_GET": v = th[a[0]][0].get(d.key(a[1])); r = 0 if v is None else v.h if isinstance(v, d.Data) else 1
        elif n == "DATA_NEW": r = d.new(d.Data(uc.mem_read(a[1], a[2])))
        elif n == "DATA_AT": uc.mem_write(d.LIB + 0xAC000, bytes(th[a[0]][0])); r = d.LIB + 0xAC000
        elif n == "DATA_BYTES": r = len(th[a[0]][0])
        elif n == "EVENT": assert a[:3] == [d.TOUCH, 2, 0] and a[5] == d.SESSION; d.reports.append(bytes(uc.mem_read(a[3], a[4])))
        elif n == "DICT_NUMBER": v = th[a[0]][0].get(d.key(a[1])); error(a[2], 0 if v is not None else 5); uc.reg_write(R[1], (v or 0) >> 32); r = (v or 0) & 0xFFFFFFFF
        elif n in ("DICT_TYPED", "LIST_TYPED"):
            v = th[a[0]][0].get(d.key(a[1])) if n[0] == "D" else th[a[0]][0][a[1]]
            error(a[3], 0 if v is not None else 5); r = d.new(v) if v is not None else 0
        elif n == "LIST_ADD": th[a[0]][0].append(d.value(a[1]))
        elif n == "LIST_COUNT": r = len(th[a[0]][0])
        elif n == "ADD_STREAM": th[a[0]][0].setdefault("streams", []).append(d.value(a[1]))
        elif n == "LISTEN": w32(a[4], 7011); w32(a[6], 0x5001); d.alive = d.closed = False
        elif n == "KEY_NEW": assert a[1:3] == [0x55667788, 0x11223344] and a[5] == 32; uc.mem_write(a[6], b"K" * 32)
        elif n == "KEY_OLD": uc.mem_write(a[4], b"K" * 16); uc.mem_write(a[5], b"I" * 16)
        elif n == "CHACHA_BEGIN": assert bytes(uc.mem_read(a[1], 32)) == b"K" * 32; d.nonce = struct.unpack("<Q", uc.mem_read(a[2], 8))[0]; assert d.nonce == d.taken, "picture %d opened with the number of %d" % (d.taken, d.nonce); d.taken += 1
        elif n == "CHACHA_ALSO": assert a[2] == 128
        elif n in ("CHACHA_RUN", "AES_RUN"): uc.mem_write(a[3], bytes(x ^ 0x5A for x in uc.mem_read(a[1], a[2]))); r = a[2] if n[0] == "C" else 0
        elif n == "CHACHA_END": error(a[3], 0 if bytes(uc.mem_read(a[2], 16)) == b"S" * 16 else 9)
        elif n == "NUMBER_NEW": assert a[1:4] == [0, 0, 0]; r = d.new(a[0])
        elif n == "ASYNC":
            assert a[0] == d.QUEUE and u32(d.QUEUE + 4) == 2, "a queue that is not kept"
            soon_done.append((now + d.lag, lambda fn=a[2], p=a[1]: d.from_queue(fn, p)))
        elif n == "LET_GO": assert a[0] == d.QUEUE; w32(d.QUEUE + 4, u32(d.QUEUE + 4) - 1)
        elif n == "SEND_COMMAND":
            if OLD: assert d.in_queue and d.is_there and a[0] == d.SESSION and a[2] >= d.ROOM, "sent from another thread, or after the session's end"
            d.commands.append(dict(th[a[1]][0])); d.asked(d.commands[-1])
        elif n in ("COPY", "SETUP", "SESSION", "OVER"): d.went_on.append((n, a[:3]))
        elif n in ("LIST_TYPE", "DICT_TYPE", "AES_BEGIN", "AES_END"): pass
        else: raise AssertionError(n)
        uc.reg_write(R[0], r & 0xFFFFFFFF)
    lag, is_there = 0, False                             # how long something waits in the queue; the session is there
    def from_queue(fn, p):
        Dim.in_queue = True; Dim.enter(fn, (p,)); Dim.in_queue = False
    def over():
        """the library ends the session"""
        d = Dim; d.went_on.clear(); d.enter(u32(d.SESSION + d.at["s_over"]), (d.SESSION, 3)); assert d.went_on[0][0] == "OVER"; d.is_there = False
    reports, listens = [], False                              # what goes to the iPhone; the library has begun with its touch screen
    stubborn = False                                     # it sends 640 x 384, whatever it was told
    went_on, strayed, answers = [], [], "map"            # what an iPhone does when it is asked for a whole picture: "map", "middle", "nothing"
    def asked(c):
        """as iOS has it: the screen is read from params, and is the middle one without that"""
        if c["type"] != "forceKeyFrame" or Dim.answers == "nothing": return
        if c.get("params", {}).get("uuid") == Dim.told["displays"][-1]["uuid"] and Dim.answers == "map": Dim.given = 0      # the stream's first picture is a whole one
        else: Car.whole = True

    def enter(fn, args, stack=(), **regs):
        """the library calls one of its pointers. stack: { place from the stack's start: word }"""
        global current
        assert u32(fn), "nothing is there"
        uc.mem_write(Car.CLIENT, bytes(Car.mem[Car.CLIENT:Car.CLIENT + 0x8000])); own = u32(Car.AT_INPUT); w32(Car.AT_INPUT, Car.INPUT)      # the app itself is loaded at that last place: another program, but here there is one memory
        t = Thread(fn, args, "the library"); uc.context_restore(t.ctx); fresh()
        sp = uc.reg_read(UC_ARM_REG_SP) - 0x400
        for at, v in dict(stack).items(): w32(sp + at, v)
        uc.reg_write(UC_ARM_REG_SP, sp); uc.reg_write(UC_ARM_REG_LR, Dim.LIB + Dim.at["setup_from"])
        if "r9" in regs: uc.reg_write(UC_ARM_REG_R9, regs["r9"])
        uc.reg_write(UC_ARM_REG_CPSR, uc.reg_read(UC_ARM_REG_CPSR) & ~0x20); t.pc = fn; t.ctx = uc.context_save()      # ARM
        before = current
        watch = uc.hook_add(UC_HOOK_CODE, lambda _u, a, _s, _: Dim.strayed.append(hex(a)), begin=base, end=base + 0xFFFFF)      # the app's own code, which DiPO.exe does not have
        how = run(t)
        while how != "ended":
            for _ in range(1000):                                            # for the thread that reads, as the next SETUP comes while that is at it
                if t.on(): break
                if STORY != "mapsockets": break
                advance(1)
            assert t.on(), "it waits in the library: " + how; then, t.on, t.then = t.then, None, None; how = run(t, then())
        uc.hook_del(watch); w32(Car.AT_INPUT, own)
        current = before

    def info():
        """/info: gives what the iPhone is told"""
        d = Dim; answer = d.new({"displays": [{"uuid": "the middle screen"}]}); d.went_on.clear()
        at, asked = 4 * d.at["stack"], d.LIB + d.at["asked"]; d.enter(u32(d.SERVER + 0x1C), (1, asked, 3, 4), {at + 4: answer, at + 4 * d.at["from"]: d.LIB + d.at["asks"], **(d.whose(at) if OLD else {})})
        assert d.went_on == [("COPY", [1, asked, 3])], "the library's own does not go on as it was: %s" % d.went_on
        return d.things[answer][0]
    # two fingers: its touch screen
    def hello():
        """a session, and what the library does at its beginning"""
        d = Dim; d.went_on.clear(); d.enter(u32(d.SERVER + 0x24), (d.SERVER, d.SESSION, 3)); assert d.went_on == [("SESSION", [d.SERVER, d.SESSION, 3])], d.went_on
        w32(d.TOUCH + d.at["report"], d.LIB + d.at["event"]); w32(d.TOUCH + d.at["context"], d.SESSION); d.listens = True
    def whose(at, session=None):
        """what lies there of the session. Seen by running the library's own function (3.2): r8 is 0 by then, and only its caller, 77 + 9 words further, still has the connection in r7"""
        d = Dim; session = session or d.SESSION
        if not d.at.get("conn"): return {at + 16: session}
        w32(d.CONN + 8, session); return {at + 16: 0, at + 4 * d.at["conn"]: d.CONN, at + 4 * d.at["back"]: d.LIB + d.at["answers"]}
    def ask_info():
        """/info: gives the descriptions of its touch screen, and of a knob, that the iPhone hears"""
        d = Dim; own = d.Data(d.OWN[:d.at["own_bytes"]]); d.new(own); answer = d.new({"displays": [], "hidDevices": [{"hidDescriptor": d.knob()}, {"hidDescriptor": own}]}); d.went_on.clear()
        at = 4 * d.at["stack"]; d.enter(u32(d.SERVER + 0x1C), (1, d.LIB + d.at["asked"], 3, 4), {at + 4: answer, at + 4 * d.at["from"]: d.LIB + d.at["asks"], **d.whose(at)})
        assert d.went_on == [("COPY", [1, d.LIB + d.at["asked"], 3])], d.went_on
        knob, screen = [bytes(x["hidDescriptor"]) for x in d.things[answer][0]["hidDevices"]]; assert knob == b"a knob"; return screen
    def knob(): v = Dim.Data(b"a knob"); Dim.new(v); return v
    def finger(down, x, y):
        """dipo_ui_touch_event"""
        d = Dim; w, h = Car.get(Car.CLIENT + 0x160), Car.get(Car.CLIENT + 0x164); at = d.LIB + 0xAD000
        uc.mem_write(at, struct.pack("<B2H", down, x * 32767 // w, y * 32767 // h)); d.enter(u32(d.TOUCH + d.at["report"]), (d.TOUCH, 2, 0, at), {0: 5, 4: d.SESSION})
    def heard():
        """the reports, as the iPhone reads them: for each finger whether it is down, and where in the picture"""
        w, h = Car.OURS[:2]; out = []
        for b in Dim.reports:
            if len(b) == 5: d, x, y = struct.unpack("<B2H", b); out.append([(d, round(x * w / 32767), round(y * h / 32767))]); continue
            f = [struct.unpack_from("<2B2H", b, 6 * i) for i in range(2)]; assert len(b) == 12 and [k[0] for k in f] == [0, 1], b
            out.append([(d, round(x * w / 32767), round(y * h / 32767)) for _, d, x, y in f])
        return out
    def setup(request):
        d = Dim; answer = d.new({}); q = d.new(request); d.went_on.clear()
        at = 4 * d.at["setup_stack"]; d.enter(u32(d.SESSION + d.at["s_setup"]), (d.SESSION, 2, 3), {at + 4 * d.at["setup_back"]: d.LIB + d.at["setup_caller"], at + 36 + 16: answer, **({0x38: q} if OLD else {})}, r9=0 if OLD else q)
        assert d.went_on == [("SETUP", [d.SESSION, 2, 3])], d.went_on
        return d.things[answer][0]
    def session(paired):
        d = Dim; w32(d.SESSION + d.at["s_setup"], d.LIB + d.at["setup"]); d.went_on.clear(); d.is_there = True
        if OLD: w32(d.SESSION + d.at["s_over"], d.LIB + d.at["over"]); w32(d.SESSION + d.at["s_events"], 1)
        else: w32(d.SESSION + 0x310, paired)
        d.enter(u32(d.SERVER + 0x24), (d.SERVER, d.SESSION, 3)); assert d.went_on == [("SESSION", [d.SERVER, d.SESSION, 3])], d.went_on

    def connect(paired=1, pictures=NEVER):
        """an iPhone, up to its first pictures of the map"""
        d = Dim; paired = paired and not OLD                                 # a 3.0's library knows the older kind of key only
        if OLD: d.session(0); d.told = d.info()
        else: d.told = d.info(); d.session(paired)
        d.features = d.setup({"sourceVersion": "1"}); d.sealed = paired
        d.answer = d.setup({"streams": [{"type": 110}, {"type": 111, "streamConnectionID": 0x1122334455667788}]})
        d.sent, d.taken, d.given = [], 0, 0
        screens = [x for x in d.told["displays"] if x.get("uuid") != "the middle screen"]
        if not screens: return
        d.alive = True
        stream = open(os.path.join(ROOT, "tests", "data", "far.h264" if screens[0]["widthPixels"] == 960 and not Dim.stubborn else "map.h264"), "rb").read()
        units, last = [u for u in re.split(b"\0\0\0?\1", stream) if u], []
        sps, pps, frames = next(u for u in units if u[0] & 31 == 7), next(u for u in units if u[0] & 31 == 8), [u for u in units if u[0] & 31 in (1, 5)]
        d.settings = (b"\1" + sps[1:4] + b"\xFF\xE1" + struct.pack(">H", len(sps)) + sps + b"\1" + struct.pack(">H", len(pps)) + pps)
        d.send(1, d.settings)
        def picture():
            if not d.alive: return
            if d.given >= min(len(frames), pictures): soon_done.append((now + 50, picture)); return      # until it is asked for a whole one
            d.send(0, struct.pack(">I", len(frames[d.given])) + frames[d.given]); d.given += 1; soon_done.append((now + 1000 / screens[0]["maxFPS"], picture))
        soon_done.append((now + 100, picture))
    def send(kind, b):
        if kind == 0: b = bytes(x ^ 0x5A for x in b) + (b"S" * 16 if Dim.sealed else b"")
        Dim.sent.append(struct.pack("<IB", len(b), kind) + b"\0" * 123 + b)

    # what is on show
    def shown(): return Dim.reg[Dim.REG(2, 7)] if OLD else u32(Dim.DU + 0x220) & ~15
    def screen(at): return bytes(uc.mem_read(at, 640 * 480 * 4))

    # the system's functions
    def accept():
        def go(): return 0x5002 if Dim.alive else 0xFFFFFFFF
        pause("accept", NEVER, lambda: Dim.alive or Dim.closed, go)
    def select():
        assert u32(arg(1)) == 1 and u32(arg(1) + 4) == 0x5002
        pause("select", now + 200, lambda: Dim.sent or Dim.closed or not Dim.alive, lambda: int(bool(Dim.sent or Dim.closed or not Dim.alive)))
    def recv():
        a, n = arg(1), arg(2)
        def go():
            if not Dim.sent: return 0
            b = Dim.sent[0][:n]; uc.mem_write(a, b); Dim.sent[0] = Dim.sent[0][n:]
            if not Dim.sent[0]: Dim.sent.pop(0)
            return len(b)
        pause("recv", NEVER, lambda: Dim.sent or Dim.closed or not Dim.alive, go)
    def closesocket():
        Dim.closes.append(arg(0))
        if arg(0) == 0x5002 or not Dim.alive: Dim.closed = True
        return 0
    def allocate():
        assert files[arg(0)] == "DiPO.exe" and arg(3) == 0x3000 and arg(4) == 0x40
        r, Dim.room_at = Dim.room_at, Dim.room_at + (arg(2) + 0xFFFF & ~0xFFFF); assert Dim.room_at <= Dim.END; return r
    def kernel():
        what, w = arg(1), arg(2)
        if what == 1:
            at, n = u32(w), u32(w + 4); assert at == 0xE6150000 or at == Dim.DU or 0x80000000 <= at and at + n <= (0x82000000 if OLD else 0x81000000) or Share.AT <= at and at + n <= Share.AT + Share.SIZE or Dim.PIECE <= at and at + n <= Dim.PIECE + 0x1000000, "%x is not the display's" % at
            w32(arg(4), at)
        return 1
    def piece():
        if arg(0) == 192: return Share.make()
        Dim.pieces += 1; assert arg(0) == 640 and arg(1) * 2560 >= 2 * 1228800 + 16; Dim.off = (Dim.PIECE_OFF, arg(1) * 2560); return 0x7B000000
    def piece_end():
        if arg(0) == 0x7B000000: Dim.pieces -= 1
        else: Share.end(arg(0) - 0x7B000010); assert not Share.images or STORY != "leave"
        return 0
    CALLS = {"DeviceIoControl": driver, "accept": accept, "select": select, "recv": recv, "closesocket": closesocket, "ioctlsocket": lambda: 0, "VirtualAllocEx": allocate, "FlushInstructionCache": lambda: 1, "LoadKernelLibrary": lambda: handle("memory"),
             "KernelLibIoControl": kernel, "NGFX_CreatePixmapSurface": piece, "NGFX_DeletePixmapSurface": piece_end, "?GetCurrent3DRenderAddress@NSurface@@QAAKXZ": lambda: Dim.PIECE + Dim.PIECE_OFF if arg(0) == 0x7B000000 else Share.begins(arg(0) - 0x7B000010)}


Dim.CALLS = {k: getattr(v, "__func__", v) for k, v in Dim.CALLS.items()}
uc.hook_add(UC_HOOK_CODE, on_call, begin=STUBS, end=STUBS + 0xEFFF)


class Plane:
    """an IHU 3.0's filters and its video plane, as far as core/graph30.h promises: tests/fake_graph30.c. What it is given and shows is noted where the
    stories look for it on a 3.2: Decoder.given, Decoder.freed, drawn"""
    BOX, NONE, READY, PICTURE, FAILED = 0x71000000, 0, 2, 3, 4
    state, opened, place, places, shown, waiting, begun, settings, checked, tidied, ended = 0, [], None, [], 0, 0, False, b"", 0, 0, 0
    due, early, anew = None, [], 0                    # the size that is expected, and what of it came before the filters were joined
    breaks, in_turn = False, False                    # the filters fail once a picture has gone to the thread that draws; the decoder has to wait for each picture
    joins, busy_until, covered, gone, wants_key, alone, deaf = True, 0, False, False, False, False, False      # what the stories set

    def open(*a):
        p = Plane; assert p.state == p.NONE and not p.ended, "it is open"
        if p.covered or now < p.busy_until: return -1
        assert a[0] <= 748 and a[2:] == (0, a[0], 748, 856), "opened for %s" % (a,)
        p.opened.append(a); p.shown, p.waiting, p.begun, p.settings, p.gone, p.state = 0, 0, False, b"", False, p.READY if p.joins else p.FAILED
        assert p.due == a[:2], "opened for %s, and %s is expected" % (a[:2], p.due)
        early, p.early = p.early, []
        if p.joins: [p.take(b) for b in early]
        return int(p.joins)
    def give(at, n, *_):
        p, b = Plane, bytes(uc.mem_read(at, n)); assert p.due, "nothing is expected"
        if p.state == p.NONE or p.old: p.early.append(b)
        else: p.take(b)
        return 0
    holds = 0                                         # so many pictures stay in the decoder before the first one comes out of it
    old = False                                       # the filters that are there are those of the last stream
    def expect(w, h, *_): p = Plane; p.due, p.early, p.old = (w, h) if w else None, [], p.state != p.NONE; return 0
    def fresh(*_): Plane.anew += 1; return 0
    def take(b):
        p = Plane; kinds = [b[i + 4] & 31 for i in range(len(b) - 4) if b[i:i + 4] == b"\0\0\0\1"]
        assert p.state in (p.READY, p.PICTURE), "nothing is open"
        if not {1, 5} & set(kinds): p.settings += b; return 0
        Decoder.given.append(p.settings + b); p.settings = b""
        p.begun |= 5 in kinds; p.waiting += p.begun; p.show(); return 0
    def show():                                                              # what came before there was a place for it is kept
        p = Plane
        if p.covered and p.state != p.NONE: p.gone = True                                            # it steps aside, and what is made anew begins with a whole picture
        if p.waiting and p.place and not p.deaf and not p.gone and (p.shown or p.waiting > p.holds): p.shown += p.waiting; p.waiting, p.state = 0, p.PICTURE; drawn["at"] = place_of(*p.place); drawn["n"] = p.shown
    def close(*_):
        p = Plane
        if p.state != p.NONE: p.state, p.gone, p.old = p.NONE, False, False; Decoder.freed += 1; p.at_close = p.place
        return 1
    def put(x, y, w, h, *_): Plane.place = (x, y, w, h) if w else None; Plane.places.append(Plane.place); Plane.show(); return 0
    def tidy(*_): Plane.tidied += 1; return 0
    def check(*_): Plane.checked += 1; return int(STORY == "rejoinoff")
    def end(*_): Plane.ended += 1; Plane.size_then = picture_size(), told(); assert Plane.state == Plane.NONE, "the decoder is still open"; return 1
    CALLS = [open, give, close, lambda *_: Plane.state, lambda *_: Plane.shown, lambda *_: Plane.alone, lambda *_: len(Plane.early) or Plane.waiting, lambda *_: 330 - len(Plane.early), lambda *_: Plane.wants_key or Plane.gone and not Plane.covered, put, tidy, lambda *_: Plane.covered, check, end, expect, fresh, lambda *_: Plane.state == Plane.PICTURE or Plane.breaks, lambda *_: Plane.in_turn]

    def called(_uc, _kind, _at, _size, what, _): w32(Plane.BOX, int(Plane.CALLS[what - 1](*struct.unpack("<6i", uc.mem_read(Plane.BOX + 4, 24)))))


if OLD:
    uc.mem_map(Plane.BOX, 0x1000)
    uc.hook_add(UC_HOOK_MEM_WRITE, Plane.called, begin=Plane.BOX + 28, end=Plane.BOX + 28)


def decode(d_):
    global out_at
    while d_.state == 3 and d_.inputs and d_.free_out and now >= d_.ready:
        d_.ready = now + d_.delay
        d, b = d_.inputs.pop(0)
        d_.given.append(d)
        pending.append((u32(d_.cb + 4), (d_.comp, 0, b)))
        if d_.deaf: continue
        stamp = u32(b + 0x38), u32(b + 0x3C)
        if d_.sorts:                                                        # as in the car: each comes out when the next has come
            stamp, d_.kept = d_.kept, stamp
            if not stamp: continue
        out, p = d_.free_out.pop(0), d_.ports[1]
        for i in range(0, p[14] * p[13], p[14] * 100): uc.mem_write(u32(out + 8) + i, b"\x51" * 8)
        uc.mem_write(u32(out + 8) + p[14] * p[15], b"\xC0" * 8)
        for at in (0, p[14] * p[15]): uc.mem_write(u32(out + 8) + at + p[14] * 3, bytes((7 * i + d_.made) % 251 for i in range(p[14])))      # a row of its own in each picture
        if p[14] >= 748 and p[15] >= 856:
            for from_, lines in ((758, (d_.dock or ([], []))[0]), (p[15] + 379, (d_.dock or ([], []))[1])):
                for i, line in enumerate(lines): uc.mem_write(u32(out + 8) + p[14] * (from_ + i), line)
            if not d_.dock and STORY == "dock": uc.mem_write(u32(out + 8) + p[14] * 758, b"\x30" * p[14] * 98); uc.mem_write(u32(out + 8) + p[14] * (p[15] + 379), b"\x80" * p[14] * 49)
        w32(out + 0x10, p[14] * p[15] * 3 // 2); w32(out + 0x38, *stamp); w32(out + 0x40, 0x10); d_.made += 1
        pending.append((u32(d_.cb + 8), (d_.comp, 0, out))); out_at = now


# ---- Qt's side of the signals: the slot is found by name in the program's hand-written meta-object, as Qt does it ----
SCRATCH = alloc(256)


def emit(signal, *values):
    receiver, slot, _how = links[signal]
    meta = call(u32(u32(receiver)), receiver)
    strings, data = u32(meta + 4), u32(meta + 8)
    text = lambda i: bytes(uc.mem_read(strings + 16 * i + i32(strings + 16 * i + 12), i32(strings + 16 * i + 4))).decode()
    ids = {text(u32(data + 4 * (u32(data + 20) + 5 * i))) + "()": i for i in range(u32(data + 16))}
    w32(SCRATCH, 0, *[SCRATCH + 64 + 4 * i for i in range(len(values))])
    if values: w32(SCRATCH + 64, *values)
    call(u32(meta + 12), receiver, 0, ids[slot], SCRATCH)


def advance(ms):
    """lets the unit run for this long"""
    global now, updates, came
    end = now + ms
    while True:
        decode(Decoder)
        Car.round()
        for x in sorted((x for x in soon_done if x[0] <= now), key=lambda x: x[0]): soon_done.remove(x); x[1]()
        while pending: fn, a = pending.pop(0); threads.append(Thread(fn, a, "callback"))
        while born: fn, a, h = born.pop(0); threads.append(Thread(fn, (a,), "thread at %x" % fn)); threads[-1].handle = h
        ran = False
        for t in list(threads):
            if t in threads and (t.wake <= now or (t.on and t.on())):
                then, t.on, t.then = t.then, None, None
                run(t, then() if then else None); ran = True
        for i, t in list(timers.items()):
            if t[1] <= now: t[1] = now + t[0]; w32(SCRATCH + 128, i); call(u32(u32(t[2]) + 24), t[2], SCRATCH + 128)
        while came: came -= 1; emit("came()")
        if updates: updates = 0; emit("afterRendering()"); emit("frameSwapped()")
        if ran and any(t.wake <= now or (t.on and t.on()) for t in threads) or born or pending: continue
        if now >= end: return
        soon = [end] + [t.wake for t in threads if t.wake > now] + [t[1] for t in timers.values() if t[1] > now] + [x[0] for x in soon_done]
        soon += [Decoder.ready] * (Decoder.ready > now)
        now = max(now + .01, min(soon))


def until(what, ms=20000):
    end = now + ms
    while now < end and not what(): advance(50)
    return bool(what())


def place(state):
    global layout
    layout = {2: (0, 0, 0, 0, 0, 0, 2), 3: (8, 320, 748, 576, 8, 499, 3), 4: (10, 56, 748, 856, 10, 56, 4)}[state]
    emit("notifyWillSetWidgetState()"); advance(100); emit("notifyDidSetWidgetState()")


def the_log():
    d = real(HOME + "data\\out")
    if STARTER: return start_log()
    return "".join(open(os.path.join(d, f), encoding="latin-1", newline="").read() for f in sorted(os.listdir(d)) if re.match(r"view-\d+\.log", f))


fails, full_asked, local_time = [], [], [2026, 12, 6, 26, 12, 30, 15, 0]


def check(what, ok, detail=""):
    print(("ok    " if ok else "FAILED") + " " + what + ("" if ok else "   " + str(detail)))
    if not ok: fails.append(what)


class Story: known = True


def start(before=lambda: None, arguments=""):
    global gui, layout
    os.makedirs(real("\\HDD7\\Qt"));
    for old in ("SD2#APL#DiPO.exe", "programs.txt", "copy-0001.log"): put(HOME + "data\\out\\" + old, b"old")
    if STORY.startswith(("unasked", "waits", "mapburst")): put(HOME + "data\\adapter")      # an adapter has been in this car before
    layout = (8, 320, 748, 576, 8, 499, 3)
    cmd = alloc(256 + 2 * len(arguments)); wput(cmd, '0x00000004 %s "" "" 0:3:1:0:0x0a:2' % APP_ID + arguments)
    if Story.known: put(HOME + "data\\begin-fast")                              # the core's own stories: what main.cpp notes at the first start of all is a story of its own
    Car.begin(); before()
    gui = Thread(base + entry, (1, 0, cmd), "first thread")
    check(EXE + " starts", run(gui) == "exec")
    advance(3500)


press = lambda what, value: emit("command(int,int)", what, value)
now_is = lambda *names: tuple(props.get(n) for n in names)
place_of = lambda x, y, w, h: (x, 1024 - y - h, w, h)              # OpenGL counts from the bottom
picture_size = lambda: struct.unpack_from("<6I", Car.mem, Car.CLIENT + 0x160)
told = lambda: struct.unpack_from("<4I", Car.mem, Car.TOLD + 0x18)      # what each further iPhone gets


def connected(first_size=True):
    """full view, and an iPhone connected; first_size False: before the app was started"""
    start(before=(lambda: None) if first_size else Car.connect); place(4); advance(900)
    if first_size: check("the size is set", now_is("car", "size") == (1, 2) and picture_size() == Car.OURS, (props, picture_size())); Car.connect(); advance(1200)


def live(where=(10, 56, 748, 856)):
    drawn.pop("at", None); press(2, 1); advance(250)
    check("the page says that it asks", props["live"] == 1, props)
    check("the picture comes, in its place", until(lambda: "at" in drawn, 5000) and drawn["at"] == place_of(*where) and now_is("live", "pictureHeight") == (2, where[3]), (drawn, props))


def end_it(): timers.clear(); threads.append(gui); gui.wake, gui.then = now, lambda: 0; advance(3000)


def older():
    """an IHU 3.0 with its DiPO.exe of July 2018, whose places are the same"""
    connected(); live(); advance(2000); check("it is known, and CarPlay is there", now_is("car", "live", "under") == (2, 2, 1) and "this DiPO.exe is 8b3c81f" in the_log(), props)


def plane():
    """the whole way on an IHU 3.0"""
    connected()
    check("shown on the page: size and iPhone, and that the picture is under it", now_is("car", "size", "live", "under") == (2, 2, 0, 1), props)
    check("what a run that died may have left on the display is looked after, once", Plane.checked == 1, Plane.checked)
    check("nothing is said to the unit unasked", not Car.says and not Car.relaxed and not any(a < 0x200000 for a, n in Car.written), (Car.says, Car.written))
    live(); advance(20000)
    check("the car allowed the phone to take the screen, then is told once that CarPlay is on it; its menu is not asked to switch", Car.relaxed == 1 and Car.says == [3] and not Car.asked_menu, (Car.relaxed, Car.says, Car.asked_menu))
    check("and still knows what the menu itself said", Car.get(Car.STATUS) == Car.OTHER)
    check("the filters are joined once, for the picture as it is", Plane.opened == [(748, 856, 0, 748, 748, 856)], Plane.opened)
    check("the picture has its place before the page says that it is there", [x for x in Plane.places if x] == [(10, 56, 748, 856)], Plane.places)
    check("the unit's player gets none of the large pictures, and goes on waiting", Car.played == 0 and Car.player == "waits" and Car.lost == 0, (Car.played, Car.player, Car.lost))
    n = len(Decoder.given)
    check("every picture reaches the filters, whole and in order, also over the end of the ring", n > 550 and Decoder.given == Car.sent[:n] and len(Car.sent) - n < 4, (n, len(Car.sent)))
    check("60 a second", all(int(x) in range(57, 62) for x in re.findall(r"a second: (\d+) came, (\d+) decoded, (\d+) drawn", the_log())[-1]), re.findall(r"\[speed\].*", the_log()))
    check("OpenGL draws nothing of it, and OpenMAX is not asked for", not work["gl"] and Decoder.comp == 0 and "libomxr" not in the_log(), (work, Decoder.comp))
    area = (10, 56, 748, 856)
    check("touches are taken where the picture is", struct.unpack_from("<4I", Car.mem, Car.INPUT + 0xC) == area == struct.unpack_from("<4I", Car.mem, Car.THREAD + 0xF0))
    check("a tap", tap())
    place(3); advance(1500)
    check("away from full view the picture goes, and the car takes the screen back", Plane.place is None and Car.says == [3, Car.OTHER] and Car.get(Car.SCREEN + 0x1C) == 0 and not Car.stream and Car.get(Car.STATUS) == Car.OTHER, (Plane.place, Car.says))
    check("the touches' place is as before, and the filters are let go", struct.unpack_from("<4I", Car.mem, Car.INPUT + 0xC) == (10, 424, 748, 480) and Decoder.freed == 1 and now_is("live", "pictureHeight") == (0, 0), props)
    place(4); check("back in full view it goes on by itself", until(lambda: props["live"] == 2, 5000) and Car.says == [3, Car.OTHER, 3] and len(Plane.opened) == 2)
    advance(1000); end_it()
    check("the app ends: the screen and the display are the car's again before the program is gone", Car.says[-1] == Car.OTHER and Plane.ended == 1 and Plane.place is None and Decoder.freed == 2 and "exit 0" in the_log(), (Car.says, Plane.ended, Plane.place, Decoder.freed))
    Car.unplug(); advance(600); check("the unit's player was let go", Car.player == "none")


def covered():
    """the display goes to something else, the camera for one, and the menu says nothing of it"""
    connected(); live(); advance(1000)
    n, freed = len(Car.says), Decoder.freed; Plane.covered = True; advance(25000)
    check("the menu and the phone are left alone, however long it takes", len(Car.says) == n and len(Plane.opened) == 1 and Decoder.freed == freed and props["live"] == 2 and Car.get(Car.STATUS) == Car.OTHER, (Car.says[n:], Plane.opened, props))
    Plane.covered = False
    check("it is over: the filters are let go", until(lambda: Decoder.freed == freed + 1, 3000), Decoder.freed)
    check("and with new ones CarPlay is back by itself", until(lambda: len(Plane.opened) == 2 and props["live"] == 2, 8000), (props, Car.says[n:]))
    check("what may have been left on the display is looked after", Plane.tidied > 100)


def camerastream():
    """the camera is on, and the iPhone goes on sending, whole pictures too"""
    connected(); live(); advance(1000); n, sent = len(Plane.opened), len(Car.sent); Car.put(Car.STATUS, 0)
    for _ in range(12): Car.whole = True; advance(250)
    check("no filters are opened beside the camera", len(Car.sent) > sent + 60 and len(Plane.opened) == n and Plane.state == Plane.NONE and Plane.place is None, (len(Car.sent) - sent, Plane.opened))
    Car.menu(Car.OTHER); check("after it CarPlay is back", until(lambda: len(Plane.opened) == n + 1 and props["live"] == 2, 8000), props)


def cameratwice():
    """the camera comes on once more, at every moment around the one when CarPlay is asked for again"""
    connected(); live(); bad = []
    for ms in range(480, 580, 4):
        Car.menu(0); advance(300); Car.menu(Car.OTHER); advance(ms); Car.menu(0); n = len(Plane.opened); advance(400)
        if Plane.place or len(Plane.opened) > n or not Car.knows(): bad.append((ms, "beside the camera", Plane.place, Car.get(Car.STATUS)))
        Car.menu(Car.OTHER)
        if not until(lambda: props["live"] == 2, 6000): bad.append((ms, "CarPlay does not come back", props["live"])); live()
    check("no picture is up beside it, and CarPlay always comes back by itself", not bad, bad)


def camerafirst():
    """the camera's word reaches DiPO.exe right before one of the app's, which wipes it out: at each of the four moments when that can be"""
    connected()
    for moment, when in (("poked", "after the app has made it news that something else is on the screen"), (Car.OTHER, "together with the app's word for that"),
                         ("asked", "after the phone is to be asked"), (3, "together with the app's word that CarPlay is on the screen")):
        if OLD and moment == Car.OTHER: continue                    # DiPO.exe is then as if there had been no camera, so it cannot be seen. While the queue shows the last word only a moment between two instructions is left for that
        press(2, 1); Car.unplug(); advance(1500); Car.connect(); Car.camera_at, n = moment, len(Plane.opened); advance(4000)
        check(when + ": no picture is opened beside the camera", Car.camera_at is None and len(Plane.opened) == n and Plane.place is None, (Car.camera_at, Plane.opened[n:], Plane.place))
        if moment == Car.OTHER: check("that it is on is lost, so the app has stopped asking", props["live"] == -2, props); press(2, 1); advance(100)
        else: check("DiPO.exe still knows that it is on, and the unit's own page has not come", Car.knows() and not Car.asked_menu, (Car.get(Car.STATUS), Car.asked_menu))
        Car.menu(Car.OTHER); check("after it CarPlay comes", until(lambda: len(Plane.opened) == n + 1 and props["live"] == 2, 9000), props)


def camerarace():
    """the camera comes on at every moment around the one when a new iPhone is asked for its screen"""
    connected(); bad, noted = [], 0
    for ms in list(range(1200, 1700, 25)) + list(range(1290, 1310, 3)):
        press(2, 1); Car.unplug(); advance(1500); Car.connect(); advance(ms); Car.menu(0); n = len(Plane.opened); advance(1500)
        knows = Car.knows(); noted += knows
        if Plane.place or len(Plane.opened) > n or not (knows or props["live"] == -2): bad.append((ms, Car.get(Car.STATUS), Plane.place, props["live"]))
        Car.menu(Car.OTHER)
        if knows and not until(lambda: props["live"] == 2, 6000): bad.append((ms, "CarPlay does not come back", props["live"]))
    check("no picture is opened beside it, and either DiPO.exe still knows of the camera and CarPlay comes by itself after it, or the app has stopped asking", not bad, bad)
    check("nearly always the first", noted >= 24, noted)


def coveredlong():
    """the menu says that the camera is over, and the display is not given back yet"""
    connected(); live(); advance(1000)
    n = len(Car.says); Car.menu(0); Plane.covered = True; advance(3000); Car.menu(Car.OTHER); advance(6000)
    check("nothing is asked and nothing is opened, whatever the menu says", len(Car.says) == n and len(Plane.opened) == 1 and props["live"] == 1, (Car.says[n:], props))
    Plane.covered = False
    check("the display is given back: CarPlay comes by itself", until(lambda: len(Plane.opened) == 2 and props["live"] == 2, 8000) and Car.says[n:] == [3], (props, Car.says[n:]))


def notjoined():
    Plane.joins = False; connected(); press(2, 1)
    check("the filters do not join: said on the page, and not tried again by itself", until(lambda: props["live"] == -4, 8000) and len(Plane.opened) == 1, (props, Plane.opened)); advance(9000)
    check("the car has its screen back, and nothing stays open", Car.says == [3, Car.OTHER] and Car.get(Car.SCREEN + 0x1C) == 0 and Plane.state == Plane.NONE and len(Plane.opened) == 1, (Car.says, Plane.state))
    Plane.joins = True; live()


def nokey():
    connected(); live(); advance(2000); n = len(Car.says); Plane.wants_key = True; Plane.deaf = True
    check("the renderer waits for a whole picture: the phone is asked again, as it sends one only at the start", until(lambda: len(Car.says) > n, 3000) and Car.says[n:n + 2] == [Car.OTHER, 3][:len(Car.says) - n], Car.says)
    Plane.wants_key = Plane.deaf = False; check("and it is back", until(lambda: props["live"] == 2 and len(Plane.opened) == 2, 6000), props)


def opening():
    connected(); Plane.busy_until = now + 5000; press(2, 1); advance(4000)
    check("a picture of the car's own is up: what comes meanwhile waits", not Plane.opened and props["live"] == 1 and len(Car.says) == 1 and Car.lost == 0, (Plane.opened, props, Car.says, Car.lost))
    check("then nothing is missing", until(lambda: props["live"] == 2, 6000) and Decoder.given == Car.sent[:len(Decoder.given)] and Car.says == [3], (props, len(Decoder.given), Car.says))


def playerless():
    """the unit's own player has been ended for our picture, and pictures of its own size come"""
    Plane.alone = True; Car.plays = False; connected(first_size=False); live((10, 56 + 188, 748, 480)); before = Car.lost; advance(9000)
    check("the ring is emptied before it is full: the phone's stream never waits", Car.lost == before == 0 and Decoder.given == Car.sent[:len(Decoder.given)] and len(Decoder.given) > 280, (before, Car.lost, len(Decoder.given)))


def nextphone():
    start(before=lambda: (Car.connect(), Car.unplug())); place(4); press(1, 1); advance(900)
    check("an iPhone was there and went before the app was started: the size is set all the same", told() == Car.OURS[:4] and picture_size() == Car.OURS, (told(), picture_size()))
    press(2, 1)
    for i in range(3):
        if i: Car.unplug(); advance(1500)
        Car.connect(); check("it gets the full size, and is shown", Car.size == (748, 856) and until(lambda: props["live"] == 2 and props["pictureHeight"] == 856, 6000), (Car.size, props))
    end_it(); check("the page is ended: the next iPhone gets the car's own size", picture_size() == Car.UNIT and told() == Car.UNIT[:4], (picture_size(), told()))


def freed(gone=False):
    """the library's first screen, whose place is known, is given back, and its memory is somebody else's: nothing may be written there, neither while the app runs nor as it ends"""
    connected(); Car.unplug(); advance(1500); Car.connect(); advance(1500); check("the size is noted for the next one", told() == Car.OURS[:4], told())
    second = Car.TOLD + 0x100; Car.put(Car.TOLD, *range(0x51510000, 0x51510010)); theirs = bytes(Car.mem[Car.TOLD:Car.TOLD + 0x40])
    left = lambda: bytes(Car.mem[Car.TOLD:Car.TOLD + 0x40]) == theirs
    if gone: Car.put(Car.LIBRARY + (0x1E8E8 if OLD else 0xA24FC), 0)
    else: Car.put(Car.LISTED_TOLD + 0x1C, 1); Car.put(Car.LISTED_TOLD + 0x100, second)
    now_told = lambda: struct.unpack_from("<4I", Car.mem, second + 0x18)
    if not gone: Car.put(second + 0x18, *Car.UNIT[:4]); press(1, 1); advance(1000); check("the size goes to the one that is the first now", now_told() == Car.OURS[:4] and props["car"] == 2, (now_told(), props))
    check("nothing is written to what was given back", left()); end_it(); check("nor at the end", left(), Car.mem[Car.TOLD:Car.TOLD + 0x40].hex())
    if not gone: check("the next iPhone gets the car's own size", now_told() == Car.UNIT[:4], now_told())
    check("the program ends as ever", "exit 0" in the_log())


def freedgone(): freed(True)


def away():
    """the app is closed while no iPhone is there: the next one must not be told our size, which the unit's own player cannot show"""
    start(before=Car.connect); place(4); advance(900); press(1, 1); advance(500)
    check("the next iPhone is to get the full size", told() == Car.OURS[:4], told())
    Car.unplug(); Car.put(Car.AT_CLIENT, 0); advance(1500); end_it()      # not even a client
    check("closed without an iPhone: the car's own size is noted again", told() == Car.UNIT[:4], told())


def strange():
    start(before=lambda: (Car.connect(), struct.pack_into("<4I", Car.mem, Car.TOLD + 0x18, 960, 540, 1, 2))); place(4); advance(900); press(1, 1); advance(900)
    check("what iPhones are told is not a size we know: nothing is written, and the page does not promise the full size", told() == (960, 540, 1, 2) and picture_size() == Car.UNIT and props["size"] == 0, (told(), picture_size(), props["size"]))


def handed():
    connected(); live(); Car.put(Car.SCREEN + 0x1C, 2); place(2); advance(1500)      # a 3.0 has 2 for the phone too
    check("the screen is given back however the phone has it", Car.says == [3, Car.OTHER] and Car.get(Car.SCREEN + 0x1C) == 0, Car.says)


def nolist():
    start(before=lambda: Car.put(Car.IN_LIBRARY, 0x7FFF0000)); place(4); advance(900); Car.connect(); advance(1200); live()
    check("a list out of reach is said, and the first iPhone still gets the full size", Car.size == (748, 856) and "cannot be read (7fff0000" in the_log())


def toolate():
    connected(); Car.slow = 4000; press(2, 1)
    check("DiPO.exe is late when the phone is to be allowed: it is not asked, as it would refuse", until(lambda: props["live"] == -2, 8000) and not Car.asked_phone and not Car.asked_menu, (props, Car.asked_phone))
    advance(5000); check("the car has the screen, and the menu's word is as it was", Car.get(Car.SCREEN + 0x1C) == 0 and Car.get(Car.STATUS) == Car.OTHER)
    live(); place(3); advance(1500); Car.never = True; Car.put(Car.SCREEN + 8, 3, 500, 0, 0, 500)      # as a refusal leaves it
    place(4); check("after a refusal the phone is allowed again", until(lambda: props["live"] == 2, 5000), props)


def slow():
    connected(); live(); advance(1500); Car.slow = 4000; place(3); advance(12000)
    check("DiPO.exe is late when the screen is given back: it is given back all the same", Car.get(Car.SCREEN + 0x1C) == 0 and not Car.stream, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS), Car.stream))


def menu_interrupts(at, when):
    """the menu says "camera" right after we have said `at`"""
    said = Car.said
    def both(v):
        said(v)
        if v == at and Car.said is both: Car.said = said; said(0)
    Car.said = both; when()


def race():
    connected(); live(); advance(1500); menu_interrupts(Car.OTHER, lambda: place(2)); advance(5000)
    check("the camera comes just as the screen is given back: the menu's word stays", Car.get(Car.STATUS) == 0 and Car.get(Car.SCREEN + 0x1C) in (1, 2), (Car.get(Car.STATUS), Car.says))


def race2():
    connected(); menu_interrupts(Car.OTHER if OLD else 3, lambda: press(2, 1)); advance(5000)
    check("the camera comes just as the phone is to be asked: CarPlay does not come over it", Car.get(Car.STATUS) == 3 and Car.get(Car.SCREEN + 0x1C) in (1, 2) and not (OLD and Car.asked_phone) and props["live"] == 1, (Car.get(Car.STATUS), props))
    n = len(Car.says); Car.menu(Car.OTHER); check("after it CarPlay comes by itself", until(lambda: props["live"] == 2, 5000) and Car.says[n:] == [3], (props, Car.says[n:]))


def there_before(**what):
    """an iPhone was connected before the app was opened"""
    for k, v in what.items(): setattr(Car, k, v)
    start(before=lambda: (Car.has_code(), Car.connect())); place(4); press(2, 1)


def as_it_was(): return Car.get(Car.KEY) == Car.BUTTON and not os.path.exists(real(HOME + "data\\rejoin-try"))


def full_now(ms=20000): return until(lambda: now_is("size", "live", "pictureHeight") == (2, 2, 856), ms)


def closes():
    end_it(); advance(13000)
    check("the page is ended: all is as it was", "exit 0" in the_log() and picture_size() == Car.UNIT and told() == Car.UNIT[:4] and as_it_was() and u32(Car.QUEUE + 16) == 0, (picture_size(), told(), the_log()[-300:]))


def rejoin():
    there_before()
    check("the page says that the iPhone connects once more", until(lambda: props["live"] == 3, 3000), props)
    check("without a cable it gets the full size, and is shown", full_now() and Car.size == (748, 856) and drawn["at"] == place_of(10, 56, 748, 856), (Car.size, props, Car.lib))
    check("its session was ended once and begun once", Car.lib == ["stop", "start"], Car.lib)
    check("DiPO.exe was waiting for the iPhone when it came", Car.notes == [2], Car.notes)
    check("DiPO.exe's pointer leads to the keys again, and no mark is left", as_it_was(), hex(Car.get(Car.KEY)))
    advance(250); check("touches count for the full size", picture_size() == Car.OURS and tap(), picture_size())
    advance(20000); check("and not again", Car.lib == ["stop", "start"] and props["live"] == 2, Car.lib)
    Car.unplug(); advance(1500); Car.connect(); check("a cable still does it too", full_now(8000) and Car.lib == ["stop", "start"], props)
    closes()


def rejoinpause():
    """the phone needs a pause between two sessions"""
    there_before(); check("three and a half seconds", full_now() and Car.lib == ["stop", "start"] and 3500 <= Car.pauses[0] < 4100, (props, Car.lib, Car.pauses)); closes()


def rejoinsilent():
    there_before(needs_ms=1e9)
    check("it is back and never answers: the page says that it has to be unplugged", until(lambda: props["live"] == -5, 30000) and Car.lib == ["stop", "start"], (props, Car.lib))
    advance(30000); check("nothing more is tried", len(Car.lib) == 2 and props["live"] == -5, (props, Car.lib))
    Car.phone_sends = True; Car.unplug(); advance(1500); Car.connect(); advance(500); press(2, 1); check("with the cable it opens in full", full_now(9000) and len(Car.lib) == 2, (props, Car.lib))
    end_it(); check("closed after that: this phone is well again", os.path.exists(real(HOME + "data\\full-phone")))


def rejoinmutekept():
    """a phone that does not answer is not one to come back to"""
    there_before(needs_ms=1e9); until(lambda: props["live"] == -5, 70000); end_it()
    check("a phone that does not answer is not kept in mind", not os.path.exists(real(HOME + "data\\full-phone")))


def begins_again(*more):
    """the phone begins more than one session after it is back: more is when, and how long it is away then; 0: it is only told anew, "never" among it"""
    there_before(once_more=list(more)); check("it is shown in full", full_now(30000) and Car.lib == ["stop", "start"] and not Car.asked_menu and not Car.once_more, (props, Car.lib, Car.asked_menu, Car.once_more))
    advance(6000); check("and stays", props["live"] == 2 and Car.stream, props); closes()


def rejoinagain(): begins_again((2300, 0), (690, 2200))             # as in a car
def rejoinagain2(): begins_again((2150, 0))                         # between the app's two words
def rejoinagain3(): begins_again((2700, 2200))                      # right after it was asked
def rejoinagain4():
    begins_again(*[(k, 0) for k in (2150, 520, 520, 520)]); check("it was not asked before it may", len(Car.asked_phone) == 1, Car.asked_phone)
def rejoinagain5(): begins_again((2448, 2200))                      # gone in the milliseconds before and after "CarPlay" is said: that is not the camera
def rejoinagain6(): begins_again((2452, 2200))
def rejoinagain7(): begins_again((2445, 0))                         # it may no more when it is asked, and says no: it is asked again


def rejoincall():
    begin = Car.begin; Car.begin = lambda: (begin(), Car.put(Car.CALLS + 0x224, 0x101C))      # one in the list
    there_before(); check("during a call it opens small, and the call is left alone", until(lambda: now_is("live", "pictureHeight") == (2, 480), 9000) and not Car.lib, (props, Car.lib))
    advance(5000); check("as long as it lasts", not Car.lib)
    Car.put(Car.CALLS + 0x224, 0x1000); check("after it the iPhone gets the full size", full_now() and Car.lib == ["stop", "start"], (props, Car.lib))


def rejoinlost():
    there_before(returns=False)
    check("the iPhone does not come back, and DiPO.exe gives it up: said", until(lambda: props["live"] == -5, 19000) and as_it_was() and Car.get(Car.SESSION) == 5, props)
    advance(9000); check("and nothing more is tried", Car.lib == ["stop", "start"], Car.lib)
    Car.unplug(); advance(1500); Car.connect(); check("with the cable it has the full size, and opens by itself", full_now(8000) and Car.size == (748, 856), (Car.size, props))


def rejoinself():
    there_before(by_itself=True); check("the car begins the next session itself: ours is not needed", full_now() and Car.lib == ["stop"], (Car.lib, props))


def rejoinpulled():
    there_before(stop_ms=3000); until(lambda: Car.lib == ["stop"], 5000); advance(300); Car.unplug(); advance(4000)
    check("the cable is pulled meanwhile: it is left at that", Car.lib == ["stop"] and as_it_was() and Car.get(Car.SESSION) == 1, (Car.lib, Car.get(Car.SESSION)))
    Car.connect(); check("and the iPhone opens in full when it is back", full_now(9000), props)


def rejoinend():
    there_before(stop_ms=15000); until(lambda: Car.lib == ["stop"], 5000); advance(100); end_it()      # longer than carplay_end() waits otherwise
    check("the program ends only when that session has begun", until(lambda: "exit 0" in the_log(), 30000) and 0 < the_log().find("next session is to begin") < the_log().find("exit 0"), the_log()[-600:])
    check("and all is as it was by then", picture_size() == Car.UNIT and told() == Car.UNIT[:4] and as_it_was() and u32(Car.QUEUE + 16) == 0, (picture_size(), told())); advance(4000)
    check("closed meanwhile: the iPhone has a session again, with the car's own size", Car.lib == ["stop", "start"] and Car.phone() and Car.size == (748, 480) and Car.at_start == [480], (Car.lib, Car.size, Car.at_start))


def rejoinyank():
    there_before(); until(lambda: "gone meanwhile" in the_log(), 9000); advance(6000)
    check("the cable is pulled right before the next session is to begin: DiPO.exe still knows that there is no iPhone", Car.get(Car.SESSION) == 1 and Car.lib == ["stop"] and as_it_was(), (Car.get(Car.SESSION), Car.lib))
    Car.connect(); check("and the iPhone opens in full when it is back", full_now(9000), props)


def rejoinlate():
    there_before(deaf_to_start=1); check("DiPO.exe misses the first word to begin: it is said once more", full_now(30000) and Car.lib == ["stop", "start"] and Car.notes == [2], (Car.lib, Car.notes, props))


def rejoinjam():
    """the menu has the queue for a long time just as the session is to end"""
    def taken(): Car.answers = False; w32(Car.QUEUE + 16, 2)
    start(before=lambda: (Car.has_code(), Car.connect())); place(4); taken(); press(2, 1); led = set()
    for i in range(36): advance(50); led.add((Car.get(Car.KEY), Car.get(Car.SESSION)))
    check("as long as the queue is not ours nothing is changed in DiPO.exe: the car's own keys work as always", led <= {(Car.BUTTON, 2), (Car.BUTTON, 4)} and not Car.lib and "session is to end" in the_log(), (led, Car.lib))
    w32(Car.QUEUE + 16, 0); Car.answers = True
    check("and then all goes its way", full_now(30000) and Car.lib == ["stop", "start"] and as_it_was(), (Car.lib, props))


def rejointired():
    there_before(stop_ms=60000); check("a session that does not end is given up", until(lambda: props["live"] == -5, 40000) and Car.lib == ["stop"] and as_it_was(), (props, Car.lib))
    advance(3000); press(2, 1); advance(1000); check("the page goes on saying what to do, also after a tap", props["live"] == -5 and not Car.says, (props, Car.says))
    advance(40000); check("later as well", Car.lib == ["stop"] and not Car.says, (Car.lib, Car.says))
    n = work["looks"]; advance(1000); n = work["looks"] - n; check("and DiPO.exe is not looked at more often than while waiting", n < 1000, n)      # one look is some 25 reads
    Car.unplug(); advance(1500); Car.connect(); check("with the cable it opens in full", full_now(9000), props)


def rejoinmark():
    put(HOME + "data\\rejoin-try"); there_before()
    check("the app ended in the middle of it: this time the iPhone is left as it is, and shown small", until(lambda: now_is("live", "pictureHeight") == (2, 480), 9000) and not Car.lib, (Car.lib, props))
    check("but only this once", not os.path.exists(real(HOME + "data\\rejoin-try")))


def rejoinmend():
    begin = Car.begin; Car.begin = lambda: (begin(), Car.put(Car.KEY, Car.STOP)); there_before()
    check("the app ended while DiPO.exe's pointer led to the stop: it is put right first", until(lambda: Car.get(Car.KEY) == Car.BUTTON, 200) and not Car.lib, hex(Car.get(Car.KEY)))
    check("and all works", full_now(), props)


def rejoinmend2():
    """the app ended while the pointer led to the start: DiPO.exe's note says that an iPhone is there, and there is none"""
    begin = Car.begin; Car.begin = lambda: (begin(), Car.put(Car.KEY, Car.START), Car.put(Car.SESSION, 4)); start(); place(4)
    check("both are put right", until(lambda: Car.get(Car.KEY) == Car.BUTTON, 200) and Car.get(Car.SESSION) == 2 and not Car.lib, (hex(Car.get(Car.KEY)), Car.get(Car.SESSION)))


KEPT = "this iPhone still has the full size"

def stillfull():
    """the app was closed and is opened again, while the iPhone stayed connected with the full size"""
    put(HOME + "data\\full-phone", struct.pack("<2I", Car.ID, Car.TOLD)); size = Car.phone_takes
    Car.phone_takes = lambda: (setattr(Car, "size", (748, 856)), size())
    there_before(); check("it is shown at once, without connecting anew", full_now(9000) and KEPT in the_log() and not Car.lib and picture_size() == Car.OURS, (Car.lib, props))
    closes(); check("and noted again", open(real(HOME + "data\\full-phone"), "rb").read() == struct.pack("<2I", Car.ID, Car.TOLD))


def notfull():
    put(HOME + "data\\full-phone", struct.pack("<2I", Car.ID, Car.TOLD)); there_before()
    check("the note was wrong: its picture shows it, and it connects once more", full_now() and KEPT in the_log() and Car.lib == ["stop", "start"], (Car.lib, props))


def ended_and_jammed(ms):
    """the menu has the queue for that long, from the moment on when the iPhone's session has ended"""
    there_before(); until(lambda: Car.lib == ["stop"], 5000); Car.answers = False; w32(Car.QUEUE + 16, 2); advance(ms)
    check("nothing is changed in DiPO.exe meanwhile", as_it_was_led() and Car.lib == ["stop"], (Car.get(Car.KEY), Car.lib))
    w32(Car.QUEUE + 16, 0); Car.answers = True


def as_it_was_led(): return Car.get(Car.KEY) == Car.BUTTON and Car.get(Car.SESSION) != 4


def beginjam():
    ended_and_jammed(6000); check("the menu had the queue for six seconds in between: the next session begins all the same", full_now(20000) and Car.lib == ["stop", "start"], (Car.lib, props))


def beginlost():
    ended_and_jammed(30000); advance(3000)
    check("for half a minute: it is said that the iPhone has to be connected again", props["live"] == -5 and "does not count" not in the_log(), props)
    Car.unplug(); advance(1500); Car.connect(); check("and that helps", full_now(12000), props)


def crossed():
    """the menu says something just as the queue is ours"""
    said, heard = Car.said, []; Car.said = lambda v: (heard.append((v, len(Car.lib))), said(v)); Car.crossed = True; there_before()
    check("its word is not lost, and the iPhone gets the full size", full_now(20000) and not Car.crossed and Car.lib == ["stop", "start"] and heard[0][1] == 0, (heard, Car.lib, props))


def rejoinendjam():
    """the app is closed when the iPhone's session has ended. The menu has the queue for a while then, and DiPO.exe misses two words: longer than carplay_end() waits otherwise"""
    there_before(deaf_to_start=2); until(lambda: Car.lib == ["stop"], 5000); Car.answers = False; w32(Car.QUEUE + 16, 2); advance(700); end_it()
    advance(5000); w32(Car.QUEUE + 16, 0); Car.answers = True
    check("the app ends, and the iPhone has a session again by then", until(lambda: "exit 0" in the_log(), 40000) and Car.lib == ["stop", "start"], (Car.lib, the_log()[-600:]))
    check("and only when the car has its own size back", Plane.size_then == (Car.UNIT, Car.UNIT[:4]) and as_it_was_led(), (Plane.size_then, picture_size(), told()))


def drawn_marks(): return sorted(f for f in os.listdir(real(HOME + "data")) if f.startswith("draw-"))
def rate_told(): return Car.get(Car.TOLD + 0x10), picture_size()[5]


def drawnwell():
    """60 a second and a thread that draws, on an IHU 3.0: tried first, and then so for good"""
    connected(); check("60 a second are asked for", rate_told() == (60, 60), rate_told()); live()
    check("while it is not known to go well there is a mark", drawn_marks() == ["draw-try"], drawn_marks()); advance(25000)
    check("after a while it is", drawn_marks() == ["draw-ok"], drawn_marks()); end_it(); check("and stays", drawn_marks() == ["draw-ok"], drawn_marks())


def drawncut():
    """the last run ended in the trial"""
    put(HOME + "data\\draw-try"); start(); place(4); advance(900); Car.connect(); advance(1200)
    check("this one does without: 30 a second", rate_told() == (30, 30) and drawn_marks() == ["draw-try-2"], (rate_told(), drawn_marks()))
    live(); advance(25000); check("and that is not taken for a success", drawn_marks() == ["draw-try-2"], drawn_marks())


def given_up_for(why):
    check(why + ": given up for good", until(lambda: "draw-old" in drawn_marks(), 60000) and drawn_marks() == ["draw-old"], drawn_marks()); advance(500)
    check("the next iPhone is asked for 30", rate_told() == (30, 30), rate_told())


def drawnturn(): connected(); live(); Plane.in_turn = True; given_up_for("the decoder has to wait for each picture"); check("CarPlay goes on", props["live"] == 2, props)
def drawnpile():
    connected(); live(); advance(25000); check("it had gone well", drawn_marks() == ["draw-ok"], drawn_marks())
    Plane.CALLS[6] = lambda *_: 15; given_up_for("the pictures pile up"); check("CarPlay goes on", props["live"] == 2, props)
def drawnfails(): connected(); live(); Plane.breaks, Plane.state = True, Plane.FAILED; given_up_for("the filters fail soon")


def drawnslower():
    """an earlier version of the app was open, and has asked for 30"""
    start(before=lambda: Car.put(Car.CLIENT + 0x160, 748, 856, 134, 153, 8, 30)); place(4); advance(900)
    check("now it is 60", now_is("car", "size") == (1, 2) and picture_size() == Car.OURS, (props, picture_size())); Car.connect(); advance(1200); live()


def otherphone():
    """the note is about another connection"""
    put(HOME + "data\\full-phone", struct.pack("<2I", Car.ID, Car.TOLD + 0x100)); there_before()
    check("it is not taken for this one's: the iPhone connects once more", full_now() and KEPT not in the_log() and Car.lib == ["stop", "start"], (Car.lib, props))


def stays_small(why):
    check(why + ": the iPhone is shown small", until(lambda: now_is("live", "pictureHeight") == (2, 480), 9000), props); advance(5000)
    check("and nothing was written for a reconnect", not Car.lib and not any(a in (Car.KEY, Car.SESSION) for a, _ in Car.written), Car.lib)


def rejoinoff():
    there_before(); stays_small("the app has not asked for it")


def rejoinother():
    begin = Car.begin; Car.begin = lambda: (begin(), Car.put(Car.KEY, Car.BUTTON + 4)); there_before()
    stays_small("DiPO.exe's pointer leads somewhere else than in the programs that were read"); check("and still does", Car.get(Car.KEY) == Car.BUTTON + 4)


def rejoinonce():
    size = Car.phone_takes; Car.phone_takes = lambda: (setattr(Car, "size", (748, 480)), size())
    there_before(); check("the iPhone comes back small all the same", until(lambda: Car.lib == ["stop", "start"], 9000) and until(lambda: now_is("live", "pictureHeight") == (2, 480), 15000), (Car.lib, props))
    advance(15000); check("it is shown like that, and not sent away again", Car.lib == ["stop", "start"] and now_is("live", "pictureHeight") == (2, 480) and as_it_was(), (Car.lib, props))


def rejoinring():
    """a call that the iPhone's list does not have, only the menu"""
    start(before=lambda: (Car.has_code(), Car.connect())); place(4); Car.menu(1); advance(300); press(2, 1); advance(8000)
    check("the menu says that there is a call: the iPhone is left as it is", not Car.lib and as_it_was(), Car.lib)
    Car.menu(Car.OTHER); check("after it, it gets the full size", full_now() and Car.lib == ["stop", "start"], (Car.lib, props))


def rejoincovered():
    """the display goes to something else, the camera for one, and the menu says nothing of it"""
    begin = Car.begin; Car.begin = lambda: (begin(), Car.put(Car.CALLS + 0x224, 0x101C))      # a call at first, or it would be done at once
    there_before(); until(lambda: now_is("live", "pictureHeight") == (2, 480), 9000); Plane.covered = True; advance(500)
    Car.put(Car.CALLS + 0x224, 0x1000); advance(6000); check("the iPhone is left as it is meanwhile", not Car.lib and as_it_was(), Car.lib)
    Plane.covered = False; check("and gets the full size afterwards", full_now() and Car.lib == ["stop", "start"], (Car.lib, props))


def rejoinpending():
    """the camera comes on right before the app has the iPhone's session ended"""
    start(before=lambda: (Car.has_code(), Car.connect(), Car.menu(Car.OTHER))); place(4); press(2, 1); advance(9000)
    check("its word is not wiped out, the iPhone is left as it is, and nothing is shown", Car.pended and not Car.wiped and Car.knows() and not Car.lib and not Plane.opened, (Car.pended, Car.wiped, Car.lib, Plane.opened))
    Car.menu(Car.OTHER); check("after it, it gets the full size", full_now() and Car.lib == ["stop", "start"], (Car.lib, props))


def rejoincamera():
    """the reversing camera is on when it could be done; and another time it comes in the middle of it"""
    start(before=lambda: (Car.has_code(), Car.connect())); place(4); Car.menu(0); advance(300); press(2, 1); advance(8000)
    check("while the camera is on the iPhone is left as it is, and nothing is shown or said", not Car.lib and not Car.says and not Plane.opened and as_it_was(), (Car.lib, Car.says, Plane.opened))
    Car.menu(Car.OTHER); check("after it the iPhone is to connect once more", until(lambda: Car.lib == ["stop"], 9000), (Car.lib, props))
    Car.menu(0); advance(12000)
    check("the camera comes meanwhile: the iPhone gets its session all the same, and nothing is put over the camera", Car.lib == ["stop", "start"] and Car.phone() and not Car.says and not Plane.opened and not any(Plane.places) and as_it_was(), (Car.lib, Car.says, Plane.places))
    Car.menu(Car.OTHER); check("and is shown in full when the camera has gone", full_now(8000) and Car.lib == ["stop", "start"], (Car.lib, props))


def show():
    connected()
    check("shown on the page: size and iPhone", now_is("car", "size", "live") == (2, 2, 0), props)
    check("only this run's log is there", sorted(os.listdir(real(HOME + "data\\out"))) == ["view-0001.log"])
    check("nothing is said to the unit unasked", not Car.says and not any(a < 0x200000 for a, n in Car.written), (Car.says, Car.written))
    live(); advance(20000)
    check("the unit is told once that CarPlay is on the screen, and its menu is not asked to switch", Car.says == [3] and not Car.asked_menu, (Car.says, Car.asked_menu))
    check("and still knows what the menu itself said", Car.get(Car.STATUS) == 6)
    check("the unit's player gets none of the large pictures, and goes on waiting", Car.played == 0 and Car.player == "waits" and Car.lost == 0, (Car.played, Car.player, Car.lost))
    n = len(Decoder.given)
    check("every picture reaches the decoder, whole and in order, also over the end of the ring", n > 1100 and Decoder.given == Car.sent[:n] and len(Car.sent) - n < 4, (n, len(Car.sent)))
    check("60 a second on the screen, in whole blocks for the decoder", drawn["n"] > 1100 and Decoder.ports[1][12:14] == [752, 864] and drawn[0x1909][:2] == (748, 856), (drawn["n"], Decoder.ports[1]))
    check("each picture is drawn as soon as it is decoded, not at the next look", len(late) > 1100 and max(late[5:]) < 1, (len(late), max(late), sum(late) / len(late)))
    area = (10, 56, 748, 856)
    check("touches are taken where the picture is", struct.unpack_from("<4I", Car.mem, Car.INPUT + 0xC) == area == struct.unpack_from("<4I", Car.mem, Car.THREAD + 0xF0))
    Car.touch(5, (110, 156), (110, 156)); advance(3); press(3, 1); advance(300)
    check("a short tap", Car.touches == [(1, 100, 100), (0, 100, 100)] and Car.fingers == [5], (Car.touches, Car.fingers))
    Car.touches.clear(); way = [(200 + 5 * i, 700 - 10 * i) for i in range(40)]
    Car.touch(5, *way); advance(25); press(3, 1); advance(600)
    check("a swipe of the same finger, from its very start, and nothing of the tap", Car.touches == [(int(i < 39), x - 10, y - 56) for i, (x, y) in enumerate(way)], Car.touches)
    Car.touches.clear(); press(3, 1); advance(1000); check("a press that the unit does not have does nothing", not Car.touches and len(Car.fingers) == 2)
    place(2); advance(1500)
    check("closed, the car takes the screen back, and the phone stops", Car.says == [3, 6] and Car.get(Car.SCREEN + 0x1C) == 0 and not Car.stream and Car.get(Car.STATUS) == 6, Car.says)
    check("the touches' place is as before", struct.unpack_from("<4I", Car.mem, Car.INPUT + 0xC) == (10, 424, 748, 480) and Decoder.freed == 1 and props["live"] == 0)
    place(4); check("back in full view it goes on by itself", until(lambda: props["live"] == 2, 5000) and Car.says == [3, 6, 3])
    os.makedirs(real("\\UH1")); place(3); advance(7000); advance(4000); check("nothing is written to a stick", not os.listdir(real("\\UH1")))
    check("DiPO.exe is called with both signals, and let go at once", not Car.waits and max(int(x) for x in re.findall(r"(?:done|taken in) after (\d+) ms", the_log())) < 20, re.findall(r".* after \d+ ms", the_log()))
    os.makedirs(real("\\UH2\\CarPlayV60-zaznam")); put("\\UH2\\CarPlayV60-zaznam\\view-0001.log", b"old" * 99999); advance(25000); check("nor to one with the folder for it while an iPhone is there", os.listdir(real("\\UH2\\CarPlayV60-zaznam")) == ["view-0001.log"] and os.path.getsize(real("\\UH2\\CarPlayV60-zaznam\\view-0001.log")) == 299997); Car.unplug(); advance(12000); check("but then: this log, once, with the speed", (t := open(real("\\UH2\\CarPlayV60-zaznam\\view-0001.log"), encoding="latin-1", newline="").read()) and len(t) > 2000 and the_log().startswith(t) and "large pieces" in t and re.search(r"\[delay\] a picture is decoded \d ms after it came \(at most \d+\), and drawn after \d ms", t) and re.search(r"\[speed\] a second: (59|60) came, (59|60) decoded, (59|60) drawn", t), t[-600:])
    advance(600)
    check("the player was let go", Car.player == "none")
    good = {bytes((7 * i + k) % 251 for i in range(748)) for k in range(251)}
    check("all pictures are whole, copied in either way", len(rows) > 2000 and all(row in good for row in rows), (len(rows), [i for i, row in enumerate(rows) if row not in good][:20]))
    into = [a for a in drawn["into"][::2]]
    check("the ways to draw are tried in turn, then one is kept", drawn["finished"] == 160 and the_log().count("[draw] from now on: ") == 1 and len(re.findall(r"\[draw\] (?:one texture|three in turn|three, waited for): 160 pictures", the_log())) == 3, (drawn["finished"], re.findall(r".*\[draw\].*", the_log())))
    check("shared memory is tried out after that. It is no faster here, so it goes back to the other way, without a gap", "the graphics read it as they should, order 0" in the_log() and "shared memory: 160 pictures" in the_log() and not drawn["shared"] and len(Share.seen) > 100 and not Share.failed and os.path.exists(real(HOME + "data\\share-bad")), (len(Share.seen), Share.failed, re.findall(r".*\[shared\].*", the_log())))
    check("three textures in turn: none is written that was used for the picture before", len(set(into)) == 3 and all(a != b for a, b in zip(into[-100:], into[-99:])), into[-10:])
    check("anti-aliasing is off, and as a picture was drawn it stays so", "samples" not in props and not os.path.exists(real(HOME + "data\\plain-try")), props)


def small():
    connected(first_size=False)
    check("an iPhone that was there before keeps its size, touches with it, and that is said", now_is("car", "size") == (2, 1) and picture_size() == Car.UNIT and told() == Car.OURS[:4], (props, told()))
    live((10, 56 + 188, 748, 480)); advance(200 * OLD)      # until there is a picture, touches are looked for five times a second
    Car.touch(9, (10, 244), (757, 723)); advance(3); press(3, 1); advance(200)
    check("touches count from the small picture's corner", Car.touches == [(1, 0, 0), (0, 747, 479)], Car.touches)
    check("the unit's player gets every picture of its own size", len(Car.sent) - Car.played < 2 and Car.player in ("waits", "reads"), (Car.played, len(Car.sent)))
    Car.unplug(); advance(1500)
    check("the iPhone is pulled out: now the size is set", now_is("car", "size", "live") == (1, 2, 0) and picture_size() == Car.OURS and Decoder.freed == 1 and Car.says == [3], (props, Car.says))
    Car.connect(); check("and comes back with the full size, shown at once", until(lambda: props["pictureHeight"] == 856, 6000) and drawn["at"] == place_of(10, 56, 748, 856), props)


def menu():
    connected()
    w32(Car.QUEUE + 8, 4, 0, 0); soon_done.append((now + 40, lambda: w32(Car.QUEUE + 8, 8, 0, 2))); soon_done.append((now + 90, lambda: w32(Car.QUEUE + 8, 0, 0, 0)))
    live(); advance(1000)
    for name, first, wait in (("the reversing camera", 0, 5000), ("a call", 1, 3000), ("a message over the picture", 5, 2000))[:2 if OLD else 3]:      # a 3.0 has no number for a message
        n, freed = len(Car.says), Decoder.freed; Car.menu(first)
        if OLD: check(name + ": our picture is away at once, and the filters with it", until(lambda: Decoder.freed == freed + 1, 400), Decoder.freed)
        advance(wait)
        check(name + ": nothing is said, only \"CarPlay\" is noted", len(Car.says) == n and Car.get(Car.STATUS) == (5 if first == 5 else 3), (Car.says, Car.get(Car.STATUS)))
        Car.menu(Car.OTHER); given = len(Decoder.given); advance(4000)
        check("and after it the picture comes back", Car.says[n:] == [3] and len(Decoder.given) > given + 60 and Decoder.given[-1] in Car.sent[-3:], (Car.says[n:], len(Decoder.given) - given))
    Car.car_takes(0); advance(1500)
    check("the phone gives the screen back: the page is there again", props["live"] == 0 and Car.says[-1] == 3 and Decoder.freed == (3 if OLD else 1), (props, Car.says))
    advance(5000); check("and it stays", props["live"] == 0 and not Car.stream)
    live(); Car.menu(3); place(2); advance(1500)
    check("the unit's own CarPlay view comes: nothing is said against it", Car.says[-1] == 3 and Car.get(Car.STATUS) == 3 and Car.stream, Car.says)
    check("the menu was never asked to switch", not Car.asked_menu)


def jam():
    Car.plays = False
    connected(first_size=False); live((10, 56 + 188, 748, 480)); advance(30000)
    check("a player that does not read does not hold up the picture", len(Decoder.given) > 850 and Decoder.given == Car.sent[:len(Decoder.given)] and Car.lost < 3, (len(Decoder.given), len(Car.sent), Car.lost))
    check("said once", the_log().count("the ring is emptied") == 1)


def silent():
    Car.answers = False
    connected(); press(2, 1)
    check("DiPO.exe does not answer", until(lambda: props["live"] == -2, 8000), props)
    check("the screen's owner is as before, and the queue is free", Car.get(Car.SCREEN + 0x1C) == 0 and u32(Car.QUEUE + 16) == 0)
    advance(5000); check("it is not tried again by itself", the_log().count("the car has the screen: " if OLD else "asking the phone") == 1)      # a 3.0 is not even asked, as DiPO.exe did not take the first call


def nothing():
    Car.phone_sends = False
    connected(); press(2, 1)
    check("the phone sends nothing: three tries, then it is said", until(lambda: props["live"] == -3, 60000) and Car.says == [3, Car.OTHER] * 3, (props, Car.says))
    check("no decoder was asked for", Decoder.comp == 0)


def gone():
    connected(); live(); Car.lives = False; running.remove("DiPO.exe"); advance(3000)
    check("DiPO.exe ends", now_is("car", "live") == (0, 0) and Decoder.freed == 1, props)
    if OLD: check("the picture has lost its place before the filters go", Plane.at_close is None, Plane.at_close)
    Car.lives = True; running.insert(2, "DiPO.exe"); Car.stop(); Car.begin(); Car.connect()
    check("and is found again", until(lambda: props["car"] == 2 and props["size"] == 0, 5000), props)


def stale():
    connected(); Car.mem[Car.ASK_NOT] = 0; Car.menu(3); advance(2000)
    check("the unit's own CarPlay view has the picture", Car.stream and Car.asked_menu)
    n = len(Car.says); press(2, 1)
    check("the menu never said that it is gone: the picture is asked for anew, as it has no beginning", until(lambda: props["live"] == 2, 40000) and Car.says[n:] == [3, Car.OTHER, 3], (props, Car.says))


def back():
    start(); Car.put(Car.CLIENT + 0x160, *Car.OURS); Car.connect(); advance(700); place(4); advance(500)
    check("the app ended meanwhile, and the iPhone has the full size", now_is("car", "size") == (2, 2), props)
    live()
    check("the menu does not switch to the unit's own CarPlay", len(Car.asked_phone) == 1 and not Car.asked_menu)


def busy():
    connected(); Car.slow = 9000; press(2, 1)
    check("DiPO.exe has something else to do for nine seconds", until(lambda: props["live"] == -2, 8000), props)
    advance(9000); Car.menu(2); advance(3000)
    check("late as it is, it does not ask the phone any more, and the unit's own CarPlay does not come up", not Car.asked_phone and not Car.asked_menu and Car.get(Car.SCREEN + 0x1C) == 0, (Car.asked_phone, Car.says))
    Car.busy = now + 9000; press(2, 1)
    check("nor when it does not even take the call", until(lambda: props["live"] == -2, 8000), props)
    advance(9000); Car.menu(Car.OTHER); advance(3000); check("again nothing comes up", not Car.asked_phone and not Car.asked_menu)
    live()


def lateend():
    """DiPO.exe has much to do as the app is closed, and takes in late that something else is on the screen"""
    connected(); live(); advance(1000); Car.slow = 600
    timers.clear(); threads.append(gui); gui.wake, gui.then = now, lambda: 0
    check("the program ends", until(lambda: "exit 0" in the_log(), 5000), the_log()[-300:]); check("but only once the decoder is closed", Decoder.freed == 1, the_log()[-600:])


def leftcall():
    """the app went down between DiPO.exe's answer and the end of that call: DiPO.exe waits without a limit, and no iPhone comes any more. The app's next start lets it go"""
    def left(): w32(Car.QUEUE + 16, 4); Car.signalled = False; Car.waits = True
    start(before=left); check("the next start ends that call", u32(Car.QUEUE + 16) == 0 and not Car.waits and "whose caller is gone" in the_log(), (u32(Car.QUEUE + 16), Car.waits))
    place(4); advance(900); Car.connect(); advance(1200); live()


def leftcallnot():
    """a call of the menu's that is at work as the app starts is its own affair"""
    def ends(): w32(Car.QUEUE + 16, 0); Car.signalled = True
    def at_work(): w32(Car.QUEUE + 16, 4); Car.signalled = False; Car.waits = True; soon_done.append((now + 1200, ends))
    start(before=at_work); check("it is left alone, and ends by itself", "whose caller is gone" not in the_log() and not Car.waits); place(4); advance(900); Car.connect(); advance(1200); live()


def lastcall():
    """the app is closed while DiPO.exe has no time for as long as a call waits for its answer: the call has to be taken back before the program is gone"""
    connected(); live(); advance(1000); Car.busy = now + 4000; timers.clear(); threads.append(gui); gui.wake, gui.then, then = now, lambda: 0, now
    while gui in threads and now - then < 20000: advance(1)
    took = now - then
    for x in (threads, pending, born): x.clear()                               # they are gone with it
    advance(20000); check("DiPO.exe does not wait for a program that is gone", not Car.waits and u32(Car.QUEUE + 16) == 0, (Car.waits, u32(Car.QUEUE + 16)))
    check("and the end takes no longer than it may", took < 5500, took)


def secondchance():
    """DiPO.exe could not be written once, and is started anew by the unit"""
    start(); place(4); Car.writable = False; Car.put(Car.CLIENT + 0x160, *Car.UNIT); press(1, 1); advance(1500); check("it is out of reach", props["car"] == -1, props)
    Car.lives = False; running.remove("DiPO.exe"); advance(3000); Car.lives = Car.writable = True; running.insert(2, "DiPO.exe"); Car.begin()
    check("the next one is not", until(lambda: props["car"] == 1, 8000), props); press(1, 1); advance(1000); check("and gets the size", picture_size() == Car.OURS, picture_size())


def fullline():
    """a line of the log that is full before a number's turn comes"""
    start(arguments=" " + "x" * 1500); check("the program goes on", now_is("car") == (1,), props)


def stopcopy():
    """CarPlay is stopped while a picture is being copied out of the decoder's buffer"""
    connected(); live(); advance(2500); Held.wanted = True; check("one is being copied", until(lambda: Held.at, 2000)); press(2, 0); advance(1500)
    check("its buffer goes only after that", Decoder.freed == 1 and not Held.at and not Held.gone, (Decoder.freed, Held.at, Held.gone))


def swapped():
    """one iPhone is still connecting as the app leaves the screen, and another one is as it comes back"""
    def connects(): Car.connect(); soon_done.clear(); Car.hum(); Car.put(Car.SESSION, 3)
    connected(first_size=False); Car.unplug(); advance(1500); press(2, 1); n = len(Car.says); connects(); advance(1000); check("the first one is waited for", len(Car.says) == n and props["live"] == 1, (Car.says[n:], props))
    place(2); advance(500); Car.unplug(); advance(7000); connects(); advance(200); place(4); press(2, 1); advance(2000)
    check("the second one is not asked at once either", len(Car.says) == n, Car.says[n:]); advance(5000); check("but after five seconds", len(Car.says) > n, Car.says[n:])


def leave():
    connected(); live()
    timers.clear(); threads.append(gui); gui.wake, gui.then = now, lambda: 0; advance(3000)
    check("the page is ended: the next iPhone gets the car's own size", picture_size() == Car.UNIT and told() == Car.UNIT[:4], (picture_size(), told()))
    check("and the program does end", "exit 0" in the_log() and gui not in threads)
    check("no mark is left", not os.path.exists(real(HOME + "data\\full-try")))


def own():
    connected(); Car.mem[Car.ASK_NOT] = 0; Car.menu(3); advance(3000)
    check("the unit's own CarPlay view asks for the large picture: its player gets none of it", Car.stream and len(Car.sent) > 50 and Car.played == 0 and Car.player == "waits", (len(Car.sent), Car.played, Car.player))


def faster():
    connected(); signal = Car.signal

    def first():
        Car.signal = signal
        if Car.player == "waits": Car.player = "reads"; soon_done.append((now + .5, Car.play))
        else: signal()
    Car.signal = first; live(); advance(5000)
    check("the unit's player is faster once and fails: the picture stays all the same", Car.player == "failed" and drawn["n"] > 100 and Car.lost == 0, (Car.player, drawn, Car.lost))


def tap(x=300, y=400, told=True):
    Car.touches.clear(); Car.touch(1, (x, y), (x, y)); advance(3)
    if told: press(3, 1)
    advance(700); return Car.touches == [(1, x - 10, y - 56), (0, x - 10, y - 56)]


def clock():
    global now
    connected(); live(); got = []
    for wait in (1, 30000, 34000, 40000, 66000, 100, 20000, 131000): now += wait; advance(300); got.append(tap())      # skipped, not run through
    check("taps arrive at any time, though the unit's touch times begin anew every 65.5 seconds", all(got), got)
    place(3); advance(1500); place(4); until(lambda: props["live"] == 2, 5000); advance(100); check("and after the home screen", tap())
    Car.unplug(); advance(1500); Car.connect(); advance(1500); press(2, 1); until(lambda: props["live"] == 2, 5000); advance(200 * OLD); check("and after the iPhone was unplugged", tap())


def swipes():
    connected(); live(); advance(500); named = lambda: len(Car.fingers)
    way = [(600 - 10 * i, 500) for i in range(40)]; Car.touch(1, *way); advance(1000)
    check("a swipe that the page is not told of arrives whole, and once", Car.touches == [(int(i < 39), x - 10, y - 56) for i, (x, y) in enumerate(way)] and named() == 1, Car.touches)
    check("a tap that the page is not told of does not: it may be the unit's own", not tap(told=False) and named() == 1, Car.touches)
    Car.touch(1, *[(700, 20 + 10 * i) for i in range(40)]); advance(1000)
    check("nor a swipe that comes in from outside the picture", named() == 1, Car.touches)
    advance(5000); press(3, 1); advance(1000)
    check("and those are not passed on later", named() == 1, Car.touches)
    check("then a tap as ever", tap())
    said = re.findall(r"\[touch\] finger .*", the_log())
    check("the log, which other apps can read, does not tell where a finger was", said and not any(re.search(r"\d,\d", s) for s in said), said)


def pinch_on(first=False):
    Dim.begin(); start(before=lambda: first and Car.connect()); place(4); advance(900); Dim.server(); advance(300)
    check("off: nothing is put into the library", u32(Dim.SERVER + 0x1C) == Dim.LIB + Dim.at["copy"] and Dim.room_at == Dim.ROOM and now_is("pinch") == (0,), props)
    if first: Dim.hello(); check("the library as it is", Dim.ask_info() == Dim.OWN[:Dim.at["own_bytes"]])
    press(6, 2); advance(500)
    if STORY != "pinchother": check("on: it is in the library's server", u32(Dim.SERVER + 0x1C) >= Dim.ROOM and u32(Dim.SERVER + 0x24) >= Dim.ROOM, props)


def pinch_phone():
    """an iPhone, up to its picture. Gives how the touch screen was described to it"""
    Dim.hello(); said = Dim.ask_info(); Car.connect(); advance(1200); live(); advance(500); Dim.reports.clear(); Car.touches.clear()
    check("the code that was put there never left its own memory and the library's", not Dim.strayed, Dim.strayed[:5]); return said


def two(first, other, told=True):
    """two fingers, ten milliseconds from point to point; each has let go with its last one"""
    Dim.reports.clear(); Car.touches.clear(); Car.touch(1, *first); soon_done.append((now + 40, lambda: Car.touch(2, *other))); advance(3)
    if told: press(3, 1)
    advance(10 * max(len(first), len(other)) + 600); return Dim.heard()


def fields(b):
    """a touch screen's description, as far as it is needed: for each finger what its report has, in bits"""
    fingers, at, bits, used = [], 0, 0, []
    while at < len(b):
        n = b[at] & 3; tag, v = b[at] & 0xFC, int.from_bytes(b[at + 1:at + 1 + n], "little"); at += 1 + n
        if tag == 0x08: used.append(v)
        elif tag == 0xA0: fingers += [[]] if v == 2 else []; used = []
        elif tag == 0x74: bits = v
        elif tag == 0x80: fingers[-1] += [(used[0] if used else 0, bits)]; used = used[1:]
    return fingers


def pinch():
    pinch_on(); said = pinch_phone()
    one = [(0x38, 8), (0x33, 1), (0, 7), (0x30, 16), (0x31, 16)]; check("the iPhone is told of two fingers, each with number, touch, x and y", fields(said) == [one, one], fields(said))
    check("and the page says so", until(lambda: props["pinch"] == 3, 1000), props)
    a, b = [(300 - 3 * i, 500) for i in range(50)], [(400 + 3 * i, 520 + i) for i in range(50)]; got = two(a, b); both = [g for g in got if g[1][0]]
    check("two fingers that move apart arrive, both in the same report", len(got) == 50 and len(both) >= 45, (len(got), len(both)))
    off = [max(abs(g[0][1] - (a[i][0] - 10)), abs(g[1][1] - (b[i - 4][0] - 10)), abs(g[1][2] - (b[i - 4][1] - 56))) for i, g in enumerate(got) if g[1][0]]      # the second one came four steps later
    check("each where it is at that very step", max(off) <= 1, off)
    check("both let go together", got[-1][0][0] == got[-1][1][0] == 0, got[-1])
    got = two([(300, 300 + 5 * i) for i in range(30)], [(2, 2)] * 30)      # the other one is outside the picture
    check("one finger arrives as one, whatever is outside the picture", [g[0] for g in got] == [(int(i < 29), 290, 244 + 5 * i) for i in range(30)] and not any(g[1][0] for g in got), got[:3])
    check("then a tap", tap()); n = len(Dim.reports); check("in the same form", all(len(r) == 12 for r in Dim.reports) and n)
    press(6, 1); advance(300); check("turned off: this iPhone keeps two until it has gone", now_is("pinch") == (0,) and fields(Dim.ask_info()) == [one, one] and tap() and len(Dim.reports[-1]) == 12)
    got = two([(300, 500 + i) for i in range(30)], [(400, 520 + i) for i in range(30)]); check("but the second one is not told any more", len(got) == 30 and not any(g[1][0] for g in got), got[:3])
    Car.unplug(); advance(1000); Dim.listens = False; Dim.server(); advance(300)
    check("the next one is told of one, as ever, and has its reports as ever", pinch_phone() == Dim.OWN[:Dim.at["own_bytes"]] and tap() and [len(r) for r in Dim.reports] == [5, 5], Dim.reports)
    press(6, 2); advance(300); check("on again: this one has to be connected again", until(lambda: props["pinch"] == 2, 7000), props); check("and is not told otherwise meanwhile", Dim.ask_info() == Dim.OWN[:Dim.at["own_bytes"]] and tap() and len(Dim.reports[-1]) == 5)
    check("nothing of the library's is let go too often", all(v[1] >= 0 for v in Dim.things.values()))


def pinchpulled():
    """the iPhone is unplugged during a touch with two fingers: what DiPO.exe's pointers lead to is gone, one after the other, while a report is on its way. A place that is not there ends the emulated program, as it would DiPO.exe"""
    pinch_on(); pinch_phone(); GONE = 0x0DEAD000; client = Dim.LIB + Dim.at["client"]
    Car.touch(1, *[(300, 500)] * 60); soon_done.append((now + 40, lambda: Car.touch(2, *[(400, 520)] * 56))); advance(3); press(3, 1); advance(150); check("two fingers are there", Dim.heard()[-1][1][0] == 1, Dim.heard()[-1:])
    places = [("the library's client", None, 0), ("its settings", Car.CLIENT + Car.AT_SETTINGS, GONE), ("the thread for touches", Car.INPUT + 8, 0), ("its memory", Car.INPUT + 8, GONE), ("the list of touches", Car.THREAD + 0x108, GONE), ("its end", Car.THREAD + 0x108, (GONE, GONE + 40)), ("all touches", Car.THREAD + 0x108, (Car.LIST, Car.LIST))]
    for name, at, v in places:
        v = v if isinstance(v, tuple) else (v,); was = u32(client) if at is None else [Car.get(at + 4 * i) for i in range(len(v))]
        w32(client, 0) if at is None else Car.put(at, *v)
        Dim.reports.clear(); Dim.finger(1, 290, 444)
        w32(client, was) if at is None else Car.put(at, *was)
        got = Dim.heard(); check("%s: gone, and the first finger arrives as ever" % name, len(got) == 1 and got[0][0] == (1, 290, 444), got)
    advance(1200); check("then two fingers as before", any(g[1][0] for g in two([(300, 500 + i) for i in range(30)], [(400, 520 + i) for i in range(30)]))); check("and a tap", tap())
    end_it(); check("the app has ended: where the picture is is known in the library all the same", "exit 0" in the_log())


def pinchuntied():
    """the library's touch screen belongs to no connection as the iPhone asks: it hears of one finger, touches go on, and the log says why"""
    pinch_on(); Dim.hello(); w32(Dim.TOUCH + Dim.at["context"], 0); own = Dim.OWN[:Dim.at["own_bytes"]]
    check("it is told of one finger", Dim.ask_info() == own); advance(500)
    check("the log says what was missing", "not tied to this connection" in the_log(), the_log()[-300:])
    check("the next connection is as it should be, and has two", len(fields(pinch_phone())) == 2)


def pinchlate():
    pinch_on(first=True); press(2, 1); check("its picture comes", until(lambda: props["live"] == 2, 6000), props); check("an iPhone that was there before is to be connected again", until(lambda: props["pinch"] == 2, 8000), props)
    check("it has its one finger as ever", tap(400, 500) is not None and [len(r) for r in Dim.reports] == [5, 5], Dim.reports)
    Car.unplug(); advance(1000); Dim.listens = False; Dim.server(); advance(300); check("the next connection has two", len(fields(pinch_phone())) == 2 and until(lambda: props["pinch"] == 3, 1000), props)


def pinchother():
    pinch_on(); check("another DipoClient.dll is not touched", now_is("pinch") == (-1,) and Dim.room_at == Dim.ROOM and u32(Dim.SERVER + 0x1C) == Dim.LIB + Dim.at["copy"], props)
    check("and touches go on as ever", pinch_phone() == Dim.OWN[:Dim.at["own_bytes"]] and tap())


def together():
    """two fingers that go to the side together are the iPhone's, like any others: both arrive to the end, and the page stays"""
    pinch_on(); pinch_phone()
    for way in (1, -1):
        got = two([(400 + way * 8 * i, 500) for i in range(40)], [(300 + way * 8 * i, 560) for i in range(40)]); both = [g for g in got if g[1][0]]
        check("both arrive, all the way", len(got) == 40 and len(both) >= 34 and all(g[0][0] for g in got[:-1]) and got[-1][0][0] == got[-1][1][0] == 0, (len(got), len(both), got[-2:]))
    check("full view stays, and a tap arrives", props["layoutState"] == 4 and props["live"] == 2 and tap(), props)


def otherleft():
    """one of two fingers lets go: the other one, still moving, is no swipe of its own"""
    connected(); live(); advance(500); Car.touch(1, *[(300, 400)] * 20); soon_done.append((now + 40, lambda: Car.touch(2, *[(500 - 5 * i, 600) for i in range(60)]))); advance(3); press(3, 1); advance(1500)
    check("the first one arrives, and nothing else", Car.fingers == [1] and Car.touches == [(1, 290, 344)] * 19 + [(0, 290, 344)], (Car.fingers, len(Car.touches)))
    way = [(600 - 10 * i, 500) for i in range(40)]; Car.touches.clear(); Car.touch(3, *way); advance(1000); check("the next swipe does", Car.touches == [(int(i < 39), x - 10, y - 56) for i, (x, y) in enumerate(way)], Car.touches); check("and a tap", tap())


def ghost():
    """the frame around the screen gives "up, in the corner" for a number of its own all the time, as one car's did (sanchoo1, volvo-sensus-lab): every touch arrives all the same"""
    connected(); live(); advance(500); named = lambda: len(Car.fingers)
    def noise(ms, streams=4):
        for k in range(streams): soon_done.append((now + 2.5 * k, lambda: Car.touch(4, *[(5, 20)] * (ms // 10))))
    noise(1000); advance(1000); check("the noise alone is no touch", named() == 0 and not Car.touches, Car.touches)
    got = []
    for k in range(20): noise(700); advance(37 + k); got.append(tap(100 + 30 * k, 200 + 30 * k))
    check("twenty taps out of twenty", all(got) and set(Car.fingers) == {1}, got)
    way = [(600 - 10 * i, 500) for i in range(40)]; whole = [(int(i < 39), x - 10, y - 56) for i, (x, y) in enumerate(way)]
    for told in (True, False):
        advance(1500); noise(1500); Car.touches.clear(); advance(50); n = named(); Car.touch(1, *way); advance(3)
        if told: press(3, 1)
        advance(1000); check("a swipe arrives whole, and once, the page %s" % ("told" if told else "not told"), Car.touches == whole and named() == n + 1, (named() - n, Car.touches))
    advance(1500); noise(1500); n = named(); Car.touches.clear(); Car.touch(1, *[(700, 20 + 10 * i) for i in range(40)]); advance(1000)
    check("one that comes in from outside the picture does not", named() == n, Car.touches)
    for streams in (0, 1, 4):
        advance(1500); noise(2500, streams); n = named(); Car.touches.clear(); Car.touch(1, *[(700, 20 + 5 * i) for i in range(160)]); advance(1800)
        check("nor when it goes on for longer than the unit remembers, noise %d" % streams, named() == n and not Car.touches, (named() - n, len(Car.touches)))
        Car.touches.clear(); Car.touch(1, *[(700, 20 + 5 * i) for i in range(60)]); soon_done.append((now + 700, lambda: Car.touch(1, *way))); advance(1500)
        check("and a swipe right after it arrives whole", Car.touches == whole and named() == n + 1, (named() - n, len(Car.touches)))
    advance(1500); noise(2000); n = named(); Car.touches.clear(); Car.touch(1, *[(300, 400)] * 20); soon_done.append((now + 40, lambda: Car.touch(2, *[(500 - 5 * i, 600) for i in range(60)]))); advance(3); press(3, 1); advance(1500)
    check("one of two fingers lets go: the other one is no swipe of its own", named() == n + 1 and Car.touches == [(1, 290, 344)] * 19 + [(0, 290, 344)], (named() - n, len(Car.touches)))
    advance(1500); check("and without the noise a tap as ever", tap())


def oldtouches():
    """DiPO.exe keeps sixty touches that were not for the picture, and nobody touches the screen: they are not copied again and again"""
    connected(); live(); advance(500); Car.touch(1, *[(5, 20 + i) for i in range(70)]); advance(3000); check("it keeps sixty", Car.get(Car.THREAD + 0x10C) - Car.get(Car.THREAD + 0x108) == 1200)
    Car.copied.clear(); advance(1000); n = sum(x >= 100 and x % 20 == 0 for x in Car.copied)
    check("none of them is copied in a second", n == 0, "%d times, %d bytes in %d reads in all" % (n, sum(Car.copied), len(Car.copied))); print("       read: %d bytes in %d reads" % (sum(Car.copied), len(Car.copied)))
    way = [(600 - 10 * i, 500) for i in range(40)]; Car.touch(1, *way); advance(1000)
    check("a swipe is seen all the same, though the list was full, and arrives whole", Car.touches == [(int(i < 39), x - 10, y - 56) for i, (x, y) in enumerate(way)], Car.touches); check("then a tap", tap())


def broken():
    connected(); live(); advance(2000); Car.stop(); n = len(Car.sent); advance(300)
    check("the stream ends by itself: the page says that it asks again", props["live"] == 1 and props["pictureHeight"] == 0, props)
    check("and the picture is back soon, with touches", until(lambda: props["live"] == 2, 4000) and len(Car.sent) > n and tap(), props)
    Car.phone_sends = False; Car.stop(); advance(3000); Car.unplug(); advance(2000); Car.phone_sends = True; Car.connect()
    check("the iPhone's connection ends too: once it is back, so is the picture, without a tap", until(lambda: props["live"] == 2, 8000), props)


def early():
    begin = Car.begin
    Car.begin = lambda: (begin(), Car.put(Car.SESSION, 2))          # the first iPhone is just connecting, and has not been told a size
    start(); check("the full size is set at once, without a tap", picture_size() == Car.OURS, picture_size())
    Car.connect(); advance(1200); check("so the first iPhone after the unit's start has the full size", Car.size == (748, 856) and now_is("car", "size") == (2, 2), (Car.size, props))
    place(4); live()
    check("a mark says that it is being tried", os.path.exists(real(HOME + "data\\full-try")))
    advance(60000); check("and is gone after a minute", not os.path.exists(real(HOME + "data\\full-try")))


def again():
    put(HOME + "data\\full-try"); put(HOME + "data\\plain-try"); [put(HOME + "data\\out\\view-000%d.log" % i, b"run %d" % i) for i in (1, 4, 5)]; os.makedirs(real("\\UH3\\CarPlayV60-zaznam")); put(SHARED_LOGS + "\\view.log", b"the run before"); start(); advance(1000)
    check("the unit went down within a minute of the last start: the size is left alone", not Car.written and props["size"] == 0, Car.written)
    check("nothing was drawn without anti-aliasing at the last start: it is on, and stays so", props.get("samples") == 8 and os.path.exists(real(HOME + "data\\plain-try")), props)
    check("but only this once", not os.path.exists(real(HOME + "data\\full-try")))
    press(1, 1); advance(600); check("and a tap sets it", picture_size() == Car.OURS)
    advance(12000); to = real("\\UH3\\CarPlayV60-zaznam"); check("the logs that are kept go to the stick, the older ones too", sorted(os.listdir(to)) == ["view-000%d.log" % i for i in (4, 5, 6)] and open(to + "/view-0005.log").read() == "run 5", os.listdir(to))
    shared = {f: open(os.path.join(real(SHARED_LOGS), f), encoding="latin-1", newline="").read() for f in os.listdir(real(SHARED_LOGS))}; own = open(real(HOME + "data\\out\\view-0006.log"), encoding="latin-1", newline="").read()
    check("the folder that all apps share has the same lines, and the run before", sorted(shared) == ["view.1.log", "view.log"] and shared["view.1.log"] == "the run before" and shared["view.log"].startswith("==== ") and shared["view.log"].partition("\n")[2] == own, {f: t[:200] for f, t in shared.items()})


def tile():
    connected(); live(); advance(1000); place(3); drawn.pop("at", None); n = len(Decoder.given); advance(3000)
    check("on the home screen its lower part goes on, all over the tile and in the same scale", drawn.get("at") == place_of(8, 320, 748, 576) and abs(drawn["part"][1] - 576 / 856) < 1e-6 and now_is("live", "pictureHeight") == (2, 856), (drawn.get("at"), props))
    check("without a new beginning", Car.says == [3] and len(Decoder.given) > n + 150 and Decoder.freed == 0, (Car.says, len(Decoder.given) - n))
    fingers = len(Car.fingers); Car.touch(1, (300, 600), (300, 600)); advance(3); press(3, 1); advance(300)
    Car.touch(1, *[(300, 520 + 8 * i) for i in range(40)]); advance(500)
    check("no touch there is passed on: the unit turns its pages with them", len(Car.fingers) == fingers and not Car.touches, Car.touches)
    place(4); advance(1000); check("nor in full view later", len(Car.fingers) == fingers, Car.touches)
    check("full view has the full size, and touches", drawn["at"] == place_of(10, 56, 748, 856) and drawn["part"] == (1, 1) and tap() and Car.says == [3], (drawn["at"], Car.says))
    Car.menu(0); place(3); advance(2000); Car.menu(Car.OTHER); check("after the reversing camera it comes back in the tile too", until(lambda: Car.says == [3, 3], 5000), Car.says)
    place(2); advance(1500); check("closed, the car has its screen back", props["live"] == 0 and Car.says[-1] == 6 and Decoder.freed == 1, Car.says)
    place(3); advance(1500); Car.menu(3); advance(600); place(3); n = len(Car.says); advance(6000)
    check("in the tile nothing is said against the unit's own CarPlay view", len(Car.says) == n, Car.says[n:])


def smalltile():
    connected(first_size=False); live((10, 56 + 188, 748, 480)); place(3); drawn.pop("at", None); advance(1000)
    check("a picture of the car's own size is there as a whole", drawn.get("at") == place_of(8, 320, 748, 480) and drawn["part"] == (1, 1), drawn)


def connecting():
    connected(first_size=False); Car.unplug(); advance(1500); place(4 if OLD else 3); press(2, 1); n = len(Car.says)
    Car.connect(); soon_done.clear(); Car.hum(); Car.put(Car.SESSION, 3); advance(2000)
    check("an iPhone that is still connecting is not asked for its screen yet, and the page says that it is coming", len(Car.says) == n and now_is("car", "live") == (2, 1), (Car.says, props))
    Car.put(Car.SESSION, 4); Car.first_word(); check("once it is connected, it is", until(lambda: props["live"] == 2, 6000) and Car.says[n:] == [3] and not Car.asked_menu, (Car.says, props))
    Car.unplug(); advance(1500); Car.connect(); soon_done.clear(); Car.hum(); Car.put(Car.SESSION, 3); advance(1000); Car.unplug(); advance(1000)
    check("unplugged meanwhile: nothing is asked", now_is("car", "live") == (1, 0) and Car.says[n:] == [3], (props, Car.says))
    n = len(Car.says); Car.connect(); soon_done.clear(); Car.hum(); Car.put(Car.SESSION, 3); advance(7000)
    check("one that never gets further is asked after five seconds", Car.says[n:n + 1] == [3], Car.says[n:])


def lateword():
    Car.word_after = 2500; connected(first_size=False); Car.unplug(); advance(1500); place(4); press(2, 1); n = len(Car.says)
    Car.connect(); advance(2500); check("connected, but the iPhone's first word has not come: it is not asked", len(Car.says) == n and props["live"] == 1, (Car.says, props))
    check("it is as soon as that has come, and the unit's own page is not", until(lambda: props["live"] == 2, 3000) and Car.says[n:] == [3] and not Car.asked_menu, (Car.says, props, Car.asked_menu))
    Car.word_after = 1e9; Car.unplug(); advance(1500); n = len(Car.says); Car.connect(); advance(4500); check("one whose word never comes", len(Car.says) == n)
    check("is asked after five seconds", until(lambda: props["live"] == 2, 3000), props)


def replug():
    connected(); live(); advance(2000); Car.put(Car.SCREEN + 0x1C, 0); Car.stop(); advance(500); Car.unplug(); advance(2000)
    check("the iPhone is unplugged, and the page does not want its picture", props["live"] == 0, props); n = len(Car.says)
    Car.word_after = 900; Car.connect(); advance(750); press(2, 1); advance(300)      # as in a car: the page asks 0.45 seconds after it has connected
    check("the page asks before the iPhone's first word: it waits", len(Car.says) == n and props["live"] == 1, (Car.says[n:], props))
    check("and has the picture after that", until(lambda: props["live"] == 2, 3000) and Car.says[n:] == [3] and not Car.asked_menu, (Car.says[n:], Car.asked_menu, props))


def sametime():
    """the camera at the very moment that the phone is asked: before, between and after all that take() does"""
    connected(); live(); advance(2000)
    for name, first in (("camera", 0), ("a dark screen", 4)):
        for ms in range(0, 24, 2):
            Car.menu(6 if Car.get(Car.STATUS) != 6 else 2); n = len(Car.says)      # the car takes the screen: half a second later the phone is asked again
            until(lambda: len(Car.says) > n, 3000); advance(ms); Car.menu(first); advance(1500)
            quiet = not Car.stream; Car.menu(3); advance(3000)
            check("%s %d ms after the phone was asked" % (name, ms), quiet and not Car.asked_menu and Car.stream and props["live"] == 2 and Car.get(Car.SCREEN + 0x1C) == 3, (quiet, Car.asked_menu, props, Car.says[n:]))
    def half(first, owner): Car.car_takes(owner); Car.event(lambda: Car.put(Car.STATUS, first))      # DiPO.exe has done what belongs to the word, and notes it after our write
    for name, does in (("the camera's word is written over", lambda: Car.said(0)), ("a dark screen's word", lambda: Car.said(4)), ("the camera's word comes just after", lambda: half(0, 2))):
        for after in (3, 6):
            Car.menu(6 if Car.get(Car.STATUS) != 6 else 2); Car.between.append(does); until(lambda: not Car.between, 3000); advance(1500); quiet = not Car.stream
            Car.menu(after); advance(3000)
            check("%s; then %d" % (name, after), quiet and not Car.asked_menu and Car.stream and props["live"] == 2 and Car.get(Car.SCREEN + 0x1C) == 3, (quiet, Car.asked_menu, props, Car.get(Car.STATUS)))
    check("that is noticed", the_log().count("at the same moment") == 6, the_log().count("at the same moment"))


def rival():
    owned.append("CarPlayCoreOwner"); start(); place(4); press(1, 1); press(2, 1); advance(3000)
    check("next to another app on this core nothing is touched", now_is("car", "size", "live") == (-3, 0, 0) and not Car.written and not Car.says, (props, Car.written))
    owned.clear(); running.append("Lysview.exe"); advance(5000)
    check("nor next to Lysview, which does not know of the name", props["car"] == -3 and not Car.written, props)
    running.remove("Lysview.exe"); check("once it is gone, all is as ever", until(lambda: props["car"] == 1 and picture_size() == Car.OURS, 6000), props)


def other():
    start(); place(4); advance(300); Car.connect(); press(1, 1); press(2, 1); advance(3000)
    check("the page is told its number, to be reported", props.get("sum") and "is another one: %x." % (props["sum"] & 0xFFFFFFFF) in the_log(), props)
    check("another DiPO.exe is not touched", now_is("car", "size", "live") == (-2, 0, 0) and not Car.written and not Car.says, (props, Car.written))


def wrongplaces():
    start(); place(4); advance(300); Car.connect(); press(1, 1); press(2, 1); advance(3000)
    check("a DiPO.exe whose code does not use our places is not touched, though its sum is known", now_is("car", "size", "live") == (-2, 0, 0) and not Car.written and not Car.says and "it does not use %x" % Car.STREAM in the_log(), (props, Car.written))


def closed():
    start(); place(4); press(1, 1); press(2, 1); advance(3000)
    check("no way in", props["car"] == -1 and not Car.written, props)


def refused():
    start(); place(4); press(1, 1); advance(600)
    check("nothing can be written: said, and nothing more is tried", now_is("car", "size") == (-1, 0), props)
    Car.connect(); advance(700); press(2, 1); advance(3000); check("not by Show CarPlay either", not Car.says and props["live"] == 0)


def look_at(n):
    """the driver display beside what ffmpeg made of picture n, blurred to 16 x 12 dots of brightness: tests/data/map.txt"""
    at = Dim.shown(); s = Dim.screen(at); y = 40
    def light(x0, y0): b = [s[4 * ((y + y0 + j) * 640 + x0 + i):][:3] for j in range(0, 32, 4) for i in range(0, 40, 4)]; return sum((29 * p[0] + 150 * p[1] + 77 * p[2]) / 256 for p in b) / len(b)
    is_ = [light(x, r) for r in range(0, 384, 32) for x in range(0, 640, 40)]
    want = [int(v) for v in open(os.path.join(ROOT, "tests", "data", "map.txt")).read().splitlines()[n].split()]
    return max(abs(a - b) for a, b in zip(is_, want))


def map_on(rate, way=0, paired=1, typed=0, **more):
    Dim.begin(); start(); place(4); advance(300); Dim.server(); advance(500)
    check("off: nothing of the unit is touched for a map", not Dim.led and u32(Dim.SERVER + 0x1C) == Dim.LIB + Dim.at["copy"] and Dim.room_at == Dim.ROOM and now_is("dim", "dimRate") == (0, 0), props)
    if way: press(5, way)
    if typed: press(48, 1)
    press(4, rate); advance(600)
    check("on: it waits for the iPhone, and is in the library's server", now_is("dim", "dimRate") == (1, rate) and u32(Dim.SERVER + 0x1C) >= Dim.ROOM and u32(Dim.SERVER + 0x24) >= Dim.ROOM, props)
    Dim.connect(paired, **more); Car.connect()
    check("the code that was put there never left its own memory and the library's", not Dim.strayed, Dim.strayed[:5])
    screen = Dim.told["displays"][-1]
    check("the iPhone is told of a second screen, %d a second" % (15 if OLD else rate), len(Dim.told["displays"]) == 2 and (screen["widthPixels"], screen["heightPixels"], screen["maxFPS"], screen["features"]) == (640, 384, 15 if OLD else rate, 0), Dim.told)
    check("its type is said only where that was asked for: an iPhone on a cable is told what it was told in the car", screen.get("type") == (111 if typed else None) and now_is("dimTyped") == (typed,), screen)
    check("with its safe area, inside it", (v := screen["viewAreas"][0]) and v["safeArea"]["originXPixels"] + v["safeArea"]["widthPixels"] <= 640 and v["safeArea"]["originYPixels"] + v["safeArea"]["heightPixels"] <= 384 and screen["initialViewArea"] == 0, screen)
    check("and may ask for a map", Dim.told["extendedFeatures"] == ["altScreen", "viewAreas"] and Dim.features["enabledFeatures"] == ["altScreen", "viewAreas"], (Dim.told, Dim.features))
    check("the stream it asks for has an answer, and the middle screen's is left to the library", Dim.answer.get("streams") == [{"type": 111, "dataPort": 7011}], Dim.answer)


def map():
    if NEW:
        Dim.begin(); start(); place(4); Dim.server(); press(4, 60); advance(1500)
        check("with the other DiPO.exe there is no map yet: said, and nothing is touched", now_is("dim") == (-3,) and Dim.room_at == Dim.ROOM and not Dim.led, props)
        Car.connect(); advance(1500); live(); check("CarPlay itself goes on", props["live"] == 2); return
    map_on(60, pictures=100); advance(1200); live()
    check("the map is on the driver display", until(lambda: props["dim"] == 5, 3000) and Dim.on_ours(), (props, hex(Dim.shown())))
    until(lambda: Dim.given == 100, 9000); advance(400)
    check("decoded on the processor: the last picture is on show, as ffmpeg has it", look_at(99) < 4, look_at(99))
    lines = the_log().count("[video] picture "); check("not every picture of the map is noted", 0 < lines <= 66, lines)
    edges = Dim.screen(Dim.shown()); check("above and below it is black", not any(edges[i] for i in range(0, 640 * 40 * 4, 4)) and not any(edges[i] for i in range(640 * 424 * 4, len(edges), 4)))
    check("the car's own pictures were not drawn in", all(Dim.screen(a) == b"\x77" * (640 * 480 * 4) for a in Dim.CAR))
    FIRST, SECOND = (0, 1) if OLD else (0x220, 0x224); times = [t for t, a, _ in Dim.led if a == FIRST]
    if OLD: check("15 are drawn a second, never two within two of the display's pictures", len(times) >= 90 and min(b - a for a, b in zip(times[1:], times[2:])) >= 30, (len(times), min((b - a for a, b in zip(times, times[1:])), default=0)))
    else: check("up to 60 are drawn a second, never two within the display's own time", len(times) > 60 and min(b - a for a, b in zip(times, times[1:])) >= 15, (len(times), min((b - a for a, b in zip(times, times[1:])), default=0)))
    check("only the two addresses of the map's layer are written", {a for _, a, _ in Dim.led} == {FIRST, SECOND}, {hex(a) for _, a, _ in Dim.led})
    check("the iPhone is told once to show the map, and never asked for a whole picture", [c["type"] for c in Dim.commands] == ["showUI"], Dim.commands)
    check("nothing of the library's is left behind or let go too often", all(v[1] >= 0 for v in Dim.things.values()))
    check("the middle screen has its 60 a second all the while", re.search(r"\[speed\] a second: (59|60) came, (59|60) decoded, (59|60) drawn" if not OLD else r"\[speed\] a second: (59|60) came, \d+ decoded, (59|60) drawn", (advance(11000), the_log())[1]), the_log()[-900:])
    check("the log says what the map takes", re.search(r"\[map\] a second: \d+ came, \d+ ready, \d+ drawn", the_log()), the_log()[-900:])
    press(4, 0); advance(500)
    check("off: the driver display is the car's again, as it was", Dim.untouched() and Dim.pieces == 0 and now_is("dim") == (0,), (hex(Dim.shown()), Dim.pieces, props))
    check("CarPlay goes on", props["live"] == 2)



def resources():
    """everything that one connection could leave behind"""
    heap = sum(sizes.values())
    kinds = {}
    for f in files.values(): k = f if isinstance(f, str) else "file"; kinds[k] = kinds.get(k, 0) + 1
    return dict(heap=heap, blocks=len(sizes), handles=len(files), threads=len(threads), images=len(Share.images), textures=len(Share.textures), pieces=Dim.pieces, room=Dim.room_at, omx=int(bool(Decoder.use)), timers=len(timers), kinds=kinds)


def manytimes():
    """the iPhone is unplugged and plugged in ten times in one drive, each time at another moment: nothing adds up. After the first few the graphics read the decoder's own buffers, which takes a few things once"""
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); advance(1500); first = None; seen = []; TIMES = 10
    for i in range(TIMES):
        Dim.alive = i % 3 == 1; Car.unplug()
        if not Dim.alive: Dim.sent = []
        advance((40, 300, 1500, 5000)[i % 4]); Dim.alive = False; Dim.closed = False
        Dim.server(); advance(200); Dim.connect(); Car.connect()
        if i % 5 == 4: advance(700); Dim.alive = False; Car.unplug(); advance(900); Dim.closed = False; Dim.server(); advance(200); Dim.connect(); Car.connect()      # pulled again before its picture came
        press(2, 1)
        ok = until(lambda: props["live"] == 2 and props["dim"] == 5, 12000)
        if not ok: check("connection %d has both pictures" % (i + 2), False, (props["live"], props["dim"], the_log()[-1500:])); break
        advance(1500 + 130 * i); r = resources(); seen.append(r)
        if i == 5: first = r
    check("both pictures after each of them", len(seen) == TIMES); check("nothing adds up", all(seen[-1][k] <= first[k] for k in ("blocks", "handles", "threads", "images", "textures", "pieces", "room")), (first, seen[-1]))
    check("as many decoders were closed as opened, but the one that runs", Decoder.opened == Decoder.freed + 1 and Decoder.inits == Decoder.deinits + 1, (Decoder.opened, Decoder.freed, Decoder.inits, Decoder.deinits))


def after_bad(how):
    """the decoder fails while one connection lasts: the next has a picture again, and the library is cleared away as often as it was begun"""
    connected(); live(); advance(1500)
    Decoder.bad = how; Car.unplug(); advance(1000); Car.connect(); press(2, 1); advance(9000)
    Decoder.bad = ""
    for i in range(4):
        Car.unplug(); advance(1500); Car.connect(); press(2, 1)
        if until(lambda: props["live"] == 2, 9000): break
    check("%s: a later connection has a picture again (number %d)" % (how, i + 1), props["live"] == 2, (props, the_log()[-2500:]))
    check("and nothing of the bad one is left", Decoder.opened == Decoder.freed + 1 and Decoder.inits == Decoder.deinits + 1, (Decoder.opened, Decoder.freed, Decoder.inits, Decoder.deinits))
def badhandle(): after_bad("handle")
def badstate(): after_bad("state")
def badidle(): after_bad("idle")
def badbuffers(): after_bad("buffers")


def mapthreads():
    """the map is turned off and on: its threads leave nothing behind"""
    def turn(on): press(4, on); check("the map is " + ("on" if on else "off"), until(lambda: props["dim"] == (5 if on else 0), 4000), props); advance(600)
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); advance(500); n = sum(f == "thread" for f in files.values())
    for _ in range(4): turn(0); turn(60)
    left = sum(f == "thread" for f in files.values()); check("no handle more than before", left <= n, (n, left))


def mapchipfar():
    """0.7.0, after its review: the video chip together with the larger picture, which the page recommends it for"""
    map_on(30, way=1); advance(1200); until(lambda: props["dim"] == 5, 4000); press(35, 1); advance(400)
    anew(); check("the next connection hears of the larger display", of_the_screen() == FAR, of_the_screen())
    check("and the video chip decodes it: the map is there", until(lambda: props["dim"] == 5, 6000) and Decoder.use == "used" and Dim.on_ours(), (props, Decoder.use))
    n = len(Dim.led); advance(2000); check("0.8.1: 30 a second are asked for, as the chip has time for them, and drawn", Dim.told["displays"][-1]["maxFPS"] == 30 and 100 <= len(Dim.led) - n <= 130, (Dim.told["displays"][-1]["maxFPS"], len(Dim.led) - n))
    check("the log says what the iPhone was told", "[map] the iPhone has been told of the larger picture, 30 a second" in the_log())
    press(5, 0); advance(600); check("the processor chosen: the map that is there goes on", props["dim"] == 5 and Dim.told["displays"][-1]["maxFPS"] == 30, props)
    anew(); check("and the next connection is told 15 again, which is the processor's limit", of_the_screen() == FAR and Dim.told["displays"][-1]["maxFPS"] == 15 and until(lambda: props["dim"] == 5, 6000), (of_the_screen(), Dim.told["displays"][-1]["maxFPS"]))
    press(5, 1); advance(600); anew(); check("the chip once more: 30", Dim.told["displays"][-1]["maxFPS"] == 30 and until(lambda: props["dim"] == 5, 6000), Dim.told["displays"][-1]["maxFPS"])


def chip_far(*more, **how):
    """as after an earlier start: the map on, from the video chip, in the larger view"""
    Dim.begin(); [put(HOME + "data\\" + f) for f in ("dim-60", "map-chip", "map-far") + more]; start(); place(4); advance(300); Dim.server(); advance(800); Dim.connect(**how); Car.connect(); advance(1200)


def mapchipfarbad():
    """0.8.1: the larger picture at 30 a second, and the video chip cannot be had: the processor takes over, and from the next connection on it is 15. The next start begins with 15 as well"""
    calm = lambda: os.path.exists(real(HOME + "data\\map-far-calm")); rate = lambda: Dim.told["displays"][-1]["maxFPS"]
    Decoder.bad = "handle"; chip_far(pictures=20000)
    check("told of the larger picture at 30, and the processor takes over", of_the_screen() == FAR and rate() == 30 and until(lambda: props["dim"] == 5, 6000) and "decoding on the processor" in the_log() and not Decoder.use, (of_the_screen(), rate(), props))
    advance(500); check("remembered, said once, and the larger picture is not given up", calm() and the_log().count("comes 15 times a second from the next connection on") == 1 and props["dimFarSlow"] == 0, props)
    Decoder.bad = ""; anew(); check("the next connection: the larger picture, 15 a second, from the processor", of_the_screen() == FAR and rate() == 15 and until(lambda: props["dim"] == 5, 6000) and not Decoder.use, (of_the_screen(), rate(), props))
    press(5, 1); advance(600); check("the chip chosen anew: forgotten", not calm()); anew(); check("but not before the next start, as the processor still decodes", rate() == 15 and until(lambda: props["dim"] == 5, 6000), rate())


def mapchipfarkept():
    """0.8.1: that 30 a second did not do is there after the next start; the view or the way chosen anew tries them again"""
    calm = lambda: os.path.exists(real(HOME + "data\\map-far-calm")); rate = lambda: Dim.told["displays"][-1]["maxFPS"]
    chip_far("map-far-calm")
    check("the larger picture from the chip, 15 a second", of_the_screen() == FAR and rate() == 15 and until(lambda: props["dim"] == 5, 6000) and Decoder.use == "used", (of_the_screen(), rate(), props))
    press(35, 1); advance(400); check("the view chosen anew: forgotten, and this iPhone keeps what it has", not calm() and rate() == 15 and props["dim"] == 5, props)
    anew(); check("and the next one is told 30", of_the_screen() == FAR and rate() == 30 and until(lambda: props["dim"] == 5, 6000), rate())


def mapchipfarslow():
    """0.8.1: pictures of the larger map are lost again and again at 30 a second: first 15, and only if that is too much as well the usual size"""
    mark = lambda name: os.path.exists(real(HOME + "data\\" + name)); rate = lambda: Dim.told["displays"][-1]["maxFPS"]
    def again(): Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(pictures=200000); Car.connect(); advance(1200); until(lambda: props["dim"] == 5, 6000); advance(1500); Dim.answers = "map"
    chip_far(pictures=200000); until(lambda: props["dim"] == 5, 3000); advance(1500); Dim.answers = "map"
    check("the larger picture at 30", of_the_screen() == FAR and rate() == 30, (of_the_screen(), rate()))
    for _ in range(4): lose(); advance(4000)
    check("lost four times: 15 from the next connection on, said once, and the size stays", mark("map-far-calm") and not mark("map-far-slow") and props["dimFarSlow"] == 0 and the_log().count("at 30 a second is too much for this unit") == 1, props)
    check("the map that is there goes on", until(lambda: props["dim"] == 5, 3000) and Dim.on_ours(), props)
    again(); check("the next connection: the larger picture at 15", of_the_screen() == FAR and rate() == 15, (of_the_screen(), rate()))
    for _ in range(3): lose(); advance(4000)
    check("that is too much as well: the usual size", mark("map-far-slow") and props["dimFarSlow"] == 1, props); again(); check("at the usual rate", of_the_screen() == NEAR and rate() == 60, (of_the_screen(), rate()))


def maplow():
    """V60 0.7.2: a switch, off after installing: the iPhone is asked for a map 48 rows lower, so that the song's line has its room under a map that is not cut. From the next connection on"""
    map_on(60); advance(1200); check("as ever at first", until(lambda: props["dim"] == 5, 4000) and of_the_screen() == NEAR and now_is("dimLow") == (0,), (props, of_the_screen()))
    press(52, 1); advance(300); check("chosen: remembered, shown, said in the log, and this iPhone keeps what it has", os.path.exists(real(HOME + "data\\map-low")) and now_is("dimLow") == (1,) and "asked for a map of 336 rows" in the_log() and of_the_screen() == NEAR and props["dim"] == 5, props)
    Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(); Car.connect()
    check("the next connection is told 640 x 336, as many dots in a millimetre, and a place for the cards that is as much lower", until(lambda: props["dim"] == 5, 6000) and of_the_screen() == (640, 336, 115, 60, 96, 16, 448, 304), of_the_screen())
    Dim.alive = False; Car.unplug(); advance(1000); press(52, 0); advance(300); check("turned off: forgotten", not os.path.exists(real(HOME + "data\\map-low")) and now_is("dimLow") == (0,), props)
    Dim.server(); advance(200); Dim.connect(); Car.connect(); check("and the connection after that has the usual one", until(lambda: props["dim"] == 5, 6000) and of_the_screen() == NEAR, of_the_screen())


def mapadapter():
    """0.8, from the core's commit 4a2a447 (ppftt): an adapter for CarPlay without a cable may need the type of the second screen. A switch, off after installing."""
    map_on(30, typed=1); advance(1200)
    check("with the type the map comes as without", until(lambda: props["dim"] == 5, 4000), props)
    check("remembered, and the log says it", os.path.exists(real(HOME + "data\\map-type")) and "the second screen is said with its type" in the_log(), the_log()[-400:])
    Dim.alive = False; Car.unplug(); advance(1000); press(48, 0); advance(300)
    check("turned off: forgotten", not os.path.exists(real(HOME + "data\\map-type")) and now_is("dimTyped") == (0,), props)
    Dim.server(); advance(200); Dim.connect(); Car.connect(); check("the next connection has the map again", until(lambda: props["dim"] == 5, 6000), props)
    check("and its second screen is told without a type", len(Dim.told["displays"]) == 2 and "type" not in Dim.told["displays"][-1], Dim.told["displays"][-1])
    press(48, 1); advance(300); Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(); Car.connect()
    check("turned on while the map is on: the connection after that is told the type", until(lambda: props["dim"] == 5, 6000) and Dim.told["displays"][-1].get("type") == 111, Dim.told["displays"][-1])


def mapchip():
    map_on(30, way=1); advance(1200)
    check("decoded by the video chip instead", until(lambda: props["dim"] == 5, 4000) and Decoder.use == "used", props)
    n = len(Dim.led); advance(2000); check("30 a second are drawn", 100 <= len(Dim.led) - n <= 130, len(Dim.led) - n)      # two addresses each
    Dim.alive = False; Car.unplug(); advance(1000)
    check("unplugged: the car has its display back", Dim.untouched() and now_is("dim") == (1,), props)
    Dim.server(); advance(200); Dim.connect(); Car.connect(); check("the next connection has the map again", until(lambda: props["dim"] == 5, 6000), props)


def mapchipbad(how="handle"):
    """the video chip is wanted for the map and cannot be had: the processor decodes it, in the same connection, and the choice is kept"""
    Decoder.bad = how; map_on(30, way=1, pictures=100); advance(1200)
    check("the map is there all the same, from the processor", until(lambda: props["dim"] == 5, 6000) and "decoding on the processor" in the_log() and not Decoder.use and Decoder.inits == Decoder.deinits, (props, Decoder.use, Decoder.inits, Decoder.deinits, the_log()[-1500:]))
    until(lambda: Dim.given == 100, 9000); advance(400); check("and whole", look_at(99) < 4, look_at(99))
    check("the choice stays for the next start", os.path.exists(real(HOME + "data\\map-chip")) and now_is("dimChip") == (1,), props)
    Decoder.bad = ""; Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(); Car.connect()
    check("the next connection has the map too, and the chip is left alone", until(lambda: props["dim"] == 5, 6000) and not Decoder.use, (props, Decoder.use))


def mapchipbuffers(): mapchipbad("buffers")


def mapchipstops():
    """the video chip stops in the middle, again and again"""
    map_on(30, way=1); advance(1200); check("decoded by the video chip", until(lambda: props["dim"] == 5, 4000) and Decoder.use == "used", props)
    Decoder.bad = "state"; check("after the second time the processor takes over", until(lambda: "decoding on the processor" in the_log(), 60000), the_log()[-1500:])
    check("the map comes back", until(lambda: props["dim"] == 5, 9000), (props, the_log()[-1500:])); n = len(Dim.led); advance(3000)
    check("and goes on, with the chip let go", props["dim"] == 5 and len(Dim.led) - n >= 80 and not Decoder.use and Decoder.opened == Decoder.freed and Decoder.inits == Decoder.deinits, (props, len(Dim.led) - n, Decoder.opened, Decoder.freed))


def mapkeys():
    map_on(30, paired=0, pictures=20); advance(2500)
    check("an iPhone with the older kind of key", props["dim"] == 5 and look_at(19) < 4, (props, look_at(19)))


def mapslow():
    def slowly(yes):
        if OLD: Plane.deaf = yes; yes or Plane.show()        # what has come waits for the decoder
        else: Decoder.delay = 25 * yes
    map_on(30); advance(1200); live(); check("the map is there", until(lambda: props["dim"] == 5, 3000), props)
    advance(4000); slowly(True); then = now; behind = until(lambda: props["dim"] == -5, 3000); slowly(False); advance(100)
    check("the middle screen falls behind: the map goes, the car has its display back", behind and Dim.untouched(), props)
    check("before any of the middle screen's pictures is lost", "a picture is lost" not in the_log() and Car.says == [3], (Car.says, now - then))
    n = len(Dim.led); advance(3000); check("and it stays away, while CarPlay goes on", len(Dim.led) == n and now_is("dim", "live") == (-5, 2), props)
    slowly(True); until(lambda: "not decoded any more either" in the_log(), 1500); slowly(False); advance(2000)
    check("once more: it is not decoded any more either, and CarPlay goes on", "not decoded any more either" in the_log() and props["live"] == 2 and "a picture is lost" not in the_log(), the_log()[-600:])
    Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(); Car.connect(); advance(1200); press(2, 1)
    check("the iPhone's next connection has it again", until(lambda: props["dim"] == 5, 6000), props)


def mapother():
    Dim.begin(); start(); place(4); Dim.server(); press(4, 30); advance(1500)
    check("another DipoClient.dll is not touched", now_is("dim") == (-3,) and Dim.room_at == Dim.ROOM and u32(Dim.SERVER + 0x1C) == Dim.LIB + Dim.at["copy"], props)


def marks_left(*names): return sorted(f for f in os.listdir(real(HOME + "data")) if f in (names or ("map-try", "map-try-2", "map-down", "pinch-down", "dim-60", "dim-30", "two-fingers")))


def mapdown():
    [put(HOME + "data\\" + f) for f in ("dim-60", "two-fingers", "map-try")]; Dim.begin(); start(); place(4); Dim.server(); advance(1500)
    check("the last run was cut short once as the iPhone connected: nothing goes into DiPO.exe", now_is("dim", "pinch") == (-6, -3) and Dim.room_at == Dim.ROOM and u32(Dim.SERVER + 0x1C) == Dim.LIB + Dim.at["copy"], props)
    check("that is remembered", marks_left() == ["map-down", "pinch-down"], marks_left())
    press(4, 60); advance(1500); check("chosen anew it is tried again", props["dim"] > 0 and Dim.room_at > Dim.ROOM and marks_left("map-down", "dim-60") == ["dim-60"], (props, marks_left()))


def mapdownkept():
    """a start later: still off, and it still says why"""
    [put(HOME + "data\\" + f) for f in ("map-down", "pinch-down")]; Dim.begin(); start(); place(4); Dim.server(); advance(1500)
    check("still off, and why", now_is("dim", "pinch") == (-6, -3) and Dim.room_at == Dim.ROOM and marks_left() == ["map-down", "pinch-down"], (props, marks_left()))


def mapfuse():
    """the mark that the next start goes by: there while the iPhone connects, and for 20 s after"""
    map_on(60); advance(1200); check("there as the iPhone connects", "map-try" in marks_left(), marks_left())
    live(); until(lambda: props["dim"] == 5, 3000); advance(10000); check("and still ten seconds later", "map-try" in marks_left(), marks_left())
    advance(13000); check("gone once all has been well for a while", "map-try" not in marks_left() and props["dim"] == 5, (marks_left(), props))


def mapfuseshort():
    """an iPhone that is unplugged again at once, and then the car is left: no fault, so nothing is to be off the next time"""
    map_on(60); advance(1500); Dim.alive = False; Car.unplug(); advance(1000); check("unplugged soon: the mark is there for now", "map-try" in marks_left(), marks_left())
    advance(22000); check("and goes, without an iPhone too", "map-try" not in marks_left() and props["dim"] > 0, (marks_left(), props))


def mapfusedipo():
    """DiPO.exe alone ends just then"""
    map_on(60); advance(1500); Car.lives = False; running.remove("DiPO.exe"); advance(1000)
    check("off at once, and it says why", props["dim"] == -6 and marks_left() == ["map-down"], (props, marks_left()))


def lose():
    """the app is behind by more than the ring has: the pictures in between are gone"""
    at = Dim.ROOM + bytes(uc.mem_read(Dim.ROOM, 8192)).index(Dim.settings) + 512; w32(at, u32(at) + 0x200000)
def lost_one(answers):
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); advance(1500)
    Dim.answers = answers; lose(); check("a picture of the map is gone: that is noticed", until(lambda: "a whole one is needed" in the_log(), 500), the_log()[-600:])
def asked_for(): return [c for c in Dim.commands if c["type"] == "forceKeyFrame"]


def mapback():
    lost_one("map")
    check("the map comes back, without a new connection", until(lambda: props["dim"] == 5 and Dim.on_ours(), 4000), props); advance(300)
    check("asked once, and for the map's screen", asked_for() == [{"type": "forceKeyFrame", "params": {"uuid": Dim.told["displays"][-1]["uuid"]}}] and "a whole picture came" in the_log(), Dim.commands)
    check("the code that asks never left its own memory and the library's", not Dim.strayed, Dim.strayed[:5])
    advance(1500); lose(); check("and a second time", until(lambda: len(asked_for()) == 2, 5000) and (advance(500), props["dim"])[1] == 5, (props, Dim.commands))
    check("CarPlay goes on, and nothing is left behind", props["live"] == 2 and "a picture is lost" not in the_log() and not os.path.exists(real(HOME + "data\\key-try")), props)
    lose(); advance(50); Dim.alive = False; Car.unplug(); n = len(asked_for()); advance(5000); check("an iPhone that is gone is not asked", len(asked_for()) == n, asked_for())


def mapsession():
    """the iPhone's session has ended, and our thread in DiPO.exe still waits at the map's line: what the app wants to be said must not go to that session, whose memory may be somebody else's by now"""
    lost_one("nothing"); until(lambda: asked_for(), 4000); n = len(asked_for()); check("the session that is there is asked", n > 0, n)
    next_one = Dim.SESSION + 0x800; w32(next_one + Dim.at["s_setup"], Dim.LIB + Dim.at["setup"]); w32(next_one + 0x310, 1)
    Dim.enter(u32(Dim.SERVER + 0x24), (Dim.SERVER, next_one, 3)); n = len(Dim.commands); advance(15000)
    check("another session has begun, and DiPO.exe has not said that the first one ended: nothing is sent to that", len(Dim.commands) == n, Dim.commands[n:])


def mapcallconnect():
    """a call goes on while the iPhone connects, and ends later: an owner of a V60 has written of a whole unit that went down then, with another app on this core's kin. What this program does of itself is looked at here; the unit's sound is not in the emulator"""
    map_on(30); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); Dim.alive = False; Car.unplug(); advance(1000); Car.menu(1); advance(1500)
    asked = Car.asked_phone; n = len(Car.says); Dim.server(); advance(200); Dim.connect(); Car.connect(); advance(8000)
    check("during the call the phone is not asked for its screen, and nothing is said for the menu", Car.asked_phone == asked and len(Car.says) == n and not Car.asked_menu, (Car.asked_phone, Car.says[n:], Car.asked_menu))
    check("the map goes on beside it", props["dim"] == 5, props); Car.menu(2); check("after it the picture is back", until(lambda: props["live"] == 2, 9000) and not Car.asked_menu, (props, Car.asked_menu))


def maproomkept():
    """the app is closed, the iPhone is unplugged and plugged in again, and the app is opened: what it put into DiPO.exe before is found and used again. Without that each such time takes another 1.5 MB of DiPO.exe's memory"""
    memory = its_memory(); map_on(30); advance(1200); live(); check("the map is there", until(lambda: props["dim"] == 5, 3000), props); room = Dim.room_at; ours = u32(Dim.SERVER + 0x1C)
    check("what was put into DiPO.exe: the code and the map's 1.5 MB", room - Dim.ROOM >= (1536 << 10) and room - Dim.ROOM < (1700 << 10), room - Dim.ROOM)
    for i in range(2):
        goes(); advance(1000); Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(500)
        check("time %d, the app is closed: the next server has the library's own pointers" % i, u32(Dim.SERVER + 0x1C) == Dim.LIB + Dim.at["copy"] and u32(Dim.SERVER + 0x24) == Dim.LIB + Dim.at["made"])
        opens(memory); advance(1500)
        check("time %d, opened again: it is in the server again, the same code at the same place" % i, u32(Dim.SERVER + 0x1C) == ours, (hex(u32(Dim.SERVER + 0x1C)), hex(ours)))
        Dim.connect(); Car.connect(); advance(1200); live()
        check("time %d: the map comes" % i, until(lambda: props["dim"] == 5 and Dim.on_ours(), 6000), props)
        check("time %d: and no more of DiPO.exe's memory is taken" % i, Dim.room_at == room, (Dim.room_at - room) >> 10)
    check("the code that was put there never left its own memory and the library's", not Dim.strayed, Dim.strayed[:5])
    check("said in the log, each time", the_log().count("used again, no more memory is taken") == 2 and "put there anew" not in the_log(), the_log().count("used again"))


def maproomother(how="code"):
    """as maproomkept, but what is noted of the earlier start is not to be relied on: a byte of the code in DiPO.exe is another one, or the note is of another DiPO.exe. Then nothing of it is used: it is put there anew, as before 0.8.2"""
    memory = its_memory(); map_on(30); advance(1200); live(); check("the map is there", until(lambda: props["dim"] == 5, 3000), props); room = Dim.room_at; ours = u32(Dim.SERVER + 0x1C)
    note = real(HOME + "data\\inside-at"); kept = open(note, "rb").read(); check("where it is is noted, with the magic number", len(kept) == 12 and struct.unpack("<3I", kept)[2] == Dim.ROOM, kept.hex())
    goes(); advance(1000); Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(500)
    if how == "code": front = bytes(uc.mem_read(Dim.ROOM, 0x10000)); last = max(i for i in range(len(front)) if front[i]); uc.mem_write(Dim.ROOM + last, bytes([front[last] ^ 1]))
    else: w = list(struct.unpack("<3I", kept)); w[1] += 4; open(note, "wb").write(struct.pack("<3I", *w))
    before = bytes(uc.mem_read(Dim.ROOM, room - Dim.ROOM)) if how != "code" else None
    opens(memory); advance(1500)
    check("opened again: put there anew, at another place, and said", u32(Dim.SERVER + 0x1C) not in (ours, Dim.LIB + Dim.at["copy"]) and Dim.room_at > room and ("put there anew" in the_log()) == (how == "code"), (hex(u32(Dim.SERVER + 0x1C)), Dim.room_at - room))
    if before is not None: check("and nothing was written to the old one", bytes(uc.mem_read(Dim.ROOM, room - Dim.ROOM)) == before)
    Dim.connect(); Car.connect(); advance(1200); live(); check("the map comes", until(lambda: props["dim"] == 5 and Dim.on_ours(), 6000), props)
    check("the new place is noted", struct.unpack("<3I", open(note, "rb").read())[2] == (u32(Dim.SERVER + 0x1C) & ~0xFFF), open(note, "rb").read().hex())
def maproomotherdipo(): maproomother("dipo")


def camerathen(wait=150):
    """the camera comes on in the moment in which this app gives the screen back, and DiPO.exe has not noted the menu's word yet. Ours went into the queue over it: DiPO.exe never heard of that camera (found in OnlyCarPlay, PR 183)"""
    connected(); live(); advance(1000); n = len(Car.says)
    Car.busy = now + wait; Car.menu(0); press(2, 0); advance(3000)
    check("the camera's word is not written over: DiPO.exe has noted it, and lends the screen", Car.get(Car.STATUS) == 0 and Car.get(Car.SCREEN + 0x1C) in (1, 2) and Car.says[n:] == [], (Car.get(Car.STATUS), Car.get(Car.SCREEN + 0x1C), Car.says[n:]))
    check("said in the log", "the screen is not given back by us" in the_log(), the_log()[-500:])
    Car.menu(6); advance(3000); check("after the camera the car has the screen, and its own CarPlay page is not called up", Car.get(Car.STATUS) == 6 and Car.get(Car.SCREEN + 0x1C) == 0 and not Car.asked_menu and props["live"] == 0, (Car.get(Car.STATUS), Car.asked_menu, props["live"]))
    live(); check("and CarPlay can be shown again", props["live"] == 2 and not Car.asked_menu, props["live"])


def camerathensame():
    """the menu says again what is noted already, in that same moment: DiPO.exe passes that over, and the screen is given back as ever"""
    connected(); live(); advance(1000); n = len(Car.says)
    Car.busy = now + 150; Car.menu(Car.get(Car.STATUS)); press(2, 0); advance(3000)
    check("given back: our word is said, and the car has the screen", Car.says[n:] == [6] and Car.get(Car.SCREEN + 0x1C) == 0 and not Car.asked_menu, (Car.says[n:], Car.get(Car.SCREEN + 0x1C)))
    live(); check("and CarPlay can be shown again", props["live"] == 2 and not Car.asked_menu, props["live"])


def mapsockets():
    """the next SETUP comes while the map of the last connection is still read, as with an adapter that connects anew at once. Its sockets are closed once each: the number may be another socket's by then"""
    map_on(30); advance(1200); check("the map is there", until(lambda: props["dim"] == 5, 3000), props)
    for i in range(3):
        Dim.closes.clear(); Dim.connect(); advance(3000); bad = [x for x in set(Dim.closes) if Dim.closes.count(x) > (2 if x == 0x5001 else 1)]      # the listener of the last one, and that of this one: both have this number here
        check("connected anew, time %d: each is closed once, and the map is there" % i, 0x5002 in Dim.closes and not bad and props["dim"] == 5, ([hex(x) for x in Dim.closes], props["dim"]))


def mapwrong():
    lost_one("middle")
    check("a picture of the middle screen comes instead: it says to connect again", until(lambda: props["dim"] == 2, 4000) and "of the middle screen instead" in the_log(), props)
    advance(8000); check("it was asked once, and never again", len(asked_for()) == 1, len(asked_for()))
    check("the car has its display back, and CarPlay goes on", Dim.untouched() and props["live"] == 2, props)


def mapdeaf():
    lost_one("nothing")
    check("no whole picture comes: it rests. 0.7.0 after its review: the page hears that it waits for the map, not that the iPhone has to connect again, as it asks anew in a minute", until(lambda: "not asked for a minute" in the_log(), 12000) and until(lambda: props["dim"] == 3, 2000), props)
    advance(8000); check("it was asked three times, and no more", len(asked_for()) == 3 and props["live"] == 2, len(asked_for()))
    check("said in the log: it rests", "no whole picture came: not asked for a minute" in the_log())
    advance(40000); check("nor within the minute", len(asked_for()) == 3, len(asked_for())); Dim.answers = "map"
    check("0.6.1: after a minute it is asked once more, and the map comes back without a new connection", until(lambda: props["dim"] == 5 and Dim.on_ours(), 25000) and len(asked_for()) == 4 and "rested for a minute" in the_log(), (props, len(asked_for())))
    Dim.answers = "nothing"; lose(); check("lost again: asked, and it waits again", until(lambda: the_log().count("not asked for a minute") == 2, 12000) and until(lambda: props["dim"] == 3, 2000), props)
    Dim.answers = "map"; Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(); Car.connect()
    check("the next connection has the map again", until(lambda: props["dim"] == 5, 6000), props)


def maptaken():
    map_on(30); advance(1200); until(lambda: props["dim"] == 5, 3000); advance(500)
    slowest = 0
    if OLD:                                                # its driver has to be asked, and a car that insists gets its layer
        for i in range(5):
            Dim.lead_to(*Dim.CAR); then = now
            while Dim.shown() in Dim.CAR and now - then < 1000: advance(5)
            slowest = max(slowest, now - then); advance(300)
        check("the car takes its layer back: each time it is ours again soon", slowest <= 130 and props["dim"] == 5, slowest)
        Dim.lead_to(*Dim.CAR); advance(500); check("the sixth time within a minute it can have it, as it was", Dim.untouched(), hex(Dim.shown())); return
    for i in range(130):
        Dim.lead_to(*Dim.CAR); then = now
        while Dim.shown() in Dim.CAR and now - then < 500: advance(5)
        slowest = max(slowest, now - then); advance(150)
    check("the car takes its layer back, again and again: each time it is ours within a moment", slowest <= 20 and props["dim"] == 5, slowest)
    check("which the log says, but not every time", 5 <= len(re.findall("the car has set the layer up again", the_log())) <= 12, len(re.findall("the car has set the layer up again", the_log())))
    check("the car's own pictures were not drawn in", all(Dim.screen(a) == b"\x77" * (640 * 480 * 4) for a in Dim.CAR))
    Car.put(0xD03B0, 0x206000); Car.put(0x206008, 1); advance(300); check("the iPhone guides a route", now_is("route") == (1,), props)
    Car.put(0x206008, 2); advance(300); check("the car's own navigation has taken over", now_is("route") == (2,) and "guided by the car's own navigation" in the_log(), props)
    press(4, 0); advance(500); check("off: the display is as it was", Dim.untouched(), hex(Dim.shown()))


def maptries():
    put(HOME + "data\\key-try"); put(HOME + "data\\dim-60"); Dim.begin(); start(); place(4); Dim.server(); advance(1000)
    check("the last start ended while it asked for a whole picture: noted, so it does not ask", os.path.exists(real(HOME + "data\\key-bad")) and not os.path.exists(real(HOME + "data\\key-try")))
    check("it is remembered from the last start", now_is("dim", "dimRate") == (1, 60) and u32(Dim.SERVER + 0x1C) >= Dim.ROOM, props)
    for _ in range(5):
        if OLD: Dim.session(0)
        if len(Dim.info()["displays"]) < 2: break
        advance(6000)
    check("an iPhone that never gets connected with it: turned off by itself", now_is("dim") == (-1,) and len(Dim.info()["displays"]) == 1, props)


def mapover():
    """a 3.0: the session ends while something for the iPhone waits in the library's queue"""
    map_on(60); advance(1500); live(); until(lambda: props["dim"] == 5, 3000); advance(500); check("told once to show the map, from the library's own queue", [c["type"] for c in Dim.commands] == ["showUI"], Dim.commands)
    Dim.lag = 700; lose(); check("a whole picture is wanted", until(lambda: "is asked for a whole picture" in the_log(), 4000)); advance(300)
    n = len(Dim.commands); Dim.over(); Dim.alive = False; Car.unplug(); advance(2000)
    check("the session is over before its turn comes: nothing is sent, and the car has its display back", len(Dim.commands) == n and Dim.untouched(), (Dim.commands[n:], props))
    Dim.lag = 0; Dim.server(); advance(200); Dim.connect(); Car.connect(); check("the next connection has the map again", until(lambda: props["dim"] == 5, 6000) and Dim.on_ours(), props)
    check("and the queue is kept once, not twice", u32(Dim.QUEUE + 4) == 2, u32(Dim.QUEUE + 4))


def mapforced():
    """a 3.0: the last start was ended by force while the layer was led to its pictures"""
    Dim.begin(); at = Dim.SPARE[1]; was = Dim.CAR; Dim.lead_to(at, at); w32(at + 1228800, 0x4E4F5445, *was, was[0] ^ was[1])
    put(HOME + "data\\dim-60"); start(); place(4); advance(300); Dim.server(); advance(500); Dim.connect(); Car.connect()
    check("the car's own map is given back first, then ours is there", until(lambda: props["dim"] == 5 and Dim.on_ours(), 5000) and (advance(500), "ended while the layer was led aside" in the_log())[1], (props, the_log()[-900:]))
    press(4, 0); advance(500); check("off: the layer is the car's", Dim.reg == Dim.before, hex(Dim.shown()))


def mapnospare():
    """a 3.0 that needs all its layers: memory from the unit's library"""
    Dim.begin(); Dim.reg[0x273] = 0x71; Dim.before = dict(Dim.reg); put(HOME + "data\\dim-60"); start(); place(4); advance(300); Dim.server(); advance(500); Dim.connect(); Car.connect()
    check("the map is there, in memory of its own", until(lambda: props["dim"] == 5 and Dim.shown() in (Dim.PIECE, Dim.PIECE + 0x12D000), 5000) and Dim.pieces == 1, (props, hex(Dim.shown())))
    press(4, 0); advance(500); check("off: all is given back", Dim.untouched() and Dim.pieces == 0, (hex(Dim.shown()), Dim.pieces))


def mapneeds():
    """a 3.0: the car wants the layer whose memory we have"""
    map_on(60); advance(1200); check("the map is there", until(lambda: props["dim"] == 5 and Dim.on_ours(), 3000)); Dim.reg[0x273] = 0x71; Dim.before[0x273] = 0x71; advance(400)
    check("it is given back at once, as it was", Dim.untouched(), hex(Dim.shown()))


def mapdriver():
    """a 3.0 with another display driver, or whose car shows no map"""
    Dim.version = False; map_on(60); advance(5000); live(); check("another display driver: it is asked for nothing, and CarPlay goes on", not Dim.led and Dim.untouched() and props["live"] == 2, props)
    Dim.version = True; Dim.reg[0x274] = 0; Dim.before[0x274] = 0; advance(11000); check("the car shows no map of its own: nothing is written", not Dim.led and Dim.untouched(), props)
    Dim.reg[0x274] = 2; Dim.before[0x274] = 2; check("the driver has it shown: ours takes its place", until(lambda: Dim.on_ours(), 11000), props)


marks = lambda: sorted(f for f in os.listdir(real(HOME + "data")) if f.startswith("share"))
good_rows = lambda: all(row in {bytes((7 * i + k) % 251 for i in range(748)) for k in range(251)} for row in rows)
def share():
    connected(); live(); advance(16000)
    check("without handing over it is faster, so it stays", drawn["shared"] and re.search(r"shared memory: 0\.\d ms for each picture, it was \d\.\d: used from now on", the_log()) and marks() == ["share-good"], (marks(), re.findall(r".*\[(?:shared|draw)\].*", the_log())))
    n, t = len(drawn["into"]), drawn["n"]; late.clear(); advance(3000)
    check("nothing is handed over any more, and every picture is drawn at once", len(drawn["into"]) == n and drawn["n"] - t > 170 and max(late) < 1, (len(drawn["into"]) - n, drawn["n"] - t))
    check("each picture is whole, and none is written that the graphics may still read", good_rows() and not Share.failed and len(Share.seen) > 300, (len(Share.seen), Share.failed[:5]))
    place(3); advance(1500); check("in the tile too", drawn["shared"] and drawn["at"] == place_of(8, 320, 748, 576), drawn)
    Car.unplug(); advance(1500); Car.connect(); place(4); check("and with the next connection", until(lambda: props["live"] == 2, 9000) and (advance(500), drawn["shared"])[1], props)
    end_it(); check("the app ends: all of it goes back to the unit", not Share.pieces and not Share.images and marks() == ["share-good"] and "exit 0" in the_log(), (Share.pieces, Share.images, marks()))


def shareknown():
    put(HOME + "data\\share-good"); connected(first_size=False); live((10, 56 + 188, 748, 480)); advance(1000)
    check("known to be good: used from the first moment, with red and blue as these graphics have them, for the small picture too", drawn["shared"] and len(drawn.get("into", [])) < 9 and "order 1" in the_log() and good_rows(), re.findall(r".*\[shared\].*", the_log()))
    advance(2000); check("no trying out in turn", "finished" not in drawn and marks() == ["share-good"] and not Share.failed, (drawn, marks()))


def shareoff():
    """seen in a car (0.7.2): the unit's library gives memory that does not begin with a page, and the same again at each try"""
    put(HOME + "data\\share-good"); connected(); live(); advance(6000); lines = re.findall(r".*\[(?:shared|screen)\].*", the_log())
    check("a larger piece is asked for, and used from its first whole page on", drawn["shared"] and "cannot be used" not in the_log() and Share.asked == [1344, 1344, 1344, 1350, 1344, 1350] and all(not a & 4095 for a in Share.images.values() if a >= Share.AT), (Share.asked, lines))
    check("every picture is whole, the decoder's own buffers come after that, and nothing is written that may still be read", good_rows() and not Share.failed and "read as they should be, used from now on" in the_log() and Share.seen[-1] < Share.AT, (Share.failed[:5], lines))
    place(3); advance(1500); place(2); advance(1500); place(4); check("back again", until(lambda: props["live"] == 2, 6000) and (advance(2500), good_rows())[1], props)
    end_it(); check("the app ends: all of it goes back to the unit, and nothing was written beside it", not Share.pieces and not Share.images and not Share.beside and "exit 0" in the_log(), (Share.pieces, Share.images, Share.beside))


def shareoffsame():
    """the larger piece begins with a page"""
    put(HOME + "data\\share-good"); connected(); live(); advance(6000)
    check("it is used from its beginning", drawn["shared"] and Share.asked == [1344, 1344, 1344, 1350, 1344] and good_rows() and not Share.failed, (Share.asked, re.findall(r".*\[(?:shared|screen)\].*", the_log())))
    end_it(); check("all goes back", not Share.pieces and not Share.images and not Share.beside, (Share.pieces, Share.images, Share.beside))


def shareoffnone():
    """there is no larger piece"""
    connected(); live(); advance(16000)
    check("the other way, as ever, and nothing is kept", not drawn["shared"] and not Share.seen and not Share.pieces and not Share.beside and "no memory for picture 2" in the_log() and drawn["n"] > 800, (Share.pieces, Share.asked, re.findall(r".*\[shared\].*", the_log())))


def mapoff():
    """the map's memory does not begin with a page either (0.3.1, in a car: the map went to another layer's then)"""
    first = Dim.PIECE + 0x1000; Dim.begin(); uc.mem_write(Dim.PIECE, b"\x5A" * 0x300000); start(); place(4); advance(300); Dim.server(); advance(500); press(4, 60); advance(600); Dim.connect(pictures=100); Car.connect()
    check("the map is there, from the first whole page on", until(lambda: props["dim"] == 5 and Dim.shown() in (first, first + 0x12C000), 5000) and Dim.pieces == 1, (props, hex(Dim.shown()), re.findall(r".*\[screen\].*", the_log())))
    until(lambda: Dim.given == 100, 9000); advance(400); check("the last picture is on show, whole", look_at(99) < 4, look_at(99))
    press(4, 0); advance(500); around = bytes(uc.mem_read(Dim.PIECE, 0x300000)); end = 0xA00 + Dim.off[1]
    check("off: all is given back, and nothing was written beside it", Dim.untouched() and Dim.pieces == 0 and not around[:0xA00].strip(b"\x5A") and not around[end:].strip(b"\x5A"), (hex(Dim.shown()), Dim.pieces))


def shareother():
    connected(); live(); advance(12000)
    check("graphics that read it in another way: found out before anything of it is seen, and it goes on as before", not drawn["shared"] and not Share.seen and not Share.pieces and "dots are wrong" in the_log() and drawn["n"] > 600, re.findall(r".*\[shared\].*", the_log()))


def sharedown():
    [put(HOME + "data\\" + f) for f in ("share-good", "share-try")]; connected(); live(); advance(9000)
    check("the last start ended with it: not used this time", not Share.seen and not drawn["shared"] and marks() == ["share-good", "share-try-2"], marks())


def sharetwice():
    [put(HOME + "data\\" + f) for f in ("share-good", "share-try", "share-try-2")]; connected(); live(); advance(9000)
    check("twice: never again", not Share.seen and "share-bad" in marks() and "share-try" not in marks() and "share-try-2" not in marks(), marks())


def direct():
    put(HOME + "data\\share-good"); connected(); live(); advance(5000); seen = lambda: Share.seen[-1] < Share.AT
    check("shared memory is known to be good: after it come the decoder's own buffers, once one was read as it should be", drawn["shared"] and seen() and "read as they should be, used from now on" in the_log() and "direct-good" in os.listdir(real(HOME + "data")), re.findall(r".*\[shared\].*", the_log()))
    w, n, t = work["written"], len(Decoder.given), drawn["n"]; late.clear(); advance(4000); w, n = (work["written"] - w) / (len(Decoder.given) - n), len(Decoder.given) - n
    check("nothing is copied any more, and every picture is drawn at once", w < 60000 and n > 230 and drawn["n"] - t > 230 and max(late) < 1, (w, n, drawn["n"] - t, max(late)))
    ages = [int(x) for x in re.findall(r"a picture is decoded (\d+) ms after it came", the_log())]
    check("the decoder keeps no picture back until the next one comes", "as they are decoded: 0, it was 1" in the_log() and ages and max(ages) < 10, ages)
    check("each picture is whole; the decoder never gets a buffer that is on the screen or was until just now", good_rows() and not Share.failed, Share.failed[:5])
    place(3); advance(1500); check("in the tile too", seen() and drawn["at"] == place_of(8, 320, 748, 576), drawn["at"])
    place(2); advance(3000); check("off the screen: the graphics let go of the buffers before they are gone", Decoder.freed == 1 and not [a for a in Share.images.values() if a < Share.AT], Share.images)
    check("the mark for bad ends is gone", "direct-try" not in marks(), marks())
    place(4); check("back again: the new decoder's buffers", until(lambda: props["live"] == 2, 6000) and (advance(2500), seen())[1] and the_log().count("read as they should be") == 2, re.findall(r".*\[shared\].*", the_log()))
    check("and no mark while it is used again: the power may go at any time", "direct-try" not in marks(), marks())
    Car.unplug(); advance(2000); Car.connect(); check("and after the iPhone was unplugged", until(lambda: props["live"] == 2, 9000) and (advance(3500), seen())[1], props)
    for _ in range(3): Car.menu(0); advance(1500); Car.menu(Car.OTHER); advance(4000)
    check("and after the camera, three times", props["live"] == 2 and good_rows() and not Share.failed, (props, Share.failed[:5]))
    end_it(); check("the app ends while it is so: all is given back", not Share.pieces and not Share.images and "exit 0" in the_log() and marks() == ["share-good"] and "direct-try" not in os.listdir(real(HOME + "data")), (Share.pieces, Share.images))


def directother():
    put(HOME + "data\\share-good"); connected(); live(); advance(6000)
    check("graphics that cannot read the decoder's own buffers: found out unseen, and shared memory stays", drawn["shared"] and min(Share.seen) >= Share.AT and "own buffers: not used" in the_log() and all(a >= Share.AT for a in Share.images.values()) and good_rows() and not Share.failed, re.findall(r".*\[shared\].*", the_log()))


def directfew():
    put(HOME + "data\\share-good"); connected(); live(); advance(6000)
    check("a decoder that gives no more buffers: shared memory stays", drawn["shared"] and min(Share.seen) >= Share.AT and "no more than 6 buffers can be had" in the_log() and drawn["n"] > 300, re.findall(r".*\[(?:shared|video)\].*", the_log())[:9])


def directstart():
    [put(HOME + "data\\" + f) for f in ("share-good", "direct-try")]; connected(); live(); advance(6000)
    check("the last start ended with the decoder's own buffers: this one goes without them, but with shared memory", drawn["shared"] and min(Share.seen) >= Share.AT and "direct-try-2" in os.listdir(real(HOME + "data")) and Decoder.ports[1][4] == 6, os.listdir(real(HOME + "data")))


def sorting():
    connected(); live(); advance(5000); ages = [int(x) for x in re.findall(r"a picture is decoded (\d+) ms after it came", the_log())]
    check("a decoder that insists on sorting: pictures all the same, each a picture later", drawn["n"] > 200 and "as they are decoded: 80001019" in the_log() and ages and min(ages) >= 10, (drawn["n"], ages))


def reversing(name, first, wait):
    connected(); live(); advance(2000)
    ours = lambda: not Car.asked_menu and Car.stream and Car.get(Car.SCREEN + 0x1C) == 3 and props["live"] == 2 and tap()
    for after in (3, Car.OTHER, 2):
        Car.menu(first); advance(wait); check(name + ": the picture stops, and the page knows why", not Car.stream and props["lent"] == 1, props); n = len(Decoder.given)
        Car.menu(after); advance(300); check("it ends with %d: the page knows" % after, props["lent"] == 2, props)
        advance(2700); check("ours again, and the unit's own page was not asked for", ours() and len(Decoder.given) > n + 60, (props, Car.asked_menu, Car.says, len(Decoder.given) - n))
        advance(2000); check("and that is over", props["lent"] == 0, props); Car.menu(Car.OTHER); advance(3000); check("the menu says %d: still ours" % Car.OTHER, ours(), props)


def reverse(): reversing("the reversing camera", 0, 6000)
def reverse_call(): reversing("a call", 1, 3000)
def reverse_dark(): reversing("a dark screen", 4, 3000)
def reverse_short(): reversing("a short look back", 0, 250)


def reverse_end():
    connected(); live(); advance(2000)
    ours = lambda: not Car.asked_menu and Car.stream and Car.get(Car.SCREEN + 0x1C) == 3 and props["live"] == 2 and tap()
    Car.menu(0); advance(2000); Car.menu(1); advance(2000); Car.menu(3); advance(3000); check("a call during the camera", ours(), (props, Car.asked_menu))
    Car.menu(0); advance(2000); press(2, 0); advance(1000); 
    if OLD: check("not wanted any more meanwhile: the camera's end is waited for", Car.knows() and props["lent"] == 1, props); Car.menu(3); advance(5000); check("and the unit's own page is not asked for", not Car.asked_menu and Car.get(Car.SCREEN + 0x1C) == 0 and props["lent"] == 0, (Car.asked_menu, props))
    else: check("ended meanwhile: the note is as it was", Car.get(Car.STATUS) == 0 and props["lent"] == 0, (Car.get(Car.STATUS), props))


def camera_twice(word):
    """the camera comes on once more, at every moment around the one when the phone is asked for its screen again"""
    connected(); live(); bad = []
    for ms in range(476, 520, 4):
        Car.menu(0); advance(300); Car.menu(Car.OTHER); advance(ms); Car.menu(0); advance(60)
        for _ in range(30):
            advance(20)
            if Car.get(Car.SCREEN + 0x1C) not in ((1,) if OLD else (1, 2)): bad.append((ms, "the phone has the screen beside the camera", Car.get(Car.SCREEN + 0x1C))); break
        Car.menu(word)
        if not until(lambda: props["live"] == 2 and Car.stream, 6000): bad.append((ms, "CarPlay does not come back", props["live"])); live()
        if Car.asked_menu: bad.append((ms, "the menu is asked for the car's own page, which ends the app")); Car.asked_menu.clear()
    check("the camera keeps the screen, and CarPlay comes back by itself after it", not bad, bad)


def twice(): camera_twice(Car.OTHER)
def twice_word(): camera_twice(3)


def queuelock():
    """a program of the car's ended while it had the lock of DiPO.exe's queue, another while it had the ring's"""
    connected(); abandoned.update(("UI_FUNCDB_QUEUE_SYNC_FUNCTION_07", "DIPOQUEUELOCK")); live(); advance(3000)
    check("the phone is asked all the same, and the locks are given back", Car.stream and not held, held)


def notmade():
    """a unit whose picture lies under the window, and an app whose page is not made for that"""
    global QML
    QML = b""; start(); place(4); advance(1500); Car.connect(); advance(3000)
    check("it is told as another unit, and nothing is changed", props["car"] == -2 and not Car.written and not Plane.opened and not Plane.checked and "not made for that" in the_log(), (props, Car.written))


def reverse_late():
    """a 3.0's DiPO.exe is busy when the camera is over"""
    connected(); live(); advance(2000)
    for slow in (2000, 5000, 7000):
        Car.menu(0); advance(2000); Car.says.clear(); Car.relaxed = 0; Car.slow = slow; Car.menu(3)
        check("DiPO.exe is busy for %d ms at the end: the picture comes back, and the car's word is said once" % slow, until(lambda: props["live"] == 2, slow + 6000) and (Car.relaxed, Car.says) == (1, [3]) and not Car.asked_menu, (props["live"], Car.relaxed, Car.says, Car.asked_menu)); advance(2000)
    Car.menu(0); advance(2000); Car.slow = 60000; Car.menu(3)
    check("it is busy for a minute: the picture comes back after that", not until(lambda: props["live"] == 2, 55000) and until(lambda: props["live"] == 2, 15000) and not Car.asked_menu, (props, Car.asked_menu))


def reverse_twice():
    """the menu says "CarPlay" at the end of the camera, and it comes on once more, at every moment until the picture is back"""
    connected(); live(); bad = []
    for ms in list(range(0, 80, 4)) + list(range(450, 580, 9)) + list(range(530, 550)) + [900, 1200]:
        Car.menu(0); advance(300); Car.menu(3); advance(ms); Car.menu(0); n = len(Plane.opened); advance(400)
        if Plane.place or len(Plane.opened) > n or not Car.knows(): bad.append((ms, "beside the camera", Plane.place, Car.get(Car.STATUS), Car.get(Car.SCREEN + 0x1C)))
        Car.menu(3)
        if not until(lambda: props["live"] == 2, 6000): bad.append((ms, "CarPlay does not come back", props["live"])); live()
        if Car.asked_menu: bad.append((ms, "the unit's own page")); Car.asked_menu.clear()
    check("no picture is up beside it, CarPlay always comes back by itself, and the unit's own page never", not bad, bad)


def reverse_pending():
    """the camera comes on again just as it has gone off, and DiPO.exe has not come to that word yet when the app wants to say its own"""
    connected(); live(); advance(1500); n = len(Car.says); Car.menu(0); advance(1000); check("lent", props["lent"] == 1, props)
    Car.pending = True; Car.menu(3); advance(1500)
    check("the camera's word is not wiped out, and the phone is not asked", not Car.pending and not Car.wiped and Car.knows() and Car.says[n:] == [] and Plane.place is None, (Car.pending, Car.wiped, Car.says[n:]))
    Car.menu(3); check("after it the picture is back", until(lambda: props["live"] == 2, 6000) and not Car.asked_menu, (props, Car.asked_menu))


def owner2():
    """DiPO.exe notes the phone as owner 2, which on a 3.2 is a loan"""
    connected(); live(); advance(1500); Car.put(Car.SCREEN + 0x1C, 2); shown = Plane.shown; advance(1500)
    check("the picture goes on", props["lent"] == 0 and props["live"] == 2 and Plane.shown > shown, (props, Plane.shown - shown))
    Car.menu(2); advance(300); Car.put(Car.SCREEN + 0x1C, 2); advance(1000); check("and is not taken for a loan at the menu's next word either", props["lent"] == 0, props)


def reverse_gap():
    """DiPO.exe notes who has the screen before it notes the camera's word, and the app looks in between"""
    connected(); live(); advance(2500); Car.put(Car.SCREEN + 0x1C, 1); advance(100); check("that is not the phone's no", props["live"] in (1, 2), props)
    Car.menu(0); advance(1500); check("lent", props["lent"] == 1, props)
    Car.menu(3); check("after it the picture is back", until(lambda: props["live"] == 2, 6000) and not Car.asked_menu, (props, Car.asked_menu))


def reverse_popup():
    """the menu says something that a 3.0's DiPO.exe drops, just as the camera goes off"""
    connected(); live(); advance(1500); Car.menu(0); advance(1000); check("lent", props["lent"] == 1, props)
    w32(Car.QUEUE + 20, MENU, 3); Car.said(3); w32(Car.QUEUE + 20, MENU, 5); Car.said(5)
    check("the picture comes back all the same", until(lambda: props["live"] == 2, 8000) and not Car.asked_menu, (props, Car.asked_menu, Car.says))


def reverse_jam():
    """the queue is not free for three seconds when the camera goes off"""
    connected(); live(); advance(1500); Car.menu(0); advance(1000); check("lent", props["lent"] == 1, props)
    answers = Car.answers; w32(Car.QUEUE + 20, MENU, 3); Car.said(3); Car.answers = False; w32(Car.QUEUE + 16, 2); advance(3000); w32(Car.QUEUE + 16, 0); Car.answers = answers
    check("the picture comes back all the same", until(lambda: props["live"] == 2, 8000) and not Car.asked_menu, (props, Car.asked_menu, Car.says))


def camerahomesees():
    """the page can see for three seconds that the camera has gone off, also if it is not in full view then"""
    connected(); camera_home(); Car.menu(3); advance(500); check("it is told", props["lent"] == 2, props); n = len(Car.says)
    advance(1500); check("and the phone is not asked meanwhile", props["lent"] == 2 and Car.says[n:] == [] and not Car.stream and not Car.asked_menu, (props, Car.says[n:]))
    check("in full view CarPlay is back", full_again(), props); advance(3000); check("and then it is over", props["lent"] == 0 and props["live"] == 2, props)


def saysno():
    """the phone says that the car has the screen right when it is asked: nobody but the phone has said anything, so it is not the camera"""
    connected(); said = Car.said

    def answered(v):
        said(v)
        if v == 3 and Car.said is answered: Car.said = said; Car.put(Car.SCREEN + 0x1C, 0); Car.put(Car.SCREEN + 8, 3, 500, 0, 0, 500)
    Car.said = answered; press(2, 1); check("it is asked again and shown, and the screen is not taken for lent", until(lambda: props["live"] == 2, 5000) and props["lent"] == 0, props)


kept_off = lambda: Car.get(Car.SCREEN + 0x1C) == 1 and Car.get(Car.STATUS) == Car.OTHER      # the screen is noted as lent, though the menu has said nothing of the kind
lent_for = lambda word: Car.get(Car.SCREEN + 0x1C) == 1 and Car.get(Car.STATUS) in (word, 3) and not Car.stream and Plane.place is None
back_now = lambda ms=9000: until(lambda: now_is("size", "live", "pictureHeight") == (2, 2, 856), ms) and not Car.asked_menu


def all_noted():
    check("then the screen is noted as the phone's, and the menu's word as before", Car.get(Car.SCREEN + 0x1C) == 3 and Car.get(Car.STATUS) == Car.OTHER, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS)))
    advance(300); check("touches arrive", tap(), Car.touches)


def ends_well(): end_it(); check("the page is ended: the screen is the car's", "exit 0" in the_log() and Car.get(Car.SCREEN + 0x1C) == 0 and Car.get(Car.STATUS) == Car.OTHER and u32(Car.QUEUE + 16) == 0, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS), the_log()[-300:]))


def takes_itself(*ms): connected(); Car.eager = list(ms); press(2, 1)


def takes():
    """seen in a car, with an iPhone that was new to it: it took the screen 0.1 s after it had been allowed to, and the car's own page came"""
    takes_itself(110); check("this app stays, and the picture comes at the first go", back_now(), (Car.asked_menu, Car.took_at, props))
    check("it had taken it by itself, while the screen was noted as lent, and was not asked", Car.took_at and Car.took_at[-1][1] == 1 and not Car.asked_phone and "has taken the screen by itself" in the_log(), (Car.took_at, Car.asked_phone)); all_noted(); ends_well()


def takescamera(word=0):
    """the camera or a call comes in that half second"""
    takes_itself(); check("the screen is noted as lent until the phone is asked", until(kept_off, 9000), Car.get(Car.SCREEN + 0x1C)); advance(60); Car.menu(word); advance(1500)
    check("then it is the car's: nothing is asked", lent_for(word) and not Car.asked_phone, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS), Car.asked_phone)); advance(5000); check("and it stays so", lent_for(word) and not Car.asked_phone, Car.asked_phone)
    Car.menu(Car.OTHER); check("CarPlay comes afterwards", back_now(), (props, Car.asked_menu)); ends_well()


def takescall(): takescamera(1)


def takesmenu():
    """the driver opens the car's own CarPlay page in that half second"""
    takes_itself(); check("it waits", until(kept_off, 9000)); advance(60); Car.menu(3); advance(40)
    check("that counts: the screen is not noted as lent any more", Car.get(Car.SCREEN + 0x1C) != 1 and Car.get(Car.STATUS) == 3, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS))); advance(700); check("nor later", Car.get(Car.SCREEN + 0x1C) != 1, Car.get(Car.SCREEN + 0x1C))


def takesend():
    """the app is closed in that half second"""
    takes_itself(); check("it waits", until(kept_off, 9000)); advance(60); ends_well()


def takesnew():
    """the iPhone begins a further session in that half second, which may never take the screen"""
    takes_itself(); check("it waits", until(kept_off, 9000)); advance(60); Car.tell(); check("it is allowed once more, and shown at the first go", back_now() and "says no" not in the_log(), props); advance(1000); ends_well()


def takeslate():
    """it does so just after it has been asked: as ever"""
    takes_itself(560); check("the picture comes", back_now() and len(Car.asked_phone) == 1, (Car.asked_menu, Car.asked_phone, props)); advance(1000); ends_well()


def says_no(yes_after=None, then=lambda: None):
    """an iPhone that says no when it is asked for the first time. yes_after: so many ms later it takes the screen by itself. Returns when it has said no: []: not yet"""
    said_no, answers = [], Car.phone_takes

    def answer(by_itself=False):
        if said_no or by_itself: return answers(by_itself)
        said_no.append(now); Car.put(Car.PHONE_SAYS, 2)
        if Car.get(Car.SCREEN + 0x1C) in (2, 3): Car.put(Car.SCREEN + 0x1C, 0)      # DiPO.exe notes the car as the owner; what the phone may do stays as it was
        if yes_after is not None: soon_done.append((now + yes_after, lambda: Car.event(Car.phone_took)))
        then()
    connected(); Car.phone_takes = answer; press(2, 1)
    return said_no


def noyes(ms=40):
    """seen in a car, with an iPhone that had only been there for a second: it said no 453 ms after it had been asked, and took the screen 40 ms later. The car's own page came, and the app ended"""
    said_no = says_no(ms); check("this app stays, and the picture comes", back_now() and len(said_no) == 1, (Car.asked_menu, Car.took_at, props))
    check("the screen was noted as lent when it took it, and it was not asked again", Car.took_at[-1][1] == 1 and len(Car.asked_phone) == 1 and "the iPhone says no" in the_log() and "has taken the screen by itself" in the_log(), (Car.took_at, Car.asked_phone)); all_noted(); ends_well()


def noyessoon(): noyes(12)
def noyeslate(): noyes(440)


def noyesnever():
    """it says no, and nothing more"""
    said_no = says_no(); check("the picture comes", back_now() and len(Car.asked_phone) == 2, (Car.asked_menu, Car.asked_phone, props)); check("it was asked again half a second after the no", 480 <= Car.asked_phone[1] - said_no[0] <= 700, (Car.asked_phone, said_no)); ends_well()


def noyesafter():
    """its yes comes once it has been asked again"""
    says_no(600); check("the picture comes", back_now(), (Car.asked_menu, Car.took_at, props)); advance(1000); ends_well()


def noyescamera(word=0):
    """the camera or a call comes in the half second after the no"""
    said_no = says_no(); check("the screen is noted as lent", until(lambda: said_no and kept_off(), 9000)); advance(60); Car.menu(word); advance(1500)
    check("then it is the car's: nothing is asked", lent_for(word) and len(Car.asked_phone) == 1, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS), Car.asked_phone)); advance(5000); check("and it stays so", lent_for(word) and len(Car.asked_phone) == 1, Car.asked_phone)
    Car.menu(Car.OTHER); check("CarPlay comes afterwards", back_now(), (props, Car.asked_menu)); ends_well()


def noyescall(): noyescamera(1)


def noyesmenu():
    """the driver opens the car's own CarPlay page then"""
    said_no = says_no(); check("it waits", until(lambda: said_no and kept_off(), 9000)); advance(60); Car.menu(3); advance(40)
    check("that counts: the screen is not noted as lent any more", Car.get(Car.SCREEN + 0x1C) != 1 and Car.get(Car.STATUS) == 3, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS))); advance(700); check("nor later", Car.get(Car.SCREEN + 0x1C) != 1, Car.get(Car.SCREEN + 0x1C))


def noyesend():
    """the app is closed then"""
    said_no = says_no(); check("it waits", until(lambda: said_no and kept_off(), 9000)); advance(60); ends_well()


def noyescovered():
    """the display goes to something else when it says no, and the menu says nothing of it"""
    said_no = says_no(then=lambda: setattr(Plane, "covered", True)); check("it has said no", until(lambda: said_no, 9000)); advance(4000); check("it is not asked meanwhile", len(Car.asked_phone) == 1, Car.asked_phone)
    Plane.covered = False; check("CarPlay comes when it is over", back_now(), (props, Car.asked_menu)); ends_well()


def noyesnew():
    """a further session begins then, which may never take it: it is allowed once more"""
    said_no = says_no(); check("it waits", until(lambda: said_no and kept_off(), 9000)); advance(60); Car.tell(); check("the picture comes", back_now(), (props, Car.asked_menu)); advance(1000); ends_well()


def by_adapter(gives=1100, takes=1290, times=1, then=lambda: None, ends=False):
    """seen in a car by mazzarin (Mjolnir 0.1.33), each of three times when an iPhone had connected through a wireless adapter: when it is asked, four whole pictures come within 6 ms and nothing more; none is seen, as the
    decoder still holds them. gives: so many ms after the first one it gives the screen back; takes: so many ms after that it takes it again by itself, None: it does not. Then its real pictures come.
    ends: what it may do changes with it. Returns when it has given the screen back"""
    gave, answers, Plane.holds = [], Car.phone_takes, 4

    def lets_go():
        if not Car.phone() or not Car.burst: return
        gave.append(now); Car.burst = 0; Car.put(Car.PHONE_SAYS, 2)
        if Car.get(Car.SCREEN + 0x1C) in (2, 3): Car.put(Car.SCREEN + 0x1C, 0); ends and Car.put(Car.SCREEN + 8, 3, 500, 0, 0, 500)
        Car.stop()
        if takes is not None: soon_done.append((now + takes, lambda: Car.event(Car.phone_took)))
        then()

    def answer(by_itself=False):
        begins = not by_itself and not Car.stream and Car.phone() and not Car.never and len(gave) < times
        if begins: Car.burst = 4
        answers(by_itself)
        if begins and Car.stream: soon_done.append((now + 200 + gives, lets_go))
        elif begins: Car.burst = 0
    connected(); Car.phone_takes = answer; press(2, 1)
    return gave


def adapted(**what):
    gave = by_adapter(**what); check("it is asked, four pictures come, and none is seen", until(lambda: gave, 9000) and props["live"] == 1 and "at" not in drawn, (gave, props, drawn)); return gave


def adapter_shown(ms=9000):
    check("this app stays, and the picture comes", back_now(ms), (Car.asked_menu, Car.took_at, props))
    check("the screen was noted as lent when it took it", Car.took_at and Car.took_at[-1][1] == 1 and "has taken the screen by itself" in the_log(), Car.took_at); all_noted()
    n = len(Car.sent); advance(3000); check("and it goes on", len(Car.sent) > n + 60 and props["live"] == 2 and not Car.asked_menu, (len(Car.sent) - n, props))


def adapter(**what):
    gave = adapted(**what); check("the screen is noted as lent soon after", until(kept_off, 100), Car.get(Car.SCREEN + 0x1C)); adapter_shown(); check("asked once", len(Car.asked_phone) == 1, Car.asked_phone); ends_well()


def adaptersoon(): adapter(takes=150)
def adapterlate(): adapter(gives=2500, takes=2800)
def adapterterms(): adapter(ends=True)


def adaptertwice():
    """it does the same once more when it is asked again: the first time it had not taken the screen in time"""
    gave = adapted(takes=None, times=2); check("asked again, and the same once more", until(lambda: len(gave) == 2, 12000), (gave, Car.asked_phone)); soon_done.append((now + 1290, lambda: Car.event(Car.phone_took))); adapter_shown(); ends_well()


def adapternever():
    """it does not take the screen again: after three seconds it is asked again"""
    gave = adapted(takes=None); check("the picture comes", back_now(12000) and len(Car.asked_phone) == 2, (Car.asked_menu, Car.asked_phone, props)); check("three seconds after it had given it back", 2900 <= Car.asked_phone[1] - gave[0] <= 3600, (Car.asked_phone, gave)); ends_well()


def adapteralways():
    """it never sends more than those four, however often it is asked"""
    adapted(takes=None, times=99); check("in the end the page says that no picture comes", until(lambda: props["live"] < 0, 90000) and not Car.asked_menu, (props, Car.asked_phone))
    check("it is waited for twice, then no more", the_log().count("gives the screen back, ") == 2 and len(Car.asked_phone) <= 6, (the_log().count("gives the screen back, "), Car.asked_phone)); check("not asked without a pause", all(b - a > 3000 for a, b in zip(Car.asked_phone, Car.asked_phone[1:])), Car.asked_phone); ends_well()


def adaptercamera(word=0):
    """the camera or a call comes while it is waited for, and the iPhone takes the screen meanwhile: it sends its picture, which nobody may see"""
    theirs = lambda: Car.get(Car.SCREEN + 0x1C) == 1 and Car.get(Car.STATUS) in (word, 3) and Plane.place is None and Plane.state == Plane.NONE and len(Car.asked_phone) == 1
    adapted(); check("the screen is noted as lent", until(kept_off, 100)); advance(300); Car.menu(word); advance(3000)
    check("then it is the car's: nothing is asked or shown", theirs() and not Car.asked_menu, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS), Car.asked_phone, Plane.place, Plane.state, Car.stream)); advance(5000); check("and it stays so", theirs(), (Car.asked_phone, Plane.place, Plane.state))
    Car.menu(Car.OTHER); check("CarPlay comes afterwards", back_now(), (props, Car.asked_menu)); ends_well()


def adaptercall(): adaptercamera(1)


def adaptercovered():
    """the display goes to something else then, and the menu says nothing of it"""
    adapted(takes=None, then=lambda: setattr(Plane, "covered", True)); advance(6000); check("it is not asked meanwhile", len(Car.asked_phone) == 1, Car.asked_phone); Plane.covered = False; check("CarPlay comes when it is over", back_now(12000), (props, Car.asked_menu)); ends_well()


def adaptermenu():
    """the driver opens the car's own CarPlay page then"""
    adapted(takes=None); check("it waits", until(kept_off, 100)); advance(300); Car.menu(3); advance(40)
    check("that counts: the screen is not noted as lent any more", Car.get(Car.SCREEN + 0x1C) != 1 and Car.get(Car.STATUS) == 3, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS))); advance(3500); check("nor later", Car.get(Car.SCREEN + 0x1C) != 1, Car.get(Car.SCREEN + 0x1C))


def adapterend():
    """the app is closed then"""
    adapted(takes=None); check("it waits", until(kept_off, 100)); advance(300); ends_well()


def adapterpulled():
    """the adapter is pulled out then"""
    adapted(takes=None); check("it waits", until(kept_off, 100)); advance(300); n = Car.says.count(3); Car.unplug(); advance(600); check("that is seen at once, and nobody is asked", props["car"] == 1 and Car.get(Car.SCREEN + 0x1C) == 0 and Car.says.count(3) == n, (props, Car.get(Car.SCREEN + 0x1C), Car.says))
    Car.connect(); check("and CarPlay comes with the next connection", back_now(12000), (props, Car.asked_menu)); ends_well()


def adapterhome():
    """the driver leaves full view then"""
    adapted(); check("it waits", until(kept_off, 100)); advance(300); place(3); advance(4000); check("this app stays, and the car's own page does not come", not Car.asked_menu and props["live"] == 0 and Car.get(Car.STATUS) == Car.OTHER, (Car.asked_menu, props, Car.took_at))
    check("the screen is the car's again", Car.get(Car.SCREEN + 0x1C) == 0 and not Car.stream, Car.get(Car.SCREEN + 0x1C)); place(4); press(2, 1); check("back in full view it comes", back_now(12000), props); ends_well()


def adapterleft(how=lambda: place(3)):
    """he leaves full view, or stops it, and the iPhone does not take the screen again: it is not asked for a screen that nobody wants"""
    adapted(takes=None); check("it waits", until(kept_off, 100)); advance(300); how(); check("the page says so at once", until(lambda: props["live"] == 0, 500), props); advance(7000)
    check("it is not asked any more", len(Car.asked_phone) == 1 and not Car.asked_menu, (Car.asked_phone, Car.asked_menu)); check("the screen is the car's again", Car.get(Car.SCREEN + 0x1C) == 0 and Car.get(Car.STATUS) == Car.OTHER and not Car.stream, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS)))
    place(4); press(2, 1); check("afterwards it opens as ever", back_now(12000), (props, Car.asked_menu)); ends_well()


def adapterstop(): adapterleft(lambda: press(2, 0))


def adapterstopgo():
    """he stops it and wants it again, both while it is waited for"""
    adapted(); advance(200); press(2, 0); advance(200); check("stopped", props["live"] == 0, props); press(2, 1); check("wanted again: the page says so at once", until(lambda: props["live"] == 1, 500), props); adapter_shown(); ends_well()


def adapterslow():
    """the decoder is still being opened when it gives the screen back"""
    gave = by_adapter(); Plane.busy_until = now + 2500; check("it gives the screen back", until(lambda: gave, 9000), (gave, props)); check("noted as lent soon after", until(kept_off, 200), Car.get(Car.SCREEN + 0x1C)); adapter_shown(12000); ends_well()


def adapternew():
    """a further session begins then, which may never take the screen: it is allowed once more"""
    adapted(takes=None); check("it waits", until(kept_off, 100)); advance(300); Car.tell(); check("the picture comes", back_now(15000), (props, Car.asked_menu)); advance(1000); ends_well()


def adapterseen():
    """pictures of a usual iPhone have been seen when it gives the screen back: it is let go, as ever"""
    connected(); live(); advance(2000); Car.put(Car.PHONE_SAYS, 2); Car.put(Car.SCREEN + 0x1C, 0); Car.stop(); advance(1500); check("the page is there again", props["live"] == 0 and Car.get(Car.SCREEN + 0x1C) == 0, props); advance(5000); check("and it is not asked again", props["live"] == 0 and len(Car.asked_phone) == 1, (props, Car.asked_phone))


def reverse_left():
    """an app before this one broke off while the camera was on: "CarPlay" is still noted"""
    connected(); Car.menu(0); advance(300); Car.put(Car.STATUS, 3); Car.put(Car.INPUT + 0x38, 0); press(2, 1); advance(5000)
    check("the phone is not asked during the camera", not Car.asked_phone and Plane.place is None and props["lent"] == 1, (Car.asked_phone, props))
    Car.menu(3); check("after it the picture comes, and not the unit's own page", until(lambda: props["live"] == 2, 6000) and not Car.asked_menu, (props, Car.asked_menu))


def reverse_cross():
    """a call comes during the camera, and is over between two looks of the app"""
    connected(); live(); advance(1500); Car.menu(0); advance(1000); check("lent", props["lent"] == 1, props)
    Car.crossing = 1; Car.menu(1); check("the picture comes back", until(lambda: props["live"] == 2, 6000) and not Car.crossing, (props, Car.crossing))
    advance(4000); check("and the page is told that it is over", props["lent"] == 0, props)


def replugged(first=0, away=1000, there=3000, home=False, after=lambda: None):
    """the iPhone's connection ends and comes back while the camera or a call has the screen: seen in a car by mazzarin. DiPO.exe then has the car as the owner, though the menu's last word is still the camera's"""
    connected(); live(); advance(2000); Car.menu(first); advance(2000)
    if home: place(3); advance(1000)
    Car.unplug(); advance(away); Car.connect(); advance(there); n = len(Car.says); after(); Car.menu(3); advance(300)
    check("the menu says CarPlay at the end: the car's own page is not called up", not Car.asked_menu, (Car.asked_menu, props))
    if home: advance(5000); place(4)
    check("and the picture is back", until(lambda: props["live"] == 2 and Car.stream, 9000) and not Car.asked_menu and tap(), (Car.asked_menu, props)); return n
def camerareplug(): replugged()
def camerareplugsoon():
    """each moment at which the camera can end around the iPhone's return"""
    replugged(there=350)
    for there in (0, 100, 290, 310, 420, 700, 1200, 2500):
        Car.asked_menu.clear(); advance(3000); Car.menu(0); advance(1500); Car.unplug(); advance(700); Car.connect(); advance(there); Car.menu(3)
        check("%d ms after it connects" % there, until(lambda: props["live"] == 2 and Car.stream, 12000) and not Car.asked_menu, (Car.asked_menu, props))
def camerareplughome(): replugged(home=True)
def camerareplugcall(): replugged(1)
def camerareplugmoment(): replugged(away=5)
def camerareplugafter():
    """the camera ends while the iPhone is still away"""
    connected(); live(); advance(2000); Car.menu(0); advance(2000); Car.unplug(); advance(1500); check("the page says that there is no iPhone", now_is("car", "live") == (1, 0), props)
    Car.menu(3); advance(1500); check("nothing is lent any more", Car.get(Car.SCREEN + 0x1C) == 0 and Car.get(Car.STATUS) not in (0, 1) and props["lent"] != 1, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS), props))
    Car.connect(); check("the iPhone comes back: so does the picture", until(lambda: props["live"] == 2 and Car.stream, 9000) and not Car.asked_menu and tap(), (Car.asked_menu, props))
    Car.menu(0); advance(2000); Car.menu(3); check("and after the next camera", until(lambda: props["live"] == 2 and Car.stream, 9000) and not Car.asked_menu, (Car.asked_menu, props))
def camerareplugend():
    connected(); live(); advance(2000); Car.menu(0); advance(2000); Car.unplug(); advance(1000); Car.connect(); advance(2000); timers.clear(); threads.append(gui); gui.wake, gui.then = now, lambda: 0; advance(3000)
    check("the app is closed meanwhile: the menu's word is the camera's again", Car.get(Car.STATUS) == 0 and "exit 0" in the_log(), Car.get(Car.STATUS))


def camera_home(first=0):
    """full view is left by the key for the home screen while the camera or a call has the screen. Later the menu says "CarPlay" all the same"""
    props["live"] == 2 or live(); advance(1500); n = len(Car.says); Car.menu(first); advance(2000); place(3); advance(1000)
    check("on the home screen meanwhile: nothing is said, and there is no picture", Car.says[n:] == [] and Plane.place is None and not Car.stream and props["live"] == 0, (Car.says[n:], Plane.place, props))
    return n


def not_called(n, name): check(name + ": the car's own page is not called up, and the car has the screen", not Car.asked_menu and not Car.stream and not Car.says[n:] and Car.get(Car.SCREEN + 0x1C) == 0 and props["live"] == 0 and props["lent"] == 0, (Car.asked_menu, Car.says[n:], Car.get(Car.SCREEN + 0x1C), props))
def full_again(): place(4); return until(lambda: props["live"] == 2 and Car.stream, 6000) and not Car.asked_menu


def camerahome():
    connected()
    for first, name in ((0, "the camera is over"), (1, "a call is over")):
        n = camera_home(first); Car.menu(3); advance(5000); not_called(n, name)
        check("and in full view CarPlay is back", full_again(), (props, Car.says[n:]))


def camerahomeback():
    connected(); n = camera_home(); place(4); advance(1500)
    check("in full view again, and the camera is still on: it is waited for", props["live"] == 1 and not Car.says[n:] and Plane.place is None and Car.knows(), (props, Car.says[n:]))
    Car.menu(3); check("after it the picture is back", until(lambda: props["live"] == 2, 6000) and not Car.asked_menu, (props, Car.says[n:]))


def camerahomecall():
    connected(); n = camera_home(); Car.menu(1); advance(2000); Car.menu(0); advance(2000); Car.menu(3); advance(5000); not_called(n, "a call too, and both are over")
    check("and in full view CarPlay is back", full_again(), props)


def camerahomeend():
    connected(); n = camera_home(); end_it(); advance(3000)
    check("then the app ends: the camera is noted again, and nothing is said", "exit 0" in the_log() and Car.get(Car.STATUS) == 0 and Car.get(Car.SCREEN + 0x1C) == 1 and not Car.says[n:], (Car.get(Car.STATUS), Car.says[n:]))
    Car.menu(3); advance(1500); check("and the car's own CarPlay page comes after it as ever", Car.asked_menu)


def camerahomeother():
    connected(); n = camera_home(); Car.menu(2); advance(4000); not_called(n, "the radio comes after it"); check("and that is noted", Car.get(Car.STATUS) == 2, Car.get(Car.STATUS))
    check("in full view CarPlay is back", full_again(), props)


def camerahomeunplug():
    connected(); camera_home(); Car.unplug(); advance(1000); Car.menu(Car.OTHER); advance(2000); place(4); Car.connect()
    check("the iPhone is unplugged meanwhile: the next one opens as ever", until(lambda: props["live"] == 2, 9000), props)


def early4():
    put(HOME + "data\\dim-60"); put(HOME + "data\\dim-chip"); Dim.begin(); start(); place(3); press(2, 1); advance(500); Dim.server(); advance(500)
    Car.connect(); soon_done.clear(); Car.hum(); Car.put(Car.SESSION, 3); Dim.connect(); advance(400); Car.put(Car.SESSION, 4); Car.first_word(); then = now
    until(lambda: 3 in Car.says, 4000); check("an iPhone that has just connected is asked a second later: at once, the unit's own CarPlay page came", 950 <= now - then <= 1200, now - then)
    check("the choice of the video chip from 0.3.0 does not count any more", until(lambda: props["dim"] == 5, 5000) and "decoding on the processor" in the_log(), props)
    end_it(); check("an orderly end is not taken for one that the map has caused", not [f for f in os.listdir(real(HOME + "data")) if f.startswith(("map-try", "key-try"))], os.listdir(real(HOME + "data")))


def fuel():
    """the fuel use and that of the last kilometre, as the log last had them: the page does not get them"""
    import re
    return tuple(int(n) for n in re.findall(r"\[car\] state .* average (-?\d+), last km (-?\d+)", the_log())[-1])


def ranged(): return ([int(x) for x in re.findall(r"state -?\d+, range (-?\d+),", the_log())] or [None])[-1]
def carvalues():
    Vehicle.begin(); start(); check("nothing is asked before the page wants it", not Vehicle.calls and now_is("carState") == (0,) and props.get("range", -1) == -1, props)
    place(3); press(13, 1); advance(1500); check("nor while the car drives in on the page", not Vehicle.calls)
    advance(4000); check("each source stood under its mark at its first call, and none is left", Vehicle.marked == [True] * 2 and not [f for f in os.listdir(real(HOME + "data")) if f.startswith("asking")], (Vehicle.marked, os.listdir(real(HOME + "data"))))
    check("the values are there", now_is("carState", "tyre0", "tyre1", "tyre2", "tyre3") == (1, 2400, 2400, 2350, 2400), props); check("the fuel use is in the log alone; the range goes to the page too (0.8.0: it shows it only if the driver has turned that on)", fuel() == (202, 185) and props.get("range") == 90 and "average" not in props and "recent" not in props, (fuel(), props))
    check("the log has them in plain words", "state 1, range 90, average 202, last km 185 (tenths of a litre), tyres 2400 2400 2350 2400" in the_log(), the_log()[-600:])
    Vehicle.live[9] = 0; advance(3500); check("a range of 0 is one", ranged() == 0); Vehicle.live[9] = -5; advance(3500); check("nonsense is not", ranged() == -1); Vehicle.live[3:6] = [4, 2, 2]; Vehicle.live[9] = 70; advance(3500); check("nor what the car has not filled in", ranged() == -1)
    Vehicle.live[3:6] = [0, 0, 0]; Vehicle.average = Vehicle.recent = 0; Vehicle.tyres[:] = [0, 255, 161, 72]; advance(3500); check("tyres and fuel that are none", ranged() == 70 and now_is("tyre0", "tyre1", "tyre2", "tyre3") == (-1, -1, -1, 1800) and fuel() == (-1, -1), (fuel(), props))
    n = len(Vehicle.calls); advance(10000); check("about once a second", 9 <= sum(c == "live" for c in Vehicle.calls[n:]) + sum(c == "settings" for c in Vehicle.calls[n:]) / 5 <= 11, Vehicle.calls[n:])
    press(13, 0); n = len(Vehicle.calls); advance(5000); check("the page does not show them: not asked", len(Vehicle.calls) == n)
    place(4); Car.connect(); advance(1200); live(); n = len(Vehicle.calls); press(13, 1); advance(5000); check("not during CarPlay, whatever the page says", len(Vehicle.calls) == n)
    press(2, 0); advance(3000); check("after it again", len(Vehicle.calls) > n); place(2); advance(300); n = len(Vehicle.calls); advance(4000); check("not while the app is closed", len(Vehicle.calls) == n)


def png_head(wide, high, more=0, depth=8, long=13):
    import struct, zlib
    head = struct.pack(">IIBBBBB", wide, high, depth, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", long) + b"IHDR" + head + struct.pack(">I", zlib.crc32(b"IHDR" + head)) + b"\0" * more


def owncar():
    """0.8: the owner's own picture of the car, auto.png of a USB stick. Only read there, copied to the app's data, and refused with a reason"""
    Vehicle.begin(); start(); place(4); advance(300)
    check("as installed: none", now_is("ownCar") == (0,) and "ownSaid" not in props and not os.path.exists(real(HOME + "data\\auto.png")), props)
    press(49, 1); check("no stick: said", now_is("ownCar", "ownSaid") == (0, -1), props)
    os.makedirs(real("\\UH1")); put("\\UH1\\holiday.jpg", b"mine"); press(49, 1); check("a stick without auto.png: said", now_is("ownCar", "ownSaid") == (0, -2), props)
    put("\\UH1\\auto.png", png_head(660, 278, (1 << 20) - 32)); press(49, 1); check("over a megabyte: refused", now_is("ownCar", "ownSaid") == (0, -3), props)
    put("\\UH1\\auto.png", b"\xff\xd8\xff\xe0" + b"J" * 5000); press(49, 1); check("a JPEG under that name: refused", now_is("ownCar", "ownSaid") == (0, -4), props)
    put("\\UH1\\auto.png", png_head(660, 278)[:20]); press(49, 1); check("a few bytes: refused", now_is("ownCar", "ownSaid") == (0, -4), props)
    put("\\UH1\\auto.png", png_head(0, 278, 100)); press(49, 1); check("no width: refused", now_is("ownCar", "ownSaid") == (0, -4), props)
    put("\\UH1\\auto.png", png_head(660, 278, 100, depth=16)); press(49, 1); check("16 bits a colour: refused", now_is("ownCar", "ownSaid") == (0, -4), props)
    put("\\UH1\\auto.png", png_head(660, 278, 100, long=14)); press(49, 1); check("a first chunk of another length: refused", now_is("ownCar", "ownSaid") == (0, -4), props)
    put("\\UH1\\auto.png", png_head(1321, 500, 100)); press(49, 1); check("too wide: refused", now_is("ownCar", "ownSaid") == (0, -5), props)
    put("\\UH1\\auto.png", png_head(1300, 581, 100)); press(49, 1); check("too high: refused", now_is("ownCar", "ownSaid") == (0, -5), props)
    check("nothing was kept of all that", not os.path.exists(real(HOME + "data\\auto.png")) and not os.path.exists(real(HOME + "data\\set-own")) or open(real(HOME + "data\\set-own"), "rb").read() == b"\0", os.listdir(real(HOME + "data")))
    first = png_head(1320, 580, (1 << 20) - 33); put("\\UH1\\auto.png", first); press(49, 1)
    check("the largest that is taken: copied whole, and the page is told", now_is("ownCar", "ownSaid") == (1, 1) and open(real(HOME + "data\\auto.png"), "rb").read() == first and open(real(HOME + "data\\set-own"), "rb").read() == b"\1", props)
    put("\\UH1\\auto.png", b"no picture"); press(49, 1); check("a bad one after it: said, and the first stays", now_is("ownCar", "ownSaid") == (1, -4) and open(real(HOME + "data\\auto.png"), "rb").read() == first, props)
    second = png_head(660, 278, 3000); put("\\UH1\\auto.png", second); press(49, 1); check("another one takes its place", now_is("ownCar", "ownSaid") == (1, 1) and open(real(HOME + "data\\auto.png"), "rb").read() == second, props)
    check("the stick is as it was: only read", sorted(os.listdir(real("\\UH1"))) == ["auto.png", "holiday.jpg"] and open(real("\\UH1\\auto.png"), "rb").read() == second, os.listdir(real("\\UH1")))
    advance(1500); check("the log says sizes, and no name of anything", "[own] a picture of 3033 bytes, 660 x 278: 1" in the_log(), [x for x in the_log().splitlines() if "[own]" in x][-4:])
    press(49, 0); check("the car it came with again: the copy is gone", now_is("ownCar", "ownSaid") == (0, 0) and not os.path.exists(real(HOME + "data\\auto.png")) and open(real(HOME + "data\\set-own"), "rb").read() == b"\0", props)


def owncarkept():
    """it is there again after a restart, and one whose file is gone is none"""
    Vehicle.begin(); put(HOME + "data\\set-own", b"\1"); put(HOME + "data\\auto.png", png_head(660, 278, 3000)); start(); place(4); advance(300)
    check("kept: shown again", now_is("ownCar") == (1,), props); check("under the mark at first", open(real(HOME + "data\\own-try"), "rb").read() == b"\1"); advance(7000); check("which goes after five seconds", open(real(HOME + "data\\own-try"), "rb").read() == b"\0")


def owncarcrash():
    """the app ended while the page read the picture: the next start does not show it again"""
    Vehicle.begin(); put(HOME + "data\\set-own", b"\1"); put(HOME + "data\\own-try", b"\1"); put(HOME + "data\\auto.png", png_head(660, 278, 3000)); start(); place(4); advance(300)
    check("the mark of a reading that did not end: the car it came with, and remembered so", now_is("ownCar") == (0,) and open(real(HOME + "data\\set-own"), "rb").read() == b"\0" and open(real(HOME + "data\\own-try"), "rb").read() == b"\0", props)
    advance(1500); check("said in the log", "the app ended while the page read the owner's picture" in the_log())
    check("the file is kept, and the page hears that it may be tried again", now_is("ownKept") == (1,) and os.path.exists(real(HOME + "data\\auto.png")), props)
    press(49, 2); check("asked for: shown once more, under the mark", now_is("ownCar", "ownKept") == (1, 0) and open(real(HOME + "data\\set-own"), "rb").read() == b"\1" and open(real(HOME + "data\\own-try"), "rb").read() == b"\1", props)
    press(49, 0); check("the car it came with: nothing is kept to try", now_is("ownCar", "ownKept") == (0, 0), props); press(49, 2); check("and then there is nothing to show again", now_is("ownCar", "ownKept") == (0, 0) and open(real(HOME + "data\\set-own"), "rb").read() == b"\0", props)
    os.makedirs(real("\\UH1")); put("\\UH1\\auto.png", png_head(660, 278, 3000)); press(49, 1)
    check("taken anew: shown, under the mark", now_is("ownCar", "ownSaid") == (1, 1) and open(real(HOME + "data\\own-try"), "rb").read() == b"\1", props)
    advance(7000); check("five seconds later the mark is gone", open(real(HOME + "data\\own-try"), "rb").read() == b"\0", props)


def owncarlost():
    Vehicle.begin(); put(HOME + "data\\set-own", b"\1"); start(); place(4); advance(300)
    check("the mark without the file: the car it came with", now_is("ownCar") == (0,), props)


def carkept():
    Vehicle.begin(); put(HOME + "data\\set-auto", b"\1"); put(HOME + "data\\set-tab", b"\0"); put(HOME + "data\\asking-live", b"0.0.1")
    start(); check("what was chosen is there again", now_is("autoCarPlay", "homeButton") == (1, 0), props); place(3); press(13, 1); advance(6000)
    check("a mark of an older version does not count", now_is("carState") == (1,) and ranged() == 90, props)
    check("an iPhone that comes opens CarPlay: off after installing, from 0.6.1 on", now_is("autoConnect") == (0,), props); press(17, 1); check("on, and kept", now_is("autoConnect") == (1,) and open(real(HOME + "data\\set-connect2"), "rb").read() == b"\1", props); press(17, 0); check("and off", now_is("autoConnect") == (0,) and open(real(HOME + "data\\set-connect2"), "rb").read() == b"\0", props)
    check("0.7.0: Waze, the car's own paint and wheels, as installed", now_is("navApp", "paint", "wheel", "model", "scene") == (0, 0, 0, 0, 0), props)
    for what, name, file in ((39, "navApp", "nav"), (44, "paint", "paint"), (45, "wheel", "wheel"), (50, "model", "model"), (51, "scene", "scene")):
        press(what, 2 if what == 39 else 7); check("%s chosen and kept" % name, props[name] == (2 if what == 39 else 7) and open(real(HOME + "data\\set-" + file), "rb").read()[0] == (2 if what == 39 else 7), props)
        press(what, -1); check("%s: what there is not is the first" % name, props[name] == 0 and open(real(HOME + "data\\set-" + file), "rb").read() == b"\0", props); press(what, 1)
    press(39, 3); check("there are three navigations", props["navApp"] == 0, props); press(39, 1)
    press(50, 4); press(48, 0); press(49, 0); check("the car chosen is not touched by its neighbours, the adapter and the own picture", props["model"] == 4 and open(real(HOME + "data\\set-model"), "rb").read() == b"\4", props)
    press(10, 0); press(11, 1); check("changed and kept", now_is("autoCarPlay", "homeButton") == (0, 1) and [open(real(HOME + "data\\set-" + f), "rb").read() for f in ("auto", "tab")] == [b"\0", b"\1"], props)


def carother():
    start(); place(3); press(13, 1); advance(9000); check("a unit that is no IHU 3.2: nothing is asked, and it is said", not Vehicle.calls and now_is("carState", "tyre0") == (-1, -1), props)


def carboth(): put("\\Windows\\DDI_SGX.dll"); Vehicle.begin(); start(); place(3); press(13, 1); advance(9000); check("one with both drivers: not asked either", not Vehicle.calls and props["carState"] == -1, props)


def carodd():
    Vehicle.begin(); Vehicle.long = 8; start(); place(3); press(13, 1); advance(9000); check("a block of another size: nothing of it is used, the others are", now_is("carState") == (1,) and ranged() == -1 and fuel()[0] == 202 and Vehicle.calls.count("live") == 2, (props, Vehicle.calls))


def carmissing():
    Vehicle.begin(); Vehicle.missing = "GetTirePressure"; start(); place(3); press(13, 1); advance(9000); check("a function that is not there: the others are asked", now_is("carState", "tyre0") == (1, -1) and ranged() == 90 and fuel()[0] == -1 and "settings" not in Vehicle.calls, props)
    check("no mark is left", not [f for f in os.listdir(real(HOME + "data")) if f.startswith("asking")])


def carleft():
    Vehicle.begin(); version = re.search(r"(?m)^VersionName\s*=\s*(\S+)", open(os.path.join(os.path.dirname(os.path.dirname(PKG)), "app.conf"), encoding="utf-8").read()).group(1)
    put(HOME + "data\\asking-settings", version.encode()); start(); place(3); press(13, 1); advance(9000)
    check("the app ended while it asked for the tyres: they are left out, the rest is there, and the page can say so", "settings" not in Vehicle.calls and now_is("carState", "tyre0") == (-2, -1) and ranged() == 90, props)
    press(14, 0); advance(5000); check("asked once more when that is wanted", "settings" in Vehicle.calls and now_is("carState", "tyre0") == (1, 2400), props)


def carhang():
    Vehicle.begin(); Vehicle.hangs = "settings"; start(); place(3); press(13, 1); until(lambda: "settings" in Vehicle.calls, 9000); check("a call does not come back", "settings" in Vehicle.calls); timers.clear(); then = now
    advance(15000); check("some time is given to it", Vehicle.ended is None); advance(10000); check("then the app ends", Vehicle.ended and 18000 < Vehicle.ended - then < 24000, Vehicle.ended); check("the mark stays for the next start, and the log says why", os.path.exists(real(HOME + "data\\asking-settings")) and "has not come back" in the_log())


def carhanglater():
    Vehicle.begin(); start(); place(3); press(13, 1); advance(9000); check("all is well at first, and no mark is left", ranged() == 90 and not os.path.exists(real(HOME + "data\\asking-live")), props)
    n = len(Vehicle.calls); Vehicle.hangs = "live"; until(lambda: "live" in Vehicle.calls[n:], 9000); timers.clear(); then = now; advance(26000)
    check("a later call does not come back: the app ends, and its mark is there", Vehicle.ended and 18000 < Vehicle.ended - then < 24000 and os.path.exists(real(HOME + "data\\asking-live")) and not os.path.exists(real(HOME + "data\\asking-settings")), (Vehicle.ended, os.listdir(real(HOME + "data"))))


def carhangdll():
    Vehicle.begin(); Vehicle.hangs = "dll"; start(); place(3); press(13, 1); until(lambda: "dll" in Vehicle.calls, 9000); check("the loading of a DLL does not come back", "dll" in Vehicle.calls); timers.clear(); then = now; advance(26000)
    check("the app ends too, and the mark is there", Vehicle.ended and 18000 < Vehicle.ended - then < 24000 and os.path.exists(real(HOME + "data\\asking-live")), (Vehicle.ended, os.listdir(real(HOME + "data"))))


def carhangphone():
    Vehicle.begin(); Vehicle.hangs = "live"; start(); place(4); Car.connect(); advance(1200); live(); press(2, 0); advance(1500); press(13, 1); until(lambda: "live" in Vehicle.calls, 9000); timers.clear(); advance(26000)
    check("it hangs with an iPhone there: the app ends, and the unit has its own CarPlay again", Vehicle.ended and picture_size()[:2] == (748, 480), (Vehicle.ended, picture_size()))


def logstick():
    put(HOME + "data\\out\\view-0004.log", b"run 4"); start(); place(3); press(15, 0); check("it is on its way", props["logSaid"] == 1, props); advance(1500); check("no stick: said", props["logSaid"] == 3, props)
    os.makedirs(real("\\UH1")); put("\\UH1\\holiday.jpg", b"mine"); advance(11000); check("nothing goes to a stick by itself", os.listdir(real("\\UH1")) == ["holiday.jpg"], os.listdir(real("\\UH1")))
    press(15, 0); advance(1500); to = real("\\UH1\\CarPlayV60-zaznam"); check("a tap: the last runs are there, and this one", props["logSaid"] == 2 and sorted(os.listdir(to)) == ["view-0004.log", "view-0005.log"] or sorted(os.listdir(to))[0] == "view-0004.log", (props, os.listdir(to)))
    mine = open(os.path.join(to, sorted(os.listdir(to))[-1]), encoding="latin-1", newline="").read(); check("with all that was logged until then", "command 15, 0" in mine and mine in the_log(), mine[-300:]); check("and what was on the stick is untouched", open(real("\\UH1\\holiday.jpg"), "rb").read() == b"mine")


def logstickstart():
    """V60 0.8.2: the log of the small program that opens the app after the unit has started goes to the stick too"""
    put(HOME + "data\\out\\start.log", b"[start] 61 s after the unit was switched on\r\n"); os.makedirs(real("\\UH1")); start(); place(3); press(15, 0); advance(1500); to = real("\\UH1\\CarPlayV60-zaznam")
    check("saved, with the small program's log as it is", props["logSaid"] == 2 and "start.log" in os.listdir(to) and open(os.path.join(to, "start.log"), "rb").read() == b"[start] 61 s after the unit was switched on\r\n", (props, os.listdir(to)))
    check("and this run's own", any(f.startswith("view-") for f in os.listdir(to)), os.listdir(to))


def logstickphone():
    """beside an iPhone only what somebody asks for goes to the stick"""
    os.makedirs(real("\\UH1")); connected(); live(); advance(1000); press(15, 0); advance(1500); to = real("\\UH1\\CarPlayV60-zaznam"); check("a tap with an iPhone there: saved", props["logSaid"] == 2 and len(os.listdir(to)) == 1, props)
    size = lambda: os.path.getsize(os.path.join(to, os.listdir(to)[0])); n = size(); advance(25000); check("then nothing is added while it is there", size() == n, size() - n)
    Car.unplug(); advance(12000); check("and what came since is added once it is unplugged", size() > n, size() - n)


def logstickcrash():
    """the unit's own notes of its restarts go along: the four newest by date, of each the files that say what failed, and nothing else of them"""
    os.makedirs(real("\\UH1")); at = "\\HDD6\\ScreenShots_log\\"
    for name in ("998_20261228080000_R", "999_20261229080000_R", "001_20261230190000_R", "000_20261230180000_R", "002_20261230193300_R"):
        put(at + name + "\\HL.TXT", name.encode()); put(at + name + "\\Exception.log", b"x" * 100); put(at + name + "\\screen.bmp", b"a picture"); put(at + name + "\\VIN.txt", b"a number")
    put(at + "002_20261230193300_R\\Error.log", b"old" * 400000 + b"the end"); put(at + "003_20261230200000_DTC930086\\HL.TXT", b"a fault code"); put(at + "HL.TXT", b"loose"); put(at + "00a_20261230200000_R\\HL.TXT", b"odd")
    before = {f: open(os.path.join(d, f), "rb").read() for d, _, fs in os.walk(real("\\HDD6")) for f in fs}
    start(); place(3); press(15, 0); advance(4000); to = real("\\UH1\\CarPlayV60-zaznam"); got = sorted(f for f in os.listdir(to) if f.startswith("restart"))
    check("0.7.0: as installed they do not go along: the app's own log alone", not got and sorted(os.listdir(to)) == ["view-0001.log"] and props["logFull"] == 0 and "own notes of its restarts" not in the_log(), sorted(os.listdir(to)))
    check("and a line at the log's start and with the saving says what is chosen", the_log().count("[view] SensPlay %s: DiPO.exe " % re.search(r"(?m)^VersionName\s*=\s*(\S+)", open(os.path.join(os.path.dirname(os.path.dirname(PKG)), "app.conf"), encoding="utf-8").read()).group(1)) == 2 and "more in the log 0" in the_log(), [x for x in the_log().splitlines() if "[view] CarPlay" in x])
    press(47, 1); advance(200); check("asked for: kept", props["logFull"] == 1 and open(real(HOME + "data\\set-more"), "rb").read() == b"\1", props); press(15, 0); advance(300); until(lambda: props["logSaid"] != 1, 12000); advance(500); got = sorted(f for f in os.listdir(to) if f.startswith("restart")); days = ("20261229080000", "20261230180000", "20261230190000", "20261230193300")
    check("said to be saved", props["logSaid"] == 2, props["logSaid"])
    check("the four newest, though the numbers have gone round, and only what says what failed", got == sorted(["restart-%s_R-%s" % (d, f) for d in days for f in ("HL.TXT", "Exception.log")] + ["restart-20261230193300_R-Error.log"]), got)
    last = open(os.path.join(to, "restart-20261230193300_R-Error.log"), "rb").read(); check("of a large one the last megabyte", len(last) == 1 << 20 and last.endswith(b"the end"), len(last)); check("and the right ones", open(os.path.join(to, "restart-20261230190000_R-HL.TXT")).read() == "001_20261230190000_R")
    check("the unit's own are untouched", before == {f: open(os.path.join(d, f), "rb").read() for d, _, fs in os.walk(real("\\HDD6")) for f in fs}); check("the log on the stick tells of it", "restarts: 4, 9 files saved" in open(os.path.join(to, "view-0001.log"), encoding="latin-1").read())


def logstickfull():
    start(); place(3); put("\\UH1\\CarPlayV60-zaznam", b"a file of that name"); press(15, 0); advance(1500); check("the stick does not take it: said", props["logSaid"] == 4, props)


def hole():
    """the tab at the top of CarPlay that leads home, where the iPhone has no Dock as it is known"""
    connected(); live(); advance(2000); shape = drawn["shape"]; check("after installing it is there: the picture is drawn around it, in one go, without the slower program", props["homeButton"] == 1 and props["strip"] == 0 and len(shape) == 88 and "hole" not in drawn, (props["homeButton"], len(shape)))
    dots = [(round((x + 1) * 374, 2), round((1 - y) * 428, 2)) for x, y in zip(shape[::2], shape[1::2])]; upper, lower = dots[::2], dots[1::2]
    check("the strip goes from side to side, and to the lower edge", dots[:2] == [(0, 0), (0, 856)] and dots[-2:] == [(748, 0), (748, 856)] and all(q[1] == 856 and p[0] == q[0] for p, q in zip(upper, lower)) and all(p[0] <= q[0] + .01 for p, q in zip(upper, upper[1:])), dots)
    inner = [p for p in upper if p[1]]; check("the tab is where main.qml has it", max(p[1] for p in inner) == 28 and inner[0] == (216, 14) and inner[-1] == (308, 14), upper)
    check("with round corners", all(abs(((x - c) ** 2 + (y - 14) ** 2) ** .5 - 14) < .05 for x, y in inner for c in [230 if x < 262 else 294]), inner)
    n = len(Car.fingers); Car.touches.clear(); Car.touch(1, *[(260 + 2 * i, 70 + 8 * i) for i in range(70)]); advance(2500); check("a finger that slips off the tab is none of the iPhone's", len(Car.fingers) == n and not Car.touches, (len(Car.fingers) - n, Car.touches[:4]))
    for x, y in ((260, 96), (180, 70), (356, 70)):
        way = [(x, y + 5 * i) for i in range(40)]; Car.touches.clear(); Car.touch(1, *way); advance(1000); check("a swipe that begins beside it at %d,%d is" % (x, y), Car.touches == [(int(i < 39), x - 10, y - 56) for i, (x, y) in enumerate(way)], Car.touches[:4])
    check("and a tap", tap())
    press(16, 1); advance(500); check("a touch above the picture came: the tab goes up there, and the picture is whole", props["strip"] == 1 and len(drawn["shape"]) == 8 and os.path.exists(real(HOME + "data\\set-strip"))); check("all touches on the picture are the iPhone's", tap(260, 70))
    press(11, 0); advance(500); check("not wanted: the whole picture, and it is found out anew", len(drawn["shape"]) == 8 and props["homeButton"] == 0 and props["strip"] == 0); check("and all touches there are the iPhone's", tap(260, 70)); press(11, 1); advance(2500); check("wanted again", len(drawn["shape"]) == 88); place(3); advance(1500); check("never in the tile", len(drawn["shape"]) == 8 and "hole" not in drawn)


def dock_picture(icons=(235, 309, 384, 458), glass=(60, 140, 118), icon=(24, 128, 128), noise=3):
    """rows 758 to 855 of a picture with the iPhone's Dock, as measured in photos of the car: brightness, then colours. Shades of glass lie behind the icons, and each icon has a sign on it"""
    def dot(x, y, part):
        for at in icons:
            if at <= x < at + 58 and 778 <= y < 836: return 210 if part == 0 and at + 16 <= x < at + 42 and 794 <= y < 820 else icon[part]
        return glass[part] + (x * 7 + y * 3) % 5 * noise // 4 + (x // 60 if part == 0 else 0)
    return [bytes(dot(x, y, 0) for x in range(748)) for y in range(758, 856)], [bytes(dot(x & ~1, 2 * y, 1 + (x & 1)) for x in range(748)) for y in range(379, 428)]


def dock():
    """the car as one more icon in the iPhone's Dock"""
    Decoder.dock = dock_picture(); connected(); drawn.pop("icon", None); live(); advance(1200); at = place_of(10 + 530, 56 + 775, 58, 58)
    check("the Dock is found, and the icon lies in it", props["dock"] == 1 and drawn.get("icon") == at, (props["dock"], drawn.get("icon"), at)); check("the picture is whole, the tab is not there", len(drawn["shape"]) == 8 and drawn["at"] == place_of(10, 56, 748, 856), len(drawn["shape"]))
    check("mixed by its opacity, and the way of mixing is as it was", drawn["mixed"] == [(1, 0x303, 1, 0x303), (7, 7, 7, 7)], drawn["mixed"]); check("in every picture", drawn["icons"] >= 40, drawn["icons"])
    n = len(Car.fingers); Car.touches.clear(); Car.touch(1, *[(571 - 6 * i, 860) for i in range(60)]); advance(2500); check("a finger that begins on it is none of the iPhone's", len(Car.fingers) == n and not Car.touches, (len(Car.fingers) - n, Car.touches[:4]))
    for x, y in ((526, 860), (616, 860), (571, 810)):
        way = [(x, y - 5 * i) for i in range(40)]; Car.touches.clear(); Car.touch(1, *way); advance(1000); check("one that begins beside it at %d,%d is" % (x, y), Car.touches == [(int(i < 39), x - 10, y - 56) for i, (x, y) in enumerate(way)], Car.touches[:4])
    check("a tap at the tab's place too", tap(270, 70)); press(19, 1); advance(200); check("pressed: the other picture of it", drawn["pressed"], drawn.get("pressed")); press(19, 0); advance(200); check("and let go", not drawn["pressed"])
    for name, other in (("the Dock is hidden", None), ("three icons, which lie further on", dock_picture((272, 346, 421))), ("five", dock_picture((198, 272, 346, 421, 495))), ("a fifth at the free place", dock_picture((235, 309, 384, 458, 532)))):
        Decoder.dock = other; then = now; until(lambda: props["dock"] != 1, 3000); gone = now - then; n = drawn["icons"]; advance(600); check(name + ": the icon goes at once", gone < 700 and drawn["icons"] == n and props["dock"] == 0, (gone, drawn["icons"] - n, props["dock"])); check("its place is the iPhone's again", tap(571, 860))
        advance(1500); check("then the tab is there", props["dock"] == -1 and len(drawn["shape"]) == 88, (props["dock"], len(drawn["shape"]))); Decoder.dock = dock_picture(); advance(900); check("the Dock is back, and the icon", props["dock"] == 1 and drawn["icon"] == at and len(drawn["shape"]) == 8 and drawn["icons"] > n, (props["dock"], len(drawn["shape"])))
    for name, other in (("bright", dock_picture(glass=(200, 126, 130), icon=(24, 128, 128))), ("little between glass and icon", dock_picture(glass=(38, 131, 126), icon=(26, 128, 128), noise=1)), ("coloured icons as bright as the glass", dock_picture(glass=(90, 128, 128), icon=(90, 90, 80)))): Decoder.dock = other; advance(1500); check(name + ": still found", props["dock"] == 1, props["dock"])
    press(18, 1); advance(3000); n = drawn["icons"]; advance(500); check("under the home screen nothing of it is drawn", drawn["icons"] == n); press(18, 0); advance(300); check("and with CarPlay it is there at once", drawn["icons"] > n and props["dock"] == 1)
    place(3); advance(500); n = drawn["icons"]; advance(1500); check("not in the tile", drawn["icons"] == n); place(4); advance(900); check("in full view again", props["dock"] == 1 and drawn["icons"] > n); press(11, 0); advance(300); n = drawn["icons"]; advance(1000); check("not wanted: not there", drawn["icons"] == n and tap(571, 860)); press(11, 1); advance(900); check("wanted again", props["dock"] == 1 and drawn["icons"] > n)
    Car.phone_sends = False; Car.stop(); check("the log says it in few lines", 5 < the_log().count("[dock]") < 40, the_log().count("[dock]"))
    ways = [l.split("the way home: ")[1] for l in the_log().splitlines() if "the way home: " in l]
    check("0.8.3: and why the car is where it is, each time that changes and no more than thirty times", 3 <= len(ways) <= 30 and ways[0].startswith("the icon in the Dock; the Dock is there, the picture 748x856") and any(w.startswith("the tab at the top; the Dock is not found") for w in ways), ways[:4])


def dockstill():
    """CarPlay stands still from its first pictures on: the last one is looked at all the same"""
    Decoder.dock = dock_picture(); Car.burst = 3; connected(); drawn.pop("icon", None); press(2, 1); advance(3000); n = drawn.get("n", 0); check("found in the last picture", props["dock"] == 1 and "icon" in drawn, (props, n)); advance(1500); check("and nothing is drawn after that", drawn["n"] - n <= 3, drawn["n"] - n)


def dockmixless():
    """a graphics library without the function that mixes the icon in: CarPlay is drawn all the same, with the tab"""
    Vehicle.missing = "glBlendFuncSeparate"; Decoder.dock = dock_picture(); connected(); live(); advance(500)
    check("the picture is there, with the tab and no icon", props["live"] == 2 and props["dock"] == -1 and len(drawn["shape"]) == 88 and "icon" not in drawn and "mixed" not in drawn and "no glBlendFuncSeparate" in the_log(), props)


def dockless():
    """without the file of the icon: the tab"""
    os.remove(real(HOME + "app\\qml\\img\\lista.raw")); Decoder.dock = dock_picture(); connected(); live(); advance(500); check("the tab is there at once", props["dock"] == -1 and len(drawn["shape"]) == 88 and "icon" not in drawn and "no icon for the Dock" in the_log(), props)


def firststart():
    """the first start after installing draws the fastest way at once, whatever an earlier version has found, and only that one notes it"""
    os.remove(real(HOME + "data\\begin-fast")) if os.path.exists(real(HOME + "data\\begin-fast")) else None
    [put(HOME + "data\\" + f) for f in ("share-bad", "plain-try")]; Story.known = False
    connected(); live(); advance(4000); names = os.listdir(real(HOME + "data"))
    check("shared memory from the first pictures on, then the decoder's own", drawn["shared"] and "finished" not in drawn and "the decoder's own buffers: read as they should be" in the_log(), the_log()[-1500:])
    check("no trial of the slower ways, and drawn without anti-aliasing", "three, waited for" not in the_log() and "anti-aliasing: off" in the_log()); check("it is noted", "begin-fast" in names and "share-good" in names and "share-bad" not in names, names)


def firstbad():
    """a start after the first one leaves alone what the core has found"""
    [put(HOME + "data\\" + f) for f in ("share-bad",)]; connected(); live(); advance(4000); check("not used again", not drawn["shared"] and marks() == ["share-bad"], marks())


def maphome():
    map_on(60, pictures=3000); advance(1200); live(); check("the map is on the driver display", until(lambda: props["dim"] == 5, 3000) and Dim.on_ours(), props)
    for i in range(3):
        press(2, 0); press(13, 1); advance(400); n = Dim.given; advance(400 if not i else 6000)
        check("the round button, time %d: the home screen, and the map stays" % i, props["live"] == 0 and props["dim"] == 5 and Dim.on_ours() and (i or Dim.given > n + 10), (props, Dim.given - n)); press(13, 0); live(); advance(1000); check("CarPlay again, with the map", props["live"] == 2 and props["dim"] == 5 and Dim.on_ours(), props)


def camerahold():
    """seen in the car on 30 December 2026: the parking camera came on over the home screen, and at its end the menu said CarPlay, though this app was there. The car's own CarPlay page came and this app was ended. So the
    iPhone's screen is held on every page, and only covered"""
    connected(); check("the car has the screen", Car.get(Car.SCREEN + 0x1C) == 0); Car.menu(0); advance(18000); Car.menu(3); advance(1500); check("as it was in 0.3.1: the car's own page is called up", Car.asked_menu, Car.asked_menu)
    Car.asked_menu.clear(); Car.menu(6); advance(1000); press(18, 1); press(2, 1); check("held, on the home screen", until(lambda: props["live"] == 2, 6000), props); advance(4000); check("nothing of it is drawn", not drawn.get("n"), drawn.get("n"))
    for ms in (18000, 700, 60):
        Car.menu(0); advance(ms); check("the camera, %d ms: the page is told" % ms, props["lent"] == 1 or ms < 100, props); Car.menu(3); advance(6000)
        check("after it the car's own page is not called up, and it is held again", not Car.asked_menu and props["live"] == 2 and Car.get(Car.SCREEN + 0x1C) == 3, (Car.asked_menu, props))
    Car.menu(1); advance(5000); Car.menu(3); advance(6000); check("nor after a call", not Car.asked_menu and props["live"] == 2, (Car.asked_menu, props))
    Car.phone_takes(True); advance(1000); check("nor when the iPhone takes the screen by itself", not Car.asked_menu and props["live"] == 2, (Car.asked_menu, props))
    Car.menu(0); advance(3000); Car.unplug(); advance(1000); Car.connect(); advance(3000); Car.menu(3); advance(300); check("nor with an iPhone that came back meanwhile", not Car.asked_menu, (Car.asked_menu, props)); check("which is held too", until(lambda: props["live"] == 2 and Car.stream, 9000), props)
    n = len(Car.fingers); Car.touches.clear(); Car.touch(1, (300, 400), (300, 400)); advance(700); Car.touch(1, *[(300, 700 - 5 * i) for i in range(60)]); advance(1500); check("touches on the page are none of the iPhone's", len(Car.fingers) == n and not Car.touches, (len(Car.fingers) - n, Car.touches[:4]))
    drawn.pop("at", None); then = now; press(18, 0); check("opened: the picture is there at once", until(lambda: "at" in drawn, 1000) and now - then < 100 and drawn["at"] == place_of(10, 56, 748, 856), (now - then, drawn.get("at"))); advance(500); check("and takes a tap", tap())
    press(18, 1); advance(300); n = drawn["n"]; advance(1000); check("covered again", drawn["n"] == n); place(2); press(2, 0); press(18, 0); advance(2000); check("closed: the car has its screen again", Car.get(Car.SCREEN + 0x1C) == 0 and not Car.stream, Car.says)


def camerastays():
    """the home button during the reversing camera and just after it, and parking sensors that bring the camera again and again: another app that asked for full view then froze its unit (Lysview, issue 14)"""
    global layout
    connected(); live(); advance(1500)
    for on, off in ((3000, -1500), (3000, -200), (3000, 0), (3000, 30), (3000, 400), (3000, 1000), (3000, 2500), (300, -100), (60, 20)):
        full_asked.clear(); Car.menu(0)
        if off < 0: advance(on + off); place(3); advance(max(0, -off - 100)); Car.menu(3)
        else: advance(on); Car.menu(3); advance(off); place(3)
        advance(9000); check("home %d ms after the camera's end: this app asks for nothing, and CarPlay goes on in the tile" % off, not full_asked and not Car.asked_menu and props["live"] == 2 and props["layoutState"] == 3, (full_asked, Car.asked_menu, props))
        place(4); advance(1500); check("in full view it is there", props["live"] == 2, props)
    for i in range(12): Car.menu(0); advance((60, 250, 700)[i % 3]); Car.menu(3); advance((40, 300, 900, 1500)[i % 4])
    place(3); advance(500); Car.menu(0); advance(400); Car.menu(3); advance(9000)
    check("the camera a dozen times within seconds, then home: nothing is asked for, and the picture is there", not full_asked and not Car.asked_menu and props["live"] == 2, (full_asked, Car.asked_menu, props))
    ask = lambda: emit("fullScreenAsked()")
    ask(); advance(50); check("a tap: at once", len(full_asked) == 1, full_asked); full_asked.clear(); place(4); advance(1000)
    layout = (8, 320, 748, 576, 8, 499, 3); emit("notifyWillSetWidgetState()"); advance(20); ask(); advance(400); check("while the unit is moving the app: not yet", not full_asked, full_asked)
    emit("notifyDidSetWidgetState()"); then = now; advance(200); check("nor right after it", not full_asked, full_asked); advance(300); check("but then, once", len(full_asked) == 1 and full_asked[0] - then >= 300, (then, full_asked)); full_asked.clear()
    emit("notifyWillSetWidgetState()"); ask(); layout = (0, 0, 0, 0, 0, 0, 2); advance(100); emit("notifyDidSetWidgetState()"); advance(1500); check("not if the app is closed by then", not full_asked, full_asked)
    place(3); emit("notifyWillSetWidgetState()"); ask(); advance(5000); check("a unit that never says it is done does not keep a tap for ever", len(full_asked) == 1, full_asked)


def parkwindows():
    """the windows of the parking assistant: a message of the car's and the camera by turns, many times within ten seconds. Told of a car (another app) whose unit went down so. This app is to say no more than what each camera needs, and to ask for nothing"""
    connected(); live(); advance(1500)
    for name, words in (("messages", (5, 3)), ("messages and the camera", (5, 0, 5, 3)), ("the camera alone", (0, 3)), ("the camera, then the home screen for a moment", (0, 6))):
        for gap in (60, 170, 400, 900):
            full_asked.clear(); n, menu, k, end = len(Car.says), len(Car.asked_menu), 0, now + 10000
            while now < end: Car.menu(words[k % len(words)]); advance(gap); k += 1
            Car.menu(3); back = until(lambda: props["live"] == 2 and props["lent"] == 0, 9000); said = len(Car.says) - n; cameras = sum(words[i % len(words)] == 0 for i in range(k))
            check("%s, every %d ms: CarPlay is back, the unit was asked for nothing" % (name, gap), back and not full_asked and len(Car.asked_menu) == menu and props["layoutState"] == 4, (props["live"], props["lent"], full_asked, Car.asked_menu))
            check("and DiPO.exe was told no more than two things a camera, and one every three seconds (%d for %d)" % (said, cameras), said <= 2 * cameras + 4, (said, cameras, Car.says[n:][:12]))
    full_asked.clear(); [(Car.menu(0), advance(200), Car.menu(5), advance(200)) for _ in range(6)]; place(3); advance(300); Car.menu(3); advance(9000)
    check("home among them: it stays in the tile, nothing is asked for", not full_asked and not Car.asked_menu and props["layoutState"] == 3, (full_asked, Car.asked_menu, props))


def otherservice():
    """a call of another service, whose function has the number 0 too, is in the queue: not the menu's word of the camera"""
    connected(); live(); advance(1000); place(2); advance(1500); w32(Car.QUEUE + 20, 0x210000, 0); log = len(the_log()); place(4); press(2, 1)
    check("CarPlay is asked for and shown at once", until(lambda: props["live"] == 2, 3000) and "has just said" not in the_log()[log:], (props, the_log()[log:][-600:]))
    place(2); advance(1500); w32(Car.QUEUE + 20, MENU, 0); log = len(the_log()); place(4); press(2, 1); advance(3000); check("the menu's own is seen", "the menu has just said 0" in the_log()[log:], the_log()[log:][-600:])


def camerablips():
    """the camera comes on again at any moment after its end, as we tell DiPO.exe that something else is on the screen: the word of ours and the camera's must not be waited for as one"""
    connected(); live(); advance(1500); bad = []
    for ms in list(range(0, 62, 3)) + [80, 200, 460, 480, 500, 520, 560, 700]:
        for on in (400, 1100):                                # not shorter: a word of the camera's that comes in the 3 ms before ours is written over, and its end would then be news
            Car.menu(0); advance(500); Car.menu(3); advance(ms); Car.menu(0); advance(on); Car.menu(3); advance(1500)
            if not until(lambda: props["live"] == 2, 9000) or Car.asked_menu: bad.append((ms, on, len(Car.asked_menu)))
            Car.asked_menu.clear()
    check("the car's own page is never called up, and the picture comes back each time", not bad, bad)


# ---- the clock between the dials: hodiny.raw as dial.c draws it, computed here once more. 0.7.0: with its colours (the picture's other half), a plain background, the clock alone, and the song ----
TINTS = ((255, 255, 255), (0xA6, 0xCC, 0xF7), (0xF0, 0xD3, 0xA0), (0xB2, 0xDC, 0xC3))
def ink_of(c, part):
    r, g, b = (v * part // 256 for v in c)
    return 16 + (66 * r + 129 * g + 25 * b + 128) // 256, 128 + int((-38 * r - 74 * g + 112 * b) / 256), 128 + int((112 * r - 94 * g - 18 * b) / 256)
def dial_cover(Y, UV, x, y, c, w, h, stride, ink):
    if x < 0 or y < 0 or x + w > 640 or y + h > 384: return
    for j in range(h):
        for i in range(w):
            a = c[j * stride + i]
            if a: p = (y + j) * 640 + x + i; Y[p] += int((ink[0] - Y[p]) * a / 255)
    for j in range(y & ~1, y + h, 2):
        for i in range(x & ~1, x + w, 2):
            a = sum(c[(j + n // 2 - y) * stride + i + n % 2 - x] for n in range(4) if 0 <= j + n // 2 - y < h and 0 <= i + n % 2 - x < w)
            if a: p = (j // 2) * 640 + i; UV[p] += int((ink[1] - UV[p]) * a / 1020); UV[p + 1] += int((ink[2] - UV[p + 1]) * a / 1020)
def dial_fresh(plain):
    raw = open(os.path.join(PKG, "qml", "img", "hodiny.raw"), "rb").read()
    return (bytearray(b"\x10" * (640 * 384)), bytearray(b"\x80" * (640 * 192)), raw) if plain else (bytearray(raw[:640 * 384]), bytearray(raw[640 * 384:640 * 576]), raw)
INKS = TINTS + ((0x8F, 0xDD, 0xE0), (0xCD, 0xBD, 0xF5), (0xF5, 0xBF, 0xD0), (0xEF, 0xE5, 0x8F))      # 0.7.2: the clock's eight
FACES = ("dnesni", "oble", "patkove", "vysoke", "technicke", "siroke"); WEIGHTS = (300, 400, 500, 700, 900); STYLE_OLD = 0 | 2 << 3 | 1 << 6
styled = lambda f, w, s, c=0: f | w << 3 | s << 6 | c << 8
def dial_picture(hour, minute, weekday, day, month, date=1, tint=0, plain=0, english=0, face=None):
    """face, 0.7.2: the clock's look as one number (styled): its digits come out of qml/hodiny/<typeface>-<weight>.bin, the date goes down or up with their size, and both have the look's colour unless that is 0"""
    Y, UV, raw = dial_fresh(plain); at = 640 * 384 * 3 // 2; body = at + 61 * 12; lower = 0; colour = TINTS[tint]
    if face is not None:
        d = open(os.path.join(PKG, "qml", "hodiny", "%s-%d.bin" % (FACES[face & 7], WEIGHTS[face >> 3 & 7])), "rb").read(); g = [struct.unpack_from("<IHHHH", d, 12 * ((face >> 6 & 3) * 11 + k)) for k in (hour // 10, hour % 10, 10, minute // 10, minute % 10)]
        line = 150 + g[0][4] // 2; lower = line - 183; x = 320 - sum(k[3] for k in g) // 2 - 2
        if face >> 8: colour = INKS[face >> 8]
        for o, w, h, step, _ in g: dial_cover(Y, UV, x, line - g[0][4] - 6 + (0 if date else 26), d[33 * 12 + o:33 * 12 + o + w * h], w, h, w, ink_of(colour, 256)); x += step
    if date and english:
        small = letters_of("pismena-24.bin"); c, w = text_line(small, "%s %d %s" % ("Sunday Monday Tuesday Wednesday Thursday Friday Saturday".split()[weekday], day, "January February March April May June July August September October November December".split()[month - 1]), 380)
        dial_cover(Y, UV, 320 - w // 2, 205 + lower, c, w, small[0], 380, ink_of(colour, 204))
    for signs, y, part in (([hour // 10, hour % 10, 10, minute // 10, minute % 10], 102 if date else 128, 256), ([11 + weekday, 17 + day, 48 + month], 209 + lower, 204))[1 if face is not None else 0:2 if date and not english else 1]:
        g = [struct.unpack_from("<IHHHH", raw, at + 12 * k) for k in signs]; x = 320 - sum(k[3] for k in g) // 2 - 2
        for o, w, h, step, _ in g: dial_cover(Y, UV, x, y, raw[body + o:body + o + w * h], w, h, w, ink_of(colour, part)); x += step
    return Y, UV
def letters_of(name):
    d = open(os.path.join(PKG, "qml", "img", name), "rb").read(); tall, count = struct.unpack_from("<HH", d, 4)
    return tall, {code: (wide, at, over >> 4, over & 15) for code, wide, over, at in (struct.unpack_from("<HBBI", d, 8 + 8 * i) for i in range(count))}, d
def text_line(face, text, wide):
    """as letters_line() in letters.c: how much each dot is covered, `wide` across, and how far it went"""
    tall, all_, d = face; to = bytearray(wide * tall); x = used = 0; known = [all_[32 if ord(ch) == 0xA0 else ord(ch)] for ch in text if (32 if ord(ch) == 0xA0 else ord(ch)) in all_]; dots = all_.get(0x2026)
    fits = (known[0][2] + sum(k[0] for k in known) + known[-1][3] if known else 0) <= wide
    for n, (w, at, before, behind) in enumerate(known):
        last = not fits and dots and x + w + dots[0] > wide
        if last: w, at, before, behind = dots
        if not n: x = before
        if x + w > wide: break
        across = before + w + behind
        for j in range(tall):
            for i in range(across):
                if 0 <= x - before + i < wide: to[j * wide + x - before + i] = max(to[j * wide + x - before + i], d[at + j * across + i])
        x += w; used = min(x + behind, wide)
        if last: break
    return to, used
def song_picture(title, artist, plays=1, tint=0, plain=0):
    Y, UV, raw = dial_fresh(plain); large, small = letters_of("pismena-40.bin"), letters_of("pismena-24.bin"); part = 256 if plays else 150
    c, w = text_line(large, "\ue000", 64); dial_cover(Y, UV, 320 - w // 2, 92, c, w, large[0], 64, ink_of(TINTS[tint], part))
    if title: c, w = text_line(large, title, 380); dial_cover(Y, UV, 320 - w // 2, 160, c, w, large[0], 380, ink_of(TINTS[tint], part))
    if artist: c, w = text_line(small, artist, 380); dial_cover(Y, UV, 320 - w // 2, 208 if title else 168, c, w, small[0], 380, ink_of((0xB2, 0xBC, 0xC7), part))
    return Y, UV
def own_shown(want):
    """how far the layer on show is from that picture, at worst, in places all over it and in each of its three colours"""
    Y, UV = want; s = Dim.screen(Dim.shown()); worst = 0; byte = lambda v: 0 if v < 0 else 255 if v > 255 else v
    for y in range(0, 384, 3):
        for x in range(1, 640, 3):
            l = (Y[y * 640 + x] - 16) * 298 + 128; u = UV[(y // 2) * 640 + (x & ~1)] - 128; v = UV[(y // 2) * 640 + (x | 1)] - 128; p = 4 * ((y + 40) * 640 + x)
            worst = max(worst, abs(s[p] - byte((l + 516 * u) >> 8)), abs(s[p + 1] - byte((l - 100 * u - 208 * v) >> 8)), abs(s[p + 2] - byte((l + 409 * v) >> 8)))
    return worst
def dial_shown(*when, **look): return own_shown(dial_picture(*when, **look))
def guides(who): Car.put(0xD03B0, 0x206000); Car.put(0x206008, who)
WHEN = (12, 30, 6, 26, 12)
LANGUAGE = 0x409                                       # what Windows in the unit says its language is; whether the car's own setting reaches it is not known


def dial():
    """the clock between the dials: with an iPhone, and nobody guides"""
    global local_time
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); advance(1000)
    check("off, as after installing: the map is there, guided or not, and the clock's pictures are not even read", props["dialClock"] == 0 and Dim.on_ours() and dial_shown(*WHEN) > 40 and "between the dials" not in the_log(), props)
    press(20, 1); check("on: the clock and the date are there", until(lambda: Dim.on_ours() and dial_shown(*WHEN) < 12, 3000), dial_shown(*WHEN)); check("kept for the next start", now_is("dialClock", "dialIdle") == (1, 0) and open(real(HOME + "data\\set-idle"), "rb").read() == b"\0", props)
    n = len(Dim.led); advance(5000); check("drawn once, not again and again", len(Dim.led) - n <= 2, len(Dim.led) - n); check("CarPlay has its 60 a second", props["live"] == 2 and props["dim"] == 5, props)
    local_time[4:6] = [9, 7]; check("the next minute", until(lambda: dial_shown(9, 7, *WHEN[2:]) < 12, 1000) and props["clock"] == 9 * 60 + 7, props); local_time[1:4] = [2, 0, 1]; check("the next day", until(lambda: dial_shown(9, 7, 0, 1, 2) < 12, 1000) and (props["day"], props["month"], props["weekday"]) == (1, 2, 0), props)
    Dim.lead_to(*Dim.CAR); check("the car takes its layer back: ours again within a moment", until(lambda: Dim.on_ours() and dial_shown(9, 7, 0, 1, 2) < 12, 300), hex(Dim.shown()))
    local_time[0] = 2010; advance(600); check("a unit that does not know the time shows none, and the map is there", props["clock"] == -1 and dial_shown(9, 7, 0, 1, 2) > 40 and Dim.on_ours(), props); local_time[0] = 2026; advance(600)
    check("the car's own pictures were not drawn in", all(Dim.screen(a) == b"\x77" * (640 * 480 * 4) for a in Dim.CAR))
    press(4, 0); advance(600); check("the map's button off: the display is the car's, as it was", Dim.untouched() and Dim.pieces == 0, hex(Dim.shown())); press(4, 60); check("and on: the clock", until(lambda: Dim.on_ours() and dial_shown(9, 7, 0, 1, 2) < 12, 5000), props)
    press(20, 0); check("the clock off: the map", until(lambda: dial_shown(9, 7, 0, 1, 2) > 40 and Dim.on_ours(), 1000), props); advance(500); press(4, 0); advance(600); check("all is given back", Dim.untouched() and Dim.pieces == 0, hex(Dim.shown()))


def dialguide():
    """a route begins and ends"""
    put(HOME + "data\\set-clock", b"\1"); map_on(60, pictures=6000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); clock = lambda: Dim.on_ours() and dial_shown(*WHEN) < 12; map_ = lambda: Dim.on_ours() and dial_shown(*WHEN) > 40
    check("remembered from the last start: the clock", until(clock, 2000), props)
    for i in range(3):
        guides(1); check("the iPhone guides, time %d: its map" % i, until(map_, 400), props); n = len(Dim.led); advance(2000); check("which moves", i or len(Dim.led) - n > 100, len(Dim.led) - n)      # the emulator has pictures for the first time only
        guides(0); advance(1500); check("a moment without a route is no end", map_()); guides(1); advance(4000); check("nor does it come later", map_()); guides(0); advance(2500); check("a true end: not at once", map_()); check("but then the clock", until(clock, 1500), props)
    guides(2); advance(500); check("the car's own navigation guides: the display is the car's, as it was", Dim.untouched(), hex(Dim.shown())); guides(0); check("and afterwards the clock is there again", until(clock, 5000), props)
    check("said in the log", all(w in the_log() for w in ("between the dials: the iPhone's map", "between the dials: the app's own picture", "between the dials: the car's own", "a route is guided by the iPhone", "a route is guided by nobody")))
    guides(1); until(map_, 500); Car.menu(0); advance(3000); check("the camera does not disturb the map", map_()); Car.menu(3); advance(3000); check("nor its end", map_() and props["live"] == 2, props); guides(0); until(clock, 5000); Car.menu(0); advance(3000); check("nor the clock", clock()); Car.menu(3); advance(3000); check("nor that", clock() and props["live"] == 2, props)
    guides(1); until(map_, 500); Dim.alive = False; Car.unplug(); check("the cable is pulled during a route: the clock, though the route is still noted", until(clock, 6000), props); place(2); press(2, 0); advance(1000); check("CarPlay is closed: the clock stays, as the map does", clock())


def dialhold():
    """0.6.1: the map is not live for a moment during a route. In the car the clock was seen for a tenth of a second then; now the map's last picture stays, and the clock comes after two seconds only"""
    put(HOME + "data\\set-clock", b"\1"); map_on(60, pictures=20000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); clock = lambda: Dim.on_ours() and dial_shown(*WHEN) < 12; map_ = lambda: Dim.on_ours() and dial_shown(*WHEN) > 40
    guides(1); check("a route: the map", until(map_, 600), props); advance(1500)
    Dim.answers = "map"; lose(); seen = []
    for i in range(80): advance(25); seen.append(map_())
    log = the_log(); check("a picture is lost, and a whole one is asked for and comes", "a whole one is needed" in log and "a whole picture came" in log and len(asked_for()) == 1, asked_for())
    check("the map is there all the time: neither the clock nor the car's own picture in between", all(seen), [i for i, m in enumerate(seen) if not m][:10])
    check("why, and how long it took, is in the log", "too late for a picture: a whole one is needed" in log and "a whole picture came " in log)
    Dim.answers = "nothing"; lose(); until(lambda: "not live any more" in the_log()[len(log):], 500); seen = []
    for i in range(34): advance(50); seen.append(map_())
    check("no whole picture comes: the last picture of the map stays for most of two seconds", all(seen), [i for i, m in enumerate(seen) if not m][:10])
    check("and then the clock comes: a map that stands still does not stay", until(clock, 600), props); advance(3000); check("which stays", clock())
    Dim.answers = "map"; check("after a minute it is asked again, and the map is back without a new connection", until(map_, 70000) and "rested for a minute" in the_log(), props)
    advance(300); log = the_log(); check("what was the matter while it was not live is in the log, and for how long", "[map] not live any more: its stream 1 (come 1, ended 0)" in log and "a whole one needed 1" in log and "a route 1" in log and "[map] live again, " in log, [x for x in log.splitlines() if "live" in x and "[map]" in x])
    guides(0); advance(2500); check("the route ends: the clock, as before", until(clock, 1500), props)


def mapbusy():
    """0.6.1, as on the drive of 31 December 2026 with 0.6.0: the map's decoder does not keep up, and pictures are lost every few seconds, ten times in 76 seconds there. Each time a whole picture is asked
    for and comes. At the eleventh the map was over until the iPhone was connected anew; the clock was seen each time. What the emulator cannot do is make the decoder slow: the pictures are taken away here"""
    put(HOME + "data\\set-clock", b"\1"); map_on(60, pictures=200000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); map_ = lambda: Dim.on_ours() and dial_shown(*WHEN) > 40
    guides(1); check("a route: the map", until(map_, 600), props); advance(1500); Dim.answers = "map"; away = []
    for i in range(25):
        lose()
        for k in range(40 if i % 3 else 90): advance(50); away.append(not map_())
    check("pictures are lost 25 times in some 90 seconds: a whole one is asked for each time", len(asked_for()) == 25, len(asked_for()))
    check("the map is there all the time: no clock, no picture of the car's", not any(away), [i for i, a in enumerate(away) if a][:10])
    log = the_log(); check("it never rests and never ends", props["dim"] == 5 and "not asked for a minute" not in log and "no map before" not in log, props)
    check("that the decoder does not keep up is said in the log, at every tenth", log.count("its decoder does not keep up") == 2, log.count("its decoder does not keep up"))
    Dim.answers = "nothing"; lose(); advance(9000); check("then none comes: after three it rests, and they were the only ones that count", len(asked_for()) == 28 and "no whole picture came: not asked for a minute" in the_log() and props["dim"] == 3, (len(asked_for()), props))
    Dim.answers = "map"; check("and a minute later the map is back", until(map_, 70000), props)


def maphold():
    """0.6.1: the same without the clock: the car's own picture is not seen for a moment either"""
    map_on(60, pictures=20000); advance(1200); live(); until(lambda: props["dim"] == 5 and Dim.on_ours(), 3000); advance(1500)
    Dim.answers = "map"; lose(); seen = []
    for i in range(80): advance(25); seen.append(Dim.on_ours())
    check("a picture is lost and a whole one comes: the map is there all the time", all(seen) and "a whole picture came" in the_log(), [i for i, m in enumerate(seen) if not m][:10])
    n = len(the_log()); Dim.answers = "nothing"; lose(); until(lambda: "not live any more" in the_log()[n:], 500); seen = []
    for i in range(34): advance(50); seen.append(Dim.on_ours())
    check("none comes: the last picture stays for most of two seconds", all(seen), [i for i, m in enumerate(seen) if not m][:10])
    check("and then the car has its display", until(Dim.untouched, 800), hex(Dim.shown()))
    Dim.answers = "map"; check("after a minute it is asked again, and the map is back", until(lambda: props["dim"] == 5 and Dim.on_ours(), 70000), props)


def mapstep():
    """0.6.1: the middle screen fell behind beside the map, and the map was not drawn any more for the rest of the connection. Now it comes back when the middle screen does well, three times"""
    map_on(30, pictures=200000); advance(1200); live(); until(lambda: props["dim"] == 5 and Dim.on_ours(), 3000); advance(4000)
    for i in range(4):
        Decoder.delay = 25; behind = until(lambda: props["dim"] == -5, 3000); Decoder.delay = 0; advance(300); check("time %d: the middle screen falls behind, the car has its display" % i, behind and Dim.untouched(), props)
        advance(20000); check("and it stays so for a while", Dim.untouched() and props["dim"] == -5 and props["live"] == 2, props)
        back = until(lambda: props["dim"] == 5 and Dim.on_ours(), 15000)
        if i < 3: check("half a minute later the map is drawn again", back and "the map is drawn again, time %d of 3" % (i + 1) in the_log(), props); advance(4000)
        else: check("the fourth time it stays away", not back and Dim.untouched(), props)


def diallook():
    """0.7.0: how the clock between the dials looks: one of four colours, the hills or black behind it, with the date or alone. Each is kept"""
    kept = lambda: tuple(open(real(HOME + "data\\set-" + n), "rb").read()[0] if os.path.exists(real(HOME + "data\\set-" + n)) else None for n in ("idle", "guided", "plain", "tint"))
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); advance(1000)
    check("as installed: nothing of ours without a route, the map with one, the hills, white", now_is("dialIdle", "dialGuided", "dialPlain", "dialTint", "dialClock", "songOn") == (3, 0, 0, 0, 0, 0) and kept() == (None, None, None, None), (props, kept()))
    press(40, 0); check("the clock and the date: as they have been", until(lambda: Dim.on_ours() and dial_shown(*WHEN) < 10, 3000), dial_shown(*WHEN))
    for tint in (1, 2, 3):
        press(43, tint); check("colour %d: the clock and the date in it, the hills as they were" % tint, until(lambda: dial_shown(*WHEN, tint=tint) < 10, 2000) and dial_shown(*WHEN) > 30, (dial_shown(*WHEN, tint=tint), dial_shown(*WHEN)))
    press(42, 1); check("black behind it", until(lambda: dial_shown(*WHEN, tint=3, plain=1) < 10, 2000) and dial_shown(*WHEN, tint=3) > 30, dial_shown(*WHEN, tint=3, plain=1))
    s = Dim.screen(Dim.shown()); check("black indeed, where no sign is", all(s[4 * ((40 + y) * 640 + x) + c] == 0 for y in (2, 60, 300, 380) for x in range(0, 640, 7) for c in range(3)))
    press(40, 1); check("the clock alone: lower, and no date", until(lambda: dial_shown(*WHEN, date=0, tint=3, plain=1) < 10, 2000) and dial_shown(*WHEN, tint=3, plain=1) > 30, dial_shown(*WHEN, date=0, tint=3, plain=1))
    press(42, 0); press(43, 0); check("alone before the hills in white", until(lambda: dial_shown(*WHEN, date=0) < 10, 2000), dial_shown(*WHEN, date=0))
    check("each is kept", kept() == (1, None, 0, 0) and now_is("dialIdle", "dialPlain", "dialTint") == (1, 0, 0), (kept(), props)); press(43, 2); press(42, 1); advance(300); check("and so are these", kept() == (1, None, 1, 2), kept())
    press(43, 9); press(40, 7); advance(600); check("a number that is none: white, and nothing of ours", now_is("dialTint", "dialIdle", "dialClock") == (0, 3, 0) and Dim.on_ours() and dial_shown(*WHEN, date=0, plain=1) > 30, props)
    press(20, 1); check("the command of 0.5.0 still turns the clock and the date on", until(lambda: dial_shown(*WHEN, plain=1) < 10, 2000) and props["dialIdle"] == 0, props)
    n = len(Dim.led); advance(5000); check("drawn once, not again and again", len(Dim.led) - n <= 2, len(Dim.led) - n)
    check("said in the log", "[dial] without a route 1 (0 clock and date, 1 clock, 2 the song, 3 the car's own), with one 0 (0 map, 1 map and song, 2 clock), plain 1, colour 3" in the_log())
    check("the car's own pictures were not drawn in", all(Dim.screen(a) == b"\x77" * (640 * 480 * 4) for a in Dim.CAR))


def dialface():
    """0.7.2: the clock between the dials in another typeface, weight, size and colour. Each of the thirty files is drawn, in its three sizes; the date moves with the size and takes the colour;
    the page's clock has its own look, which changes nothing here; a number that is no look is the look of old"""
    kept = lambda: tuple(open(real(HOME + "data\\set-" + n), "rb").read()[0] if os.path.exists(real(HOME + "data\\set-" + n)) else None for n in ("face-mid", "ink-mid", "face-dim", "ink-dim", "face-both"))
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); advance(1000)
    check("as installed: the look of old for both clocks, and nothing kept", now_is("clockMid", "clockDim", "clockPlace") == (STYLE_OLD, STYLE_OLD, 0) and kept() == (None,) * 5, (props, kept()))
    press(40, 0); check("the clock and the date as they have been", until(lambda: Dim.on_ours() and dial_shown(*WHEN) < 10, 3000), dial_shown(*WHEN))
    look = styled(3, 4, 2, 5); press(54, look)
    check("the tall typeface, heaviest, large, lavender: so it is drawn, the date lower and lavender too", until(lambda: dial_shown(*WHEN, face=look) < 10, 2000) and dial_shown(*WHEN) > 30, (dial_shown(*WHEN, face=look), dial_shown(*WHEN)))
    check("kept in two numbers, as one is a byte; the page's clock is as it was", kept() == (None, None, look & 255, 5, None) and now_is("clockMid", "clockDim") == (STYLE_OLD, look), (kept(), props))
    worst = 0
    for f in range(6):
        for w in range(5):
            for size in range(3):
                look = styled(f, w, size, (f + w + size) % 8)
                if look == STYLE_OLD: continue
                press(54, look); ok = until(lambda: dial_shown(*WHEN, face=look) < 10, 2000); worst = max(worst, dial_shown(*WHEN, face=look))
                check("%s %d, size %d, colour %d" % (FACES[f], WEIGHTS[w], size, look >> 8), ok and props["clockDim"] == look, dial_shown(*WHEN, face=look))
    print("    the farthest any of them was from what it has to be:", worst)
    look = styled(5, 0, 2); press(54, look); press(43, 2); check("a look without a colour of its own has the colour of all the rest", until(lambda: dial_shown(*WHEN, face=look, tint=2) < 10, 2000), dial_shown(*WHEN, face=look, tint=2))
    press(40, 1); check("the clock alone: lower, no date", until(lambda: dial_shown(*WHEN, face=look, tint=2, date=0) < 10, 2000) and dial_shown(*WHEN, face=look, tint=2) > 30, dial_shown(*WHEN, face=look, tint=2, date=0))
    press(42, 1); press(40, 0); press(46, 2); check("black behind it, and the date in English under it", until(lambda: dial_shown(*WHEN, face=look, tint=2, plain=1, english=1) < 10, 2000), dial_shown(*WHEN, face=look, tint=2, plain=1, english=1))
    press(46, 1); press(42, 0); press(43, 0); check("Czech, the hills and white again", until(lambda: dial_shown(*WHEN, face=look) < 10, 2000), dial_shown(*WHEN, face=look))
    n = len(Dim.led); press(53, styled(1, 3, 0, 7)); advance(600)
    check("the page's clock gets its own look: kept, told to the page, and the dials' clock stays", now_is("clockMid", "clockDim") == (styled(1, 3, 0, 7), look) and kept()[:2] == (styled(1, 3, 0), 7) and dial_shown(*WHEN, face=look) < 10, (props, kept()))
    press(55, 2); advance(200); check("what the sheet changes is kept as well", props["clockPlace"] == 2 and kept()[4] == 2, (props, kept())); press(55, 9); advance(200); check("a number that is none: both", props["clockPlace"] == 0, props)
    for bad in (7, 5 << 3, 3 << 6, 1 << 11, -1, 0x7FFFFFFF):
        press(54, look); until(lambda: dial_shown(*WHEN, face=look) < 10, 2000); press(54, bad)
        check("%x is no look: the clock of old, and that is what is kept" % (bad & 0xFFFFFFFF), until(lambda: dial_shown(*WHEN) < 10, 2000) and props["clockDim"] == STYLE_OLD and kept()[2:4] == (STYLE_OLD, 0), (dial_shown(*WHEN), props, kept()))
    press(54, styled(0, 2, 1, 6)); check("today's typeface, weight and size in pink: drawn from its file, where the old digits are", until(lambda: dial_shown(*WHEN, face=styled(0, 2, 1, 6)) < 10, 2000), dial_shown(*WHEN, face=styled(0, 2, 1, 6)))
    press(54, STYLE_OLD); check("and the look of old is the pictures of old, dot for dot", until(lambda: dial_shown(*WHEN) < 10, 2000), dial_shown(*WHEN))
    n = len(Dim.led); advance(5000); check("drawn once, not again and again", len(Dim.led) - n <= 2, len(Dim.led) - n)
    check("said in the log", "[dial] the clock's look: on the page %x, on the driver display %x" % (styled(1, 3, 0, 7), STYLE_OLD) in the_log(), [l for l in the_log().split("\n") if "clock's look" in l][-2:])
    check("the car's own pictures were not drawn in", all(Dim.screen(a) == b"\x77" * (640 * 480 * 4) for a in Dim.CAR))


def dialfacekept():
    """0.7.2: the clock's look is there after the next start, for both clocks"""
    put(HOME + "data\\set-idle", b"\0"); put(HOME + "data\\set-face-dim", bytes([styled(4, 0, 2)])); put(HOME + "data\\set-ink-dim", b"\4"); put(HOME + "data\\set-face-mid", bytes([styled(2, 4, 0)])); put(HOME + "data\\set-ink-mid", b"\1"); put(HOME + "data\\set-face-both", b"\1")
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("as it was chosen", now_is("clockMid", "clockDim", "clockPlace") == (styled(2, 4, 0, 1), styled(4, 0, 2, 4), 1) and until(lambda: Dim.on_ours() and dial_shown(*WHEN, face=styled(4, 0, 2, 4)) < 10, 3000), (props, dial_shown(*WHEN, face=styled(4, 0, 2, 4))))


def devpart():
    """0.8.0: the part for developers. Hidden as the app comes; only the right code opens it, it is kept over a start, and it can be hidden again. Nothing else changes"""
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("hidden as the app comes, and the page knows the version", props.get("dev") == 0 and props.get("appVer") == (lambda v: int(v[0]) << 16 | int(v[1]) << 8 | int(v[2]))(re.search(r"(?m)^VersionName\s*=\s*(\S+)", open(os.path.join(os.path.dirname(os.path.dirname(PKG)), "app.conf"), encoding="utf-8").read()).group(1).split(".")) and not os.path.exists(real(HOME + "data\\set-dev")), (props.get("dev"), props.get("appVer")))
    def fnv(code):
        h = 0x811c9dc5
        for c in ("SensPlay/dev/%04d" % code).encode(): h = ((h ^ c) * 0x01000193) & 0xFFFFFFFF
        return h
    wanted = int(re.search(r"DEV_HASH = (0x[0-9a-f]+)", open(next(p for p in (os.path.join(PKG, *[".."] * n, "shell.cpp") for n in (2, 3)) if os.path.exists(p)), encoding="utf-8").read()).group(1), 16)
    right = [c for c in range(10000) if fnv(c) == wanted]      # the source has only what the code hashes to; four digits are found in no time, which is why nothing behind it may harm
    check("one code fits what the source says", len(right) == 1, len(right)); code = right[0]
    for kind, wrong in (("one more", 10000 + (code + 1) % 10000), ("one less", 10000 + (code + 9999) % 10000), ("without the 10000", code), ("with 20000", 20000 + code), ("-1", -1), ("with 30000", 30000 + code)):      # the code itself is not printed
        press(56, wrong); check("a wrong code, %s: said, and nothing opens" % kind, props["dev"] == 0 and props["devSaid"] == 2, (props["dev"], props["devSaid"]))
    press(56, 10000 + code); check("the right code opens it", props["dev"] == 1 and props["devSaid"] == 1 and open(real(HOME + "data\\set-dev"), "rb").read() == b"\1")
    press(56, 10001); check("a wrong code after that: said, and it stays open", props["dev"] == 1 and props["devSaid"] == 2)
    advance(300)
    check("the log says each", the_log().count("[view] the part for developers: a wrong code") == 7 and the_log().count("[view] the part for developers: opened") == 1)
    press(56, 0); advance(300); check("hidden again when asked", props["dev"] == 0 and props["devSaid"] == 0 and "the part for developers: hidden" in the_log())


def devpartkept():
    """0.8.0: an open part for developers is open after the next start"""
    put(HOME + "data\\set-dev", b"\1"); map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("open as it was left", props.get("dev") == 1)


def menuicon():
    """0.8.0: the app's two icons in the car's menu. The log says whether they are there and the package's; nothing is written. One that is not there is left so unless putting it back was turned on, which it is not as the app comes"""
    own = open(os.path.join(PKG, "app_pane.png"), "rb").read(); ICONS = [("APPICON", "\\SD\\Qt\\APPICON\\%s001.png" % APP_ID), ("OTAICON", "\\SD\\Qt\\OTAICON\\%s001.png" % APP_ID)]
    put(ICONS[0][1], own); before = os.stat(real(ICONS[0][1])).st_mtime_ns
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("the one that is there: said, with its length, and that it is the package's", "[icon] APPICON for the car's menu: there, %d bytes, the same as the package's" % len(own) in the_log(), the_log()[:3000])
    check("the one that is not there: said, and left so", "[icon] OTAICON for the car's menu: NOT THERE. Left so: putting it there again is not turned on" in the_log() and not os.path.exists(real(ICONS[1][1])))
    check("the page is told: off, the first as it should be, the second not there", props.get("iconFill") in (0, False) and props.get("iconSaid") == 13, (props.get("iconFill"), props.get("iconSaid")))
    check("nothing was written", open(real(ICONS[0][1]), "rb").read() == own and os.stat(real(ICONS[0][1])).st_mtime_ns == before)
    press(59, 1); advance(100); check("turned on: kept and told, and nothing is done in this run", props["iconFill"] == 1 and open(real(HOME + "data\\set-icon-fill"), "rb").read() == b"\1" and not os.path.exists(real(ICONS[1][1])), props["iconFill"])
    press(59, 0); advance(100); check("and off", props["iconFill"] == 0 and open(real(HOME + "data\\set-icon-fill"), "rb").read() == b"\0")
    check("the map goes on", props["dim"] == 5, props)


def menuiconfill():
    """0.8.0: turned on, an icon that is not there is put there from the package, and one that is there is never written to, whatever is in it"""
    own = open(os.path.join(PKG, "app_pane.png"), "rb").read(); other = b"\x89PNG somebody else's"
    a, o = "\\SD\\Qt\\APPICON\\%s001.png" % APP_ID, "\\SD\\Qt\\OTAICON\\%s001.png" % APP_ID
    put(HOME + "data\\set-icon-fill", b"\1"); put(o, other); before = os.stat(real(o)).st_mtime_ns
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("the one that was not there is the package's now", os.path.exists(real(a)) and open(real(a), "rb").read() == own and "[icon] APPICON for the car's menu: NOT THERE. Put there again from the package, %d bytes" % len(own) in the_log(), the_log()[:3000])
    check("the one that is there and is another is said, and not touched", "[icon] OTAICON for the car's menu: there, %d bytes, not the package's" % len(other) in the_log() and open(real(o), "rb").read() == other and os.stat(real(o)).st_mtime_ns == before)
    check("the page is told", props.get("iconFill") in (1, True) and props.get("iconSaid") == 42, (props.get("iconFill"), props.get("iconSaid")))
    check("nothing else is in those folders", sorted(os.listdir(real("\\SD\\Qt\\APPICON")) + os.listdir(real("\\SD\\Qt\\OTAICON"))) == ["%s001.png" % APP_ID] * 2, os.listdir(real("\\SD\\Qt\\APPICON")))
    check("the map goes on", props["dim"] == 5, props)


def menuiconkept():
    """0.8.0: turned on and both there: nothing is written. And a kept byte that is neither 0 nor 1 is off"""
    own = open(os.path.join(PKG, "app_pane.png"), "rb").read(); a, o = "\\SD\\Qt\\APPICON\\%s001.png" % APP_ID, "\\SD\\Qt\\OTAICON\\%s001.png" % APP_ID
    put(HOME + "data\\set-icon-fill", b"\7"); put(a, own)
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("a byte that is no choice: off, and the one that is not there is left so", props.get("iconFill") in (0, False) and props.get("iconSaid") == 13 and not os.path.exists(real(o)), (props.get("iconFill"), props.get("iconSaid")))




def theme():
    """0.8.0: the look of the pages. The look of old as the app comes; a theme and its colour are one kept byte, and each theme keeps the colour it had last; what is no look is the look of old. Nothing else changes"""
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    kept = lambda name: open(real(HOME + "data\\" + name), "rb").read()
    check("the look of old as the app comes, and nothing is kept", props.get("theme") == 0 and props.get("tone") == 0 and not os.path.exists(real(HOME + "data\\set-theme")), (props.get("theme"), props.get("tone")))
    for v in (1, 2, 3, 1 + 8 * 3, 3 + 8 * 4, 2 + 8, 8 * 3):
        press(57, v); check("look %d: told to the page and kept" % v, (props["theme"], props["tone"]) == (v & 7, v >> 3) and kept("set-theme") == bytes([v]) and kept("set-tone%d" % (v & 7)) == bytes([v >> 3]), (props["theme"], props["tone"]))
    for v, tone in ((1 + 8 * 7, 3), (3 + 8 * 7, 4), (2 + 8 * 7, 1), (8 * 7, 3)):
        press(57, v); check("theme %d with the colour it had last: %d" % (v & 7, tone), (props["theme"], props["tone"]) == (v & 7, tone) and kept("set-theme") == bytes([(v & 7) + 8 * tone]), (props["theme"], props["tone"]))
    for v in (4, 7, 8 * 5, 255, 4100, -1):
        press(57, v); check("%d is no theme: the look of old" % v, props["theme"] == 0 and props["tone"] in (0, 3) and kept("set-theme")[0] & 7 == 0, (props["theme"], props["tone"]))
    for v, theme in ((1 + 8 * 5, 1), (2 + 8 * 6, 2), (3 + 8 * 40, 3)):
        press(57, v); check("%d: no colour of theme %d, so its first" % (v, theme), (props["theme"], props["tone"]) == (theme, 0) and kept("set-theme") == bytes([theme]), (props["theme"], props["tone"]))
    put(HOME + "data\\set-tone2", b"\x09"); press(57, 2 + 8 * 7); check("a kept colour that is none: the first", (props["theme"], props["tone"]) == (2, 0), (props["theme"], props["tone"]))
    press(57, 1 + 8 * 2); advance(300); check("the log says it, and the map goes on", "[view] the look: theme 1, colour 2" in the_log() and props["dim"] == 5)


def themekept():
    """0.8.0: a chosen look is there after the next start, and a kept byte that is no look is the look of old"""
    put(HOME + "data\\set-theme", bytes([3 + 8])); map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("as it was left", (props.get("theme"), props.get("tone")) == (3, 1), (props.get("theme"), props.get("tone")))


def themebad():
    """0.8.0: a kept byte that is no look"""
    put(HOME + "data\\set-theme", bytes([6 + 8 * 7])); map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("the look of old", (props.get("theme"), props.get("tone")) == (0, 0), (props.get("theme"), props.get("tone")))


def dialswap():
    """0.8.0, after the car on 1 January 2027: the icon of the driver display on the home page goes from the map to the clock and back. 0.7.2 always went back to the map alone,
    so "the map and what plays" was gone after two taps and the song was not shown any more. 41, 3 is "the map as it was chosen", and the program keeps which that was."""
    map_on(60, pictures=20000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    guided = lambda: (props.get("dialGuided"), open(real(HOME + "data\\set-guided"), "rb").read())
    press(41, 1); advance(200); check("the map and what plays is chosen", guided() == (1, b"\1"), guided())
    for i in range(3):
        press(41, 2); advance(200); check("the icon, %d: the clock" % i, guided() == (2, b"\2"), guided())
        press(41, 3); advance(200); check("the icon again, %d: the map and what plays, not the map alone" % i, guided() == (1, b"\1"), guided())
    press(41, 2); press(41, 2); press(41, 3); advance(200); check("the clock asked for twice: still the map and what plays afterwards", guided() == (1, b"\1"), guided())
    press(41, 0); advance(200); press(41, 2); press(41, 3); advance(200); check("the map alone was chosen: that comes back", guided() == (0, b"\0"), guided())
    for v in (4, 9, -1, 255):
        press(41, v); advance(100); check("%d is no choice: the map alone" % v, guided() == (0, b"\0"), guided())
    put(HOME + "data\\set-map-as", b"\x07"); press(41, 2); press(41, 3); advance(200); check("the clock, then back: the map alone as it was", guided() == (0, b"\0"), guided())
    put(HOME + "data\\set-map-as", b"\x07"); press(41, 3); advance(200); check("a kept byte that is no map: the map alone", guided() == (0, b"\0"), guided())
    check("the map goes on", props["dim"] == 5, props)


def dialswapold():
    """0.8.0 over 0.7.2: what was chosen there is kept, and nothing says yet which map it was: the first tap on the icon notes it. And one who has the clock from 0.7.2 gets the map alone"""
    put(HOME + "data\\set-guided", b"\1"); map_on(60, pictures=20000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    guided = lambda: (props.get("dialGuided"), open(real(HOME + "data\\set-guided"), "rb").read())
    check("as it was left: the map and what plays", props.get("dialGuided") == 1, props.get("dialGuided"))
    press(41, 2); advance(200); press(41, 3); advance(200); check("the clock and back: the map and what plays", guided() == (1, b"\1"), guided())
    os.remove(real(HOME + "data\\set-map-as")); put(HOME + "data\\set-guided", b"\2"); press(41, 3); advance(200); check("the clock from 0.7.2, nothing known of the map: the map alone", guided() == (0, b"\0"), guided())


def rangeline():
    """0.8.0: the range on fuel next to the date. Off as the app comes; the choice is kept; the page is told what the car says"""
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("off as the app comes", props.get("rangeOn") in (0, False) and not os.path.exists(real(HOME + "data\\set-range")), props.get("rangeOn"))
    check("the page has what the car says, or that it is not known", isinstance(props.get("range"), int) and props["range"] >= -1, props.get("range"))
    press(58, 1); advance(100); check("on: kept and told", props["rangeOn"] == 1 and open(real(HOME + "data\\set-range"), "rb").read() == b"\1", props["rangeOn"])
    press(58, 7); advance(100); check("any other number is on too", props["rangeOn"] == 1)
    press(58, 0); advance(100); check("off: kept and told", props["rangeOn"] == 0 and open(real(HOME + "data\\set-range"), "rb").read() == b"\0", props["rangeOn"])
    check("the map goes on", props["dim"] == 5, props)
    check("0.8.3: the fuse of the touch is on as the app comes, with no mark", props.get("tapFuse") in (1, True) and not os.path.exists(real(HOME + "data\\set-tap-strict")), props.get("tapFuse"))
    press(67, 0); advance(100); check("off: kept and told", props["tapFuse"] in (0, False) and open(real(HOME + "data\\set-tap-strict"), "rb").read() == b"\1", props["tapFuse"])
    press(67, 1); advance(100); check("on again: kept and told", props["tapFuse"] in (1, True) and open(real(HOME + "data\\set-tap-strict"), "rb").read() == b"\0", props["tapFuse"])


def rangelinekept():
    """0.8.0: the choice is there after the next start, and a kept byte that is neither is off"""
    put(HOME + "data\\set-range", b"\1"); map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("as it was left", props.get("rangeOn") in (1, True), props.get("rangeOn"))


def dialfacebad():
    """0.7.2: a file of digits that is not there, is cut short, or says of itself what cannot be: the digits of old are drawn, the log says so once, and nothing is read outside the file.
    And kept numbers that are no look are the look of old"""
    put(HOME + "data\\set-idle", b"\0"); put(HOME + "data\\set-face-dim", b"\xFF"); put(HOME + "data\\set-ink-dim", b"\x09"); put(HOME + "data\\set-face-mid", bytes([6])); put(HOME + "data\\set-face-both", b"\7")
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("kept numbers that are no look: the look of old", now_is("clockMid", "clockDim", "clockPlace") == (STYLE_OLD, STYLE_OLD, 0) and until(lambda: Dim.on_ours() and dial_shown(*WHEN) < 10, 3000), (props, dial_shown(*WHEN)))
    name = lambda f, w: real(HOME + "app\\qml\\hodiny\\%s-%d.bin" % (FACES[f], WEIGHTS[w])); whole = open(name(1, 0), "rb").read()
    os.remove(name(1, 0)); press(54, styled(1, 0, 1, 3)); advance(800)
    check("no file: the digits of old, in the look's colour, the choice stays", until(lambda: dial_shown(*WHEN, tint=3) < 10, 2000) and props["clockDim"] == styled(1, 0, 1, 3) and the_log().count("[dial] no ") == 1, (dial_shown(*WHEN, tint=3), props))
    advance(61000); check("asked for again a minute later, said once", the_log().count("[dial] no ") == 1)
    head = lambda i, at, w, h, step, none: whole[:12 * i] + struct.pack("<IHHHH", at, w, h, step, none) + whole[12 * i + 12:]
    first = struct.unpack_from("<IHHHH", whole, 0); room = len(whole) - 33 * 12
    wrong = {"cut short": whole[:len(whole) // 2], "only its head": whole[:33 * 12], "empty": b"", "over half a megabyte": whole + bytes((512 << 10) - len(whole) + 1),
             "a picture that begins past the end": head(5, room, *first[1:]), "one that ends past it": head(32, room - 10, *struct.unpack_from("<IHHHH", whole, 32 * 12)[1:]), "one that begins near four gigabytes": head(7, 0xFFFFFFF0, *first[1:]),
             "one 60000 wide": head(3, first[0], 60000, *first[2:]), "one of no width": head(3, first[0], 0, *first[2:]), "one 161 high": head(0, first[0], first[1], 161, first[3], 149), "one higher than the others of its size": head(4, first[0], first[1], first[2] - 1, first[3], first[4] - 1),
             "a step wider than the picture": head(2, first[0], first[1], first[2], first[1] + 1, first[4]), "digits said higher than the picture": head(11, *struct.unpack_from("<IHHHH", whole, 11 * 12)[:4], 500)}
    for n, (what, data) in enumerate(wrong.items()):
        f, w = (2 + n) % 6, n % 5
        if (f, w) == (1, 0): f = 4
        open(name(f, w), "wb").write(data); before = the_log().count("cannot be used"); press(54, STYLE_OLD); advance(300); press(54, styled(f, w, 2, 1)); advance(800)
        check(what + ": the digits of old, and the log says that the file cannot be used", until(lambda: dial_shown(*WHEN, tint=1) < 10, 2000) and the_log().count("cannot be used") == before + 1, (dial_shown(*WHEN, tint=1), the_log().count("cannot be used") - before))
    press(54, styled(0, 1, 0)); check("a file that is right is drawn after all that", until(lambda: dial_shown(*WHEN, face=styled(0, 1, 0)) < 10, 2000), dial_shown(*WHEN, face=styled(0, 1, 0)))
    open(name(1, 0), "wb").write(whole); press(54, styled(1, 0, 1, 3)); advance(800); check("the one that was missing is not asked for again while the app runs", dial_shown(*WHEN, tint=3) < 10)


def diallookkept():
    """0.7.0: what was chosen for the driver display is there after the next start; and what 0.5.0 and 0.6.0 kept still counts"""
    put(HOME + "data\\set-idle", b"\1"); put(HOME + "data\\set-plain", b"\1"); put(HOME + "data\\set-tint", b"\2"); put(HOME + "data\\set-guided", b"\2"); put(HOME + "data\\set-clock", b"\0")
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("as it was chosen", now_is("dialIdle", "dialGuided", "dialPlain", "dialTint") == (1, 2, 1, 2) and until(lambda: Dim.on_ours() and dial_shown(*WHEN, date=0, tint=2, plain=1) < 10, 3000), props)


def dialold():
    """0.7.0 over 0.6.0: the clock and the song's line that were turned on there are on here"""
    Song.way = 6; Song.code_uses(); put(HOME + "data\\set-clock", b"\1"); put(HOME + "data\\set-song", b"\1")
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("the clock and the date without a route, the map and the song with one", now_is("dialIdle", "dialGuided", "dialClock", "songOn") == (0, 1, 1, 1) and until(lambda: Dim.on_ours() and dial_shown(*WHEN) < 10, 3000), props)


def dialsong():
    """0.7.0: the song instead of the clock while nobody guides: a note, the title and the artist, in the colour that was chosen"""
    Song.way = 6; Song.code_uses(); map_on(60, pictures=6000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    shows = lambda *a, **k: Dim.on_ours() and own_shown(song_picture(*a, **k)) < 10; clock = lambda **k: Dim.on_ours() and dial_shown(*WHEN, **k) < 10
    press(40, 2); check("chosen: the song is read, and while there is none the clock and the date are there", until(clock, 3000) and now_is("dialIdle", "songOn") == (2, 1), props)
    Song.begin(); Song.play("Želva", "Olympic"); check("a song plays: it is there instead of the clock", until(lambda: shows("Želva", "Olympic"), 9000), own_shown(song_picture("Želva", "Olympic")))
    check("and it is another picture than the clock", dial_shown(*WHEN) > 30); n = len(Dim.led); advance(5000); check("drawn once, not with each second of the song", len(Dim.led) - n <= 2 and shows("Želva", "Olympic"), len(Dim.led) - n)
    check("no line under it: that belongs to the map", props["dialGuided"] == 0)
    Song.state(2); check("paused: dimmer", until(lambda: shows("Želva", "Olympic", plays=0), 3000)); Song.state(1); check("and as before when it goes on", until(lambda: shows("Želva", "Olympic"), 3000))
    press(43, 1); press(42, 1); check("in the colour and before the background that were chosen", until(lambda: shows("Želva", "Olympic", tint=1, plain=1), 3000))
    long_ = "A very long title of a song that never ends, " * 2; Song.play(long_, "And a band with a name that is far too long for the place between the dials", which=1); check("a long one ends in three dots within what the driver sees", until(lambda: shows(long_[:63], "And a band with a name that is far too long for the place betwe", tint=1, plain=1), 4000))
    s = Dim.screen(Dim.shown()); check("nothing of it left of 122 or right of 518", all(s[4 * ((40 + y) * 640 + x) + c] == 0 for y in range(90, 250, 3) for x in list(range(0, 122, 5)) + list(range(518, 640, 5)) for c in range(3)))
    guides(1); check("the iPhone guides: its map", until(lambda: Dim.on_ours() and own_shown(song_picture(long_[:63], "", tint=1, plain=1)) > 30 and dial_shown(*WHEN, tint=1, plain=1) > 30, 800), props)
    guides(0); check("the route ends: the song again", until(lambda: shows(long_[:63], "And a band with a name that is far too long for the place betwe", tint=1, plain=1), 8000))
    Song.state(0); Song.empty(1); check("the song ends: the clock and the date", until(lambda: clock(tint=1, plain=1), 40000), (props["songIs"], dial_shown(*WHEN, tint=1, plain=1)))
    check("the car's own pictures were not drawn in", all(Dim.screen(a) == b"\x77" * (640 * 480 * 4) for a in Dim.CAR))
    check("neither a title nor an artist is in the log", "Želva" not in the_log() and "Olympic" not in the_log() and "never ends" not in the_log())


def dialfirst():
    """0.7.0: the clock was chosen for a route too: the iPhone's map does not take its place, the car's own navigation does"""
    map_on(60, pictures=20000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); clock = lambda: Dim.on_ours() and dial_shown(*WHEN) < 10
    press(40, 0); press(41, 2); check("chosen and kept", until(clock, 3000) and now_is("dialIdle", "dialGuided") == (0, 2) and open(real(HOME + "data\\set-guided"), "rb").read() == b"\2", props)
    guides(1); seen = []
    for i in range(60): advance(50); seen.append(clock())
    check("the iPhone guides: the clock stays, all the time", all(seen), [i for i, c in enumerate(seen) if not c][:10]); check("though the map comes", props["dim"] == 5, props)
    guides(2); advance(600); check("the car's own navigation guides: the display is the car's", Dim.untouched(), hex(Dim.shown())); guides(1); check("and then the clock again", until(clock, 5000))
    press(40, 3); advance(600); check("nothing of ours without a route, the clock with one: it is there while the iPhone guides", clock(), props)
    guides(0); check("and when the route ends, the map as it comes, not the clock", until(lambda: Dim.on_ours() and dial_shown(*WHEN) > 30, 8000), props)
    guides(1); check("with the next route the clock again", until(clock, 3000), props)
    press(41, 0); check("the map chosen for a route: there it is", until(lambda: Dim.on_ours() and dial_shown(*WHEN) > 30, 3000), props)


def mapfarslow():
    """0.7.0, after the drive of 31 December 2026: the larger picture is too much for the unit's processor. Pictures are lost three times in a minute: that is remembered, and from the next connection on
    the iPhone is told the usual size, until the larger one is chosen anew. The emulator cannot make the decoder slow: the pictures are taken away here"""
    mark = lambda: os.path.exists(real(HOME + "data\\map-far-slow"))
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); press(35, 1); advance(400)
    Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(pictures=200000); Car.connect(); advance(1200); until(lambda: props["dim"] == 5, 6000); advance(1500)
    check("the larger picture, as it was chosen", of_the_screen() == FAR and now_is("dimFar", "dimFarSlow") == (1, 0) and not mark(), (of_the_screen(), props)); Dim.answers = "map"
    lose(); advance(4000); lose(); advance(4000); check("pictures are lost twice: nothing yet", not mark() and props["dimFarSlow"] == 0 and "too much for this unit" not in the_log(), props)
    lose(); advance(4000); check("a third time within a minute: remembered, and said", mark() and props["dimFarSlow"] == 1 and "the larger picture is too much for this unit (pictures were lost three times in a minute): the usual size from the next connection on" in the_log(), props)
    check("the map that is there goes on", Dim.on_ours() and props["dimFar"] == 1, props); lose(); advance(4000); check("and it is said once only", the_log().count("too much for this unit") == 1)
    check("after its review: and the page is told that it is there, not that the iPhone has to connect anew, or its shortcuts would be off", until(lambda: props["dim"] == 5, 3000), props)
    press(21, 2); advance(600); check("so a shortcut still reaches the iPhone", "[open] music: is to be opened on the iPhone" in the_log(), [x for x in the_log().splitlines() if "[open]" in x])
    anew(); check("the next connection hears of the usual size, at the usual rate", of_the_screen() == NEAR and Dim.told["displays"][-1]["maxFPS"] == 60, of_the_screen()); check("and the map comes", until(lambda: props["dim"] == 5 and Dim.on_ours(), 6000), props)
    check("the page still has the larger one as chosen, and that it gave way", now_is("dimFar", "dimFarSlow") == (1, 1), props)
    press(35, 1); advance(600); check("chosen anew: it may be tried again", not mark() and now_is("dimFar", "dimFarSlow", "dim") == (1, 0, 2), props); anew(); check("and the next connection hears of the larger one", of_the_screen() == FAR, of_the_screen())


def mapfarslowkept():
    """0.7.0: that the larger picture gave way is there after the next start"""
    put(HOME + "data\\map-far"); put(HOME + "data\\map-far-slow"); map_on(60); advance(1200); live()
    check("the usual size, though the larger one is chosen, and the map comes", of_the_screen() == NEAR and until(lambda: props["dim"] == 5, 3000) and now_is("dimFar", "dimFarSlow") == (1, 1), (of_the_screen(), props))
    press(35, 0); advance(400); check("the near one chosen: nothing to remember any more", not os.path.exists(real(HOME + "data\\map-far-slow")) and now_is("dimFar", "dimFarSlow") == (0, 0), props)


def mapfarfew():
    """0.7.0: a picture lost now and then is no reason: three in a minute are, two and one a minute later are not"""
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); press(35, 1); advance(400)
    Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(pictures=400000); Car.connect(); advance(1200); until(lambda: props["dim"] == 5, 6000); advance(1500); Dim.answers = "map"; check("the larger picture", of_the_screen() == FAR, of_the_screen())
    for i in range(4): lose(); advance(4000); lose(); advance(62000)
    check("lost eight times, never three in a minute: the larger picture stays", len(asked_for()) == 8 and props["dimFarSlow"] == 0 and not os.path.exists(real(HOME + "data\\map-far-slow")), (len(asked_for()), props))


def language():
    """0.7.0: Czech or English. As installed Czech; English can be chosen, or what the unit says"""
    global LANGUAGE
    LANGUAGE = 0x407; map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("as installed: Czech, whatever the unit says", now_is("lang", "langSet") == (0, 1) and "[view] the language: the unit says 407 for the user, 407 for the system" in the_log(), props)
    press(40, 0); check("the clock with the Czech date", until(lambda: Dim.on_ours() and dial_shown(*WHEN) < 10, 3000))
    press(46, 2); check("English chosen: the page knows, it is kept, and the date between the dials is English", now_is("lang", "langSet") == (1, 2) and open(real(HOME + "data\\set-lang"), "rb").read() == b"\2" and until(lambda: dial_shown(*WHEN, english=1) < 10, 2000) and dial_shown(*WHEN) > 30, (props, dial_shown(*WHEN, english=1)))
    press(43, 2); press(42, 1); check("in the colour that was chosen too", until(lambda: dial_shown(*WHEN, english=1, tint=2, plain=1) < 10, 2000)); press(40, 1); check("the clock alone is the same in both", until(lambda: dial_shown(*WHEN, date=0, tint=2, plain=1) < 10, 2000)); press(40, 0)
    press(46, 0); check("as the unit: German is not Czech, so English", now_is("lang", "langSet") == (1, 0), props)
    press(46, 1); check("Czech chosen", now_is("lang", "langSet") == (0, 1) and until(lambda: dial_shown(*WHEN, tint=2, plain=1) < 10, 2000), (dial_shown(*WHEN, tint=2, plain=1), dial_shown(*WHEN, english=1, tint=2, plain=1), dial_shown(*WHEN, date=0, tint=2, plain=1)))
    press(46, 9); check("a number that is none: Czech", now_is("lang", "langSet") == (0, 1), props)


def languageunit():
    """0.7.0: as the unit has it, and the unit says Czech"""
    global LANGUAGE
    LANGUAGE = 0x405; put(HOME + "data\\set-lang", b"\0"); start(); place(4); advance(600); check("Czech", now_is("lang", "langSet") == (0, 0), props)


def languagenone():
    """0.7.0: as the unit has it, and the unit says nothing: Czech"""
    global LANGUAGE
    LANGUAGE = 0; put(HOME + "data\\set-lang", b"\0"); start(); place(4); advance(600); check("Czech", now_is("lang", "langSet") == (0, 0), props)


def dialoff():
    """slow, and ended by force"""
    put(HOME + "data\\set-clock", b"\1"); map_on(30); advance(1200); live(); until(lambda: props["dim"] == 5 and Dim.on_ours(), 3000); advance(4000)
    Decoder.delay = 25; behind = until(lambda: props["dim"] == -5, 3000); Decoder.delay = 0; advance(300); check("the middle screen falls behind: the clock goes too, the car has its display", behind and Dim.untouched(), props); advance(4000); check("and it stays so", Dim.untouched() and props["live"] == 2, props)


def mapcamera():
    """the map after the parking camera: told of by others, it is gone then. CarPlay's pictures begin anew and wait for their decoder: in the car 21 of 24 places were taken for a moment"""
    map_on(60, pictures=20000); advance(1500); live(); until(lambda: props["dim"] == 5, 3000); advance(3500)
    Car.menu(0); advance(2200); n = drawn["n"]; Car.menu(3); check("the camera is over: CarPlay's pictures come again", until(lambda: Car.stream and drawn["n"] > n, 5000), props)
    Decoder.delay = 25; advance(900); Decoder.delay = 0; advance(3000); check("they waited for their decoder: the map stays", props["dim"] == 5 and Dim.on_ours() and props["live"] == 2 and "falls behind" not in the_log(), (props, the_log()[-900:]))
    advance(7000); line = re.findall("ten seconds after the camera.*", the_log()); check("what it did is in the log, and that they waited", len(line) == 1 and int(re.search(r"(\d+) of the middle", line[0]).group(1)) > 10, line)


def mapcamerakey():
    """a picture of the map is missing as the camera comes: the whole one that CarPlay begins with after it was taken for a wrong answer, and the map never asked for again"""
    map_on(60, pictures=20000); advance(1500); live(); until(lambda: props["dim"] == 5, 3000); advance(1000)
    n = len(asked_for()); Dim.answers = "nothing"; lose(); until(lambda: len(asked_for()) == n + 1, 4000); advance(300); Car.menu(0); advance(1500); Car.menu(3); until(lambda: Car.stream, 5000); Dim.answers = "map"
    check("the map comes back", until(lambda: props["dim"] == 5 and Dim.on_ours() and props["live"] == 2, 9000) and "of the middle screen instead" not in the_log(), (props, Dim.commands[n:]))
    check("and asking is not remembered as harmful", not os.path.exists(real(HOME + "data\\key-bad")))


def mapsilent():
    """the iPhone sends no map any more after the camera"""
    map_on(60, pictures=20000); advance(1500); live(); until(lambda: props["dim"] == 5, 3000); advance(3000); shows = lambda: [c["type"] for c in Dim.commands].count("showUI"); n = shows()
    Car.menu(0); advance(1000); given = Dim.given; Dim.given = 1 << 20; advance(1000); Car.menu(3); advance(5500); check("it is told once more to show it", shows() == n + 1 and "told once more to show the map" in the_log(), (n, Dim.commands)); advance(9000); check("once only", shows() == n + 1, Dim.commands)
    check("CarPlay goes on", props["live"] == 2 and not Car.asked_menu, props)


def mapreturn():
    """told of on Discord on 29 December 2026 for CarPlay Full: the unit went down with the map on, as somebody pressed home on a page of the unit's and went back into the app at once"""
    map_on(60, pictures=20000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    for closed, tile in [(c, t) for c in (0, 40, 200, 900) for t in (0, 60, 400)]:
        press(18, 0); press(2, 0); place(2); advance(closed); place(3); advance(tile); place(4); press(2, 1)
        check("closed for %d ms, in the tile for %d: CarPlay and the map are there" % (closed, tile), until(lambda: props["live"] == 2 and props["dim"] == 5, 6000) and Dim.on_ours() and not Car.asked_menu, props); advance(300)


def page_asks(): until(lambda: props["car"] == 2, 3000); advance(450); press(2, 1)      # as the app's page does it, by itself


def comes(name):
    """the one that connects is shown in full view, and the car's own CarPlay page is not called up, which would end this app"""
    check(name + ": the menu is not asked to switch", until(lambda: props["live"] == 2 and "at" in drawn, 5000) and not Car.asked_menu, (props, Car.asked_menu, drawn))
    check(name + ": the picture is in its place, in the full size", drawn.get("at") == place_of(10, 56, 748, 856) and now_is("live", "pictureHeight") == (2, 856), (drawn, props))


def pulled(runs=False):
    """unplugged. In a car the screen goes first, and the page's wish ends with that: it asks again when the next one has come. runs: the stream goes on until the phone is gone, as in three of nine times there"""
    Car.put(Car.SCREEN + 0x1C, 0); runs or Car.stop(); advance(250); Car.unplug(); advance(2000); drawn.pop("at", None); Car.asked_menu.clear(); Car.asked_phone.clear(); return len(Car.says)


def secondword():
    """an iPhone says once more that the car has the screen, after it was asked and before it takes it. Its taking the screen is no news all the same: the menu would switch to the car's own CarPlay page, and this app be ended"""
    connected(); live(); advance(1000)
    for after in (1, 44, 150, 292):
        pulled(); Car.once_more_after = after; Car.connect(); page_asks(); comes("%d ms after it was asked" % after); check("it was asked once", len(Car.asked_phone) == 1, Car.asked_phone); advance(1000)
    Car.once_more_after = None; pulled(); Car.connect(); until(lambda: props["car"] == 2, 3000); advance(450); press(2, 1); until(lambda: Car.asked_phone, 3000); advance(30)
    w32(Car.QUEUE + 20, MENU, 2); Car.car_takes(0); advance(30); check("the menu says something else at that moment, and the car takes the screen: that stays noted", Car.get(Car.SCREEN + 0x1C) == 0, Car.get(Car.SCREEN + 0x1C))
    Car.put(Car.STATUS, 2); advance(200); check("also when its word is noted", Car.get(Car.SCREEN + 0x1C) == 0 and Car.get(Car.STATUS) == 2, (Car.get(Car.SCREEN + 0x1C), Car.get(Car.STATUS)))
    for after in (1, 17, 38):
        pulled(); Car.connect(); page_asks(); until(lambda: Car.asked_phone, 3000); advance(after); soon_done.clear(); Car.hum(); Car.unplug(); advance(1000)
        check("unplugged %d ms after it was asked: nothing stays noted" % after, Car.get(Car.SCREEN + 0x1C) == 0, Car.get(Car.SCREEN + 0x1C))


def told_the_cars(): return told() == Car.UNIT[:4]
def not_asked(n): return Car.says[n:] == [3] and not Car.asked_phone      # DiPO.exe is told that CarPlay is on the screen, but asks the phone for nothing
def who_has(): return Car.stream, Car.get(Car.SCREEN + 0x1C), props["live"]
KEEPS = (True, 3, 0)                                                          # an adapter has the screen, though nobody shows its picture
def unasked():
    """an adapter for CarPlay without a cable in the iPhone's place, which does not wait to be asked for its screen. That was news: the menu switched to the car's own CarPlay page, and this app was ended"""
    connected(); live(); advance(1000); n = pulled()
    check("the iPhone is gone, and the app is in full view", now_is("car", "live") == (1, 0) and Car.get(Car.SCREEN + 0x1C) == 0, props)
    Car.unasked(); page_asks(); comes("it takes the screen by itself")
    check("the phone was not asked for that", not_asked(n), (Car.says[n:], Car.asked_phone)); m = the_log().count("once more:")
    advance(15000); check("the picture stays, from the stream's first one on", props["live"] == 2 and Car.stream and the_log().count("once more:") == m, (props, the_log()[-900:]))
    check("fingers go to the right place", tap(), Car.touches)
    n = pulled(); check("unplugged: the screen is noted as the car's", Car.get(Car.SCREEN + 0x1C) == 0 and props["live"] == 0, (Car.get(Car.SCREEN + 0x1C), props))
    for ms in (60, 120, 230, 600): Car.unasked(after=ms); page_asks(); comes("%d ms after it has connected" % ms); n = pulled()
    Car.connect(); place(2); press(2, 0); advance(600); Car.mem[Car.ASK_NOT] = 0; m = len(Car.sent); Car.menu(3); advance(4000)
    check("the car's own page has had a stream meanwhile", Car.stream and len(Car.sent) > m + 60, len(Car.sent) - m)
    Car.menu(Car.OTHER); advance(500); n = pulled(); place(4); press(2, 1); advance(600)
    Car.unasked(); page_asks(); comes("after that"); check("and the phone was not asked for it either", not_asked(n), (Car.says[n:], Car.asked_phone))


def unaskedquick():
    """the moment in which it is connecting (3) is short, or falls between two looks. And the page has asked long ago"""
    connected(); live(); advance(1000)
    for lasts, after, first in ((40, 60, None), (0, 120, None), (0, 60, 20), (284, 120, 0), (0, 120, 60)):
        n = pulled(); Car.unasked(first, after, lasts); page_asks(); comes("connecting for %d ms, %d until it takes the screen" % (lasts, after)); check("and the phone was not asked", not_asked(n), (Car.says[n:], Car.asked_phone)); advance(1000)
    for ms in (0, 130, 1900): pulled(); press(2, 1); advance(300); Car.unasked(after=max(ms, 120), lasts=40); comes("the page has asked before it came, %d ms" % ms); advance(1000)


def unaskedfirst():
    """it is the first that connects after the unit's start. DiPO.exe starts its thread for touches as it notes "CarPlay" for the first time, and only then leaves the phone its screen while the car shows a popup"""
    start(); place(4); press(2, 1); advance(900)
    for name in ("the first one", "the next one"):
        n = pulled(); Car.unasked(); page_asks(); comes(name); advance(1000)
        check(name + ": a tap arrives, and the phone was not asked", tap() and not_asked(n), (Car.touches, Car.asked_phone, Car.says[n:]))
        check(name + ": what the menu says next is news again", Car.get(Car.STATUS) == Car.OTHER, Car.get(Car.STATUS))
        m = len(Car.sent); Car.menu(5); advance(1500); check(name + ": a popup of the car leaves the picture alone", Car.stream and props["live"] == 2 and len(Car.sent) > m + 20 and Car.get(Car.SCREEN + 0x1C) == 3, (Car.stream, props, len(Car.sent) - m))
        Car.menu(Car.OTHER); advance(1500); check(name + ": and after it the picture is there", Car.stream and props["live"] == 2 and Car.get(Car.SCREEN + 0x1C) == 3, (Car.stream, props, Car.get(Car.SCREEN + 0x1C))); check(name + ": as are touches", tap(), Car.touches)
    pulled(); Car.unasked(); page_asks(); comes("once more"); Car.menu(0); advance(1500); check("the camera takes the screen all the same", not Car.stream and Car.get(Car.SCREEN + 0x1C) == 2, (Car.stream, Car.get(Car.SCREEN + 0x1C)))
    Car.menu(3); advance(3000); check("and the picture is there after it, with touches", props["live"] == 2 and Car.stream and not Car.asked_menu and tap(), (props, Car.stream, Car.asked_menu, Car.touches))


def unaskedtile():
    """as the app's page does it: opened with nothing plugged in, it waits in its tile, and goes to full view 0.4 seconds after something has connected"""
    connected(); live(); advance(1000)
    def opened(): n = pulled(); place(3); press(2, 1); advance(800); return n
    def to_full(): until(lambda: props["car"] == 2, 3000); advance(400); place(4); advance(600)      # until the picture is drawn in the new place, and touches fit it
    for ms in (60, 120, 230):
        name = "%d ms after it has connected" % ms; n = opened(); Car.unasked(after=ms); to_full(); comes(name)
        check(name + ": the phone was not asked, and a tap arrives", not_asked(n) and tap(), (Car.says[n:], Car.asked_phone, Car.touches))
    n = opened(); Car.connect(); to_full(); comes("an iPhone"); check("which is asked once, as ever", Car.says[n:] == [3] and len(Car.asked_phone) == 1, (Car.says[n:], Car.asked_phone))
    n = opened(); Car.unasked(); check("the page stays in its tile: the picture is there, and the menu is not asked to switch", until(lambda: props["live"] == 2 and "at" in drawn, 5000) and not_asked(n) and not Car.asked_menu, (props, Car.asked_menu, Car.says[n:]))
    advance(4000); check("and it stays", props["live"] == 2 and Car.stream and not Car.asked_menu, (props, Car.stream, Car.asked_menu))
    opened(); Car.unasked(); advance(900); place(2); press(2, 0); advance(3000)
    check("the tile goes before it connects: it has the car's own page then, as without this app", len(Car.asked_menu) == 1 and Car.stream and Car.get(Car.SCREEN + 0x1C) == 3, (Car.asked_menu, Car.stream, Car.get(Car.SCREEN + 0x1C)))


def unaskedopen():
    """after the car's own CarPlay the adapter is unplugged, this app is opened, and only then the adapter is plugged in again: it has the full size"""
    put(HOME + "data\\theirs"); start(); press(2, 1); advance(1500); Car.unasked(); until(lambda: props["car"] == 2, 5000); advance(400); place(4); advance(600)
    comes("it takes the screen while the app waits in its tile"); check("and was told the full size", Car.size == (748, 856), Car.size)


def unaskedlate():
    """one that says first, as an iPhone does, that the car has the screen, and takes it then"""
    connected(); live(); advance(1000); pulled()
    for ms in (80, 130, 300, 700, 1000): Car.unasked(first=60, after=ms); page_asks(); comes("%d ms after it has connected" % ms); pulled()
    Car.connect(); n = len(Car.says); page_asks(); comes("an iPhone after that"); check("which is asked once, as ever", Car.says[n:] == [3], Car.says[n:])


def unaskedbusy():
    """DiPO.exe cannot be called when the phone is to be asked: the screen does not stay noted as the phone's, or the car's own page would be black after that"""
    connected(); live(); advance(1000); pulled(); Car.connect(); page_asks(); check("it is noted so while the iPhone connects", Car.get(Car.SCREEN + 0x1C) == 3)
    Car.answers = False; w32(Car.QUEUE + 16, 2); check("no answer: said, and the screen is the car's", until(lambda: props["live"] == -2, 30000) and Car.get(Car.SCREEN + 0x1C) == 0, (props, Car.get(Car.SCREEN + 0x1C)))
    advance(6000); check("and that stays", Car.get(Car.SCREEN + 0x1C) == 0, Car.get(Car.SCREEN + 0x1C))


def unaskedleft():
    """full view is left while it connects, or before the page has asked for its picture. It keeps the screen then, and the car's own page has the picture as soon as it is opened"""
    connected(); live(); advance(1000)
    pulled(); place(4); press(2, 1); Car.unasked(); advance(900); place(2); press(2, 0); advance(3000)
    check("before it connects: it has the car's own page then, as without this app", len(Car.asked_menu) == 1 and Car.stream and Car.get(Car.SCREEN + 0x1C) == 3, (Car.asked_menu, Car.stream, Car.get(Car.SCREEN + 0x1C)))
    for ms, name in ((1900, "while it connects"), (2030, "just before it takes the screen"), (2130, "just after that"), (2300, "as its stream begins"), (2700, "a moment later")):
        Car.menu(Car.OTHER); Car.unplug(); place(4); advance(700); Car.connect(); advance(1200); live(); advance(1000); pulled(); Car.unasked(); advance(ms - 100); place(2); press(2, 0); advance(3000)
        check(name + ": it keeps the screen, though nobody shows the picture, and nothing is opened", who_has() == KEEPS and not Car.asked_menu, (who_has(), Car.asked_menu))
        Car.menu(3); advance(3000); check(name + ": and the car's own page has it when it is opened", Car.stream and Car.get(Car.SCREEN + 0x1C) == 3, who_has())
    Car.menu(Car.OTHER); Car.unplug(); place(4); advance(700); Car.connect(); advance(1200); live(); advance(1000); pulled(); Car.unasked(); advance(2500); check("the page does not ask for it: it is waited for", Car.stream and not Car.asked_menu)
    advance(4000); check("not for ever: it is known as an adapter then, and keeps the screen", who_has() == KEEPS and not Car.asked_menu, (who_has(), Car.asked_menu)); live()


def lets_go(takes=500, ends=0):
    """an adapter shows a picture of its own until its iPhone is there. Then it lets go of the screen, and takes it again for the iPhone's: 0.3 to 1.2 s later in the logs of a car, where the old stream was over at once or a moment later"""
    drawn.pop("at", None); Car.put(Car.SCREEN + 0x1C, 0)
    if ends: soon_done.append((now + ends, Car.stop))
    else: Car.stop()
    if takes is not None: soon_done.append((now + takes, Car.phone_takes))
def unaskedagain():
    """the adapter's own picture is there, then its iPhone comes"""
    connected(); live(); advance(1000)
    for i, (stays, takes, ends) in enumerate(((2020, 250, 0), (3700, 150, 60), (3770, 484, 30), (300, 812, 0), (25000, 1166, 100))):      # the first one that is unplugged is an iPhone, the others are adapters
        name = "after %d ms, for %d ms" % (stays, takes); n = pulled(runs=i < 2)
        check("unplugged%s: the screen is the car's" % (", and the stream ends last" if i < 2 else ""), now_is("car", "live") == (1, 0) and Car.get(Car.SCREEN + 0x1C) == 0 and Car.says[n - 1:] == [3], (props, Car.get(Car.SCREEN + 0x1C), Car.says)); Car.unasked(); page_asks(); comes("its own picture"); advance(stays); m = the_log().count("once more:"); lets_go(takes, ends)
        advance(100); comes(name); check(name + ": and is drawn again", until(lambda: "at" in drawn and Car.stream, 3000), drawn); advance(300)
        check(name + ": the phone was not asked", Car.says[n:] == [3, 3] and not Car.asked_phone, (Car.says[n:], Car.asked_phone)); advance(4000)
        check(name + ": the picture stays, and a tap arrives", props["live"] == 2 and Car.stream and tap() and the_log().count("once more:") == m, (props, Car.stream, Car.touches))
    lets_go(); advance(1500); comes("and once more"); place(3); lets_go(); advance(1500); check("in the tile too", until(lambda: props["live"] == 2 and Car.stream and "at" in drawn, 5000) and not Car.asked_menu, (props, Car.asked_menu)); place(4); advance(600)
    for i in range(5): lets_go(484); advance(1000); check("five times in a row", props["live"] == 2 and Car.stream and not Car.asked_menu, (i, props, Car.stream, Car.asked_menu))
    lets_go(None); advance(3000); check("nobody comes: it is waited for", props["live"] == 2 and not Car.stream and not Car.asked_phone, (props, Car.asked_phone))
    advance(3000); check("but not for ever: the screen is the car's, and there is a button", props["live"] == 0 and Car.get(Car.SCREEN + 0x1C) == 0 and not Car.asked_phone, (props, Car.get(Car.SCREEN + 0x1C), Car.asked_phone))
    n = len(Car.says); press(2, 1); comes("the button"); check("which asks the phone", Car.says[n:] == [3] and len(Car.asked_phone) == 1, (Car.says[n:], Car.asked_phone))


def unaskedthere():
    """the adapter had connected before this app was opened, and its iPhone comes only now"""
    start(); place(4); Car.unasked(); advance(4000); Car.menu(3); advance(500); Car.menu(Car.OTHER); advance(500); Car.asked_menu.clear(); press(2, 1); comes("asked, as an iPhone"); Car.asked_phone.clear()
    advance(3000); lets_go(); advance(1500); comes("its iPhone's picture"); check("the phone was not asked for that", Car.stream and not Car.asked_phone, Car.asked_phone)
    advance(3000); lets_go(350, 60); advance(1500); comes("and once more"); check("and is there", Car.stream, who_has())


def unaskedaway():
    """something else happens while the adapter's next picture is waited for"""
    connected(); live(); advance(1000)
    def there(): Car.menu(Car.OTHER); pulled(); place(4); press(2, 1); advance(700); Car.unasked(); page_asks(); comes("its own picture"); advance(2500)
    there(); lets_go(None); advance(200); Car.unplug(); advance(300); check("it is unplugged: the screen is the car's", now_is("car", "live") == (1, 0) and Car.get(Car.SCREEN + 0x1C) == 0, (props, Car.get(Car.SCREEN + 0x1C)))
    Car.insists = 520
    for ms in (20, 100, 380, 450):                           # and the unit takes 100 for that: with the last one it has just taken the screen again, and does so once more
        there(); lets_go(500); advance(ms); place(2); press(2, 0); advance(3000)
        check("the page goes after %d ms: it keeps the screen, though nobody shows the picture, and nothing is opened" % ms, not Car.asked_menu and who_has() == KEEPS, (Car.asked_menu, who_has()))
    for ms in (20, 100, 480, 510):
        there(); lets_go(500); advance(ms); Car.menu(3); advance(10); place(2); press(2, 0); advance(3500)
        check("the car's own page is opened after %d ms: it has the picture" % ms, who_has() == KEEPS, who_has())
    Car.insists = None; there(); place(2); press(2, 0); advance(7000); check("the page goes, and it does not take the screen again: that is the car's", who_has() == (False, 0, 0) and not Car.asked_menu, (who_has(), Car.asked_menu))
    there(); lets_go(None); advance(200); Car.menu(0); advance(2000); check("the camera comes: it has the screen", Car.get(Car.SCREEN + 0x1C) == 2, who_has()); Car.menu(3); advance(3000); check("and after it the picture is there, asked for as ever", props["live"] == 2 and Car.stream and not Car.asked_menu, (who_has(), Car.asked_menu))
    there(); lets_go(None); advance(400); place(2); press(2, 0); advance(600); place(4); press(2, 1); check("the page has gone and is there again: it does not wait for that any more, but asks", until(lambda: props["live"] == 2 and Car.stream, 3000) and len(Car.asked_phone) == 1, (props, Car.asked_phone))


def unaskedown():
    """the car's own CarPlay page is opened while an iPhone connects: it has its picture, though the screen was noted as the phone's. The menu's word for it comes just before this page has gone, or just after"""
    connected(); live(); advance(1000); bad = []
    for where, before, times in ((4, 10, sorted({*range(250, 2000, 50), *range(440, 480, 2)})), (4, -2, range(250, 1150, 25)), (4, -12, range(262, 1150, 50)),      # an iPhone's first word comes at 470
                                 (3, 10, range(250, 1400, 50)), (3, -2, range(262, 1150, 50)), (3, -12, range(275, 1150, 100))):      # and from the tile
        for ms in times:
            pulled(); place(where); press(2, 1); advance(300); Car.connect(); advance(150); Car.put(Car.SESSION, 3); advance(ms - 150 - 110)
            if before > 0: Car.menu(3); advance(before)
            place(2); press(2, 0)
            if before < 0: advance(-before); Car.menu(3)
            advance(3500)
            if who_has() != KEEPS: bad.append((where, before, ms, who_has()))
            Car.menu(Car.OTHER); advance(700)
    check("whenever that is", not bad, bad)


def adapter_there(known=True):
    """an adapter shows its iPhone's picture in full view. Not known: it had connected before this app was opened, and was asked like an iPhone"""
    pulled(); place(4); press(2, 1); advance(700)
    if known: Car.unasked(); page_asks(); comes("an adapter"); advance(2500); return
    press(2, 0); place(2); Car.unasked(); advance(2500); Car.menu(3); advance(1500); insists, Car.insists = Car.insists, None; Car.menu(Car.OTHER); advance(700); Car.insists = insists
    Car.asked_menu.clear(); place(4); press(2, 1); comes("an adapter that was there before"); advance(2500)
def shuts(way=0):
    """this app is closed on the home screen. The page's word for it comes with its new place, just before or just after"""
    if way == 0: place(3); advance(1500); place(2); press(2, 0)
    elif way == 1: place(3); advance(1500); press(2, 0); place(2)
    elif way == 2: press(2, 0); place(2)
    else: place(2); press(2, 0)
def is_quiet(name): check(name + ": the menu is not asked to switch to the car's own page", not Car.asked_menu, (Car.asked_menu, Car.says[-4:], who_has()))
def opens_again(name, within=4500):
    """as the app's page does it: it asks half a second after it is on the screen, unless there is a picture"""
    drawn.pop("at", None); then = now; place(3); advance(400); place(4)
    if props["live"] < 1: press(2, 1)
    check(name + ": the picture is there again, in full", until(lambda: props["live"] == 2 and drawn.get("at") == place_of(10, 56 + (856 - Car.size[1]) // 2, 748, Car.size[1]), within), (props, drawn, Car.says[-4:], now - then)); is_quiet(name)
def unaskedshut(known=True):
    """this app is closed, and the car takes the screen. The adapter takes it again by itself half a second after that: the menu switched to the car's own CarPlay page then, and this app was ended. In a car, both times that it was closed on the home screen"""
    connected(); live(); advance(1000)
    for i, after in enumerate((520, 550, 300, 400, 480, 700)):
        Car.insists = after; adapter_there(known); shuts(i % 4); advance(4000); name = "closed, and it takes the screen again after %d ms" % after
        is_quiet(name); check(name + ": it has the screen, and nobody else knows better", who_has() == KEEPS, who_has())
        check(name + ": and the unit's player gets none of the large pictures", Car.size == Car.OURS[:2] and Car.played == 0 and Car.player == "waits" and Car.lost == 0, (Car.size, Car.played, Car.player, Car.lost))
        opens_again(name + ". Opened again"); advance(1500); check("with touches", tap(), Car.touches)
        for j in range(3): shuts(3 - i % 4); advance((600, 1700, 9000)[j]); opens_again("and once more, after %d ms" % (600, 1700, 9000)[j]); advance(1000)
def unaskedshutold():
    """the same with one that was there before this app: nothing is known of it"""
    unaskedshut(False)


def unaskedshutown():
    """the car's own CarPlay page is opened after this app was closed. With the car's size it shows the picture, as its player has read along"""
    put(HOME + "data\\full-try"); start();      # that mark: the size is left alone at this start
    Car.insists = 520
    for known in (True, False):
        for ms in (100, 300, 700, 900, 1100, 1300, 1600, 2000, 2600, 5000):
            Car.unplug(); place(2); advance(1500); Car.menu(3); advance(1500); Car.menu(Car.OTHER); advance(1000)      # the car's own page was the last one: it has the car's size
            Car.unasked(); advance(3000); Car.menu(3); advance(500); insists, Car.insists = Car.insists, None; Car.menu(Car.OTHER); advance(700); Car.insists = insists; Car.asked_menu.clear()
            place(4); press(2, 1); check("shown here, small", until(lambda: props["live"] == 2, 5000) and Car.size == Car.UNIT[:2], (props, Car.size))
            if known: shuts(3); advance(3000); opens_again("it is known now")
            advance(1000); shuts(3); advance(ms); Car.menu(3); advance(3500); n, played = len(Car.sent), Car.played; advance(2000)
            check("%s, the own page is opened after %d ms: it has the picture" % (("not known", "known")[known], ms), Car.stream and Car.get(Car.SCREEN + 0x1C) == 3 and len(Car.sent) > n + 60 and Car.played > played + 60 and Car.get(Car.STATUS) == 3 and props["live"] < 1,
                  (who_has(), len(Car.sent) - n, Car.played - played, Car.player, Car.get(Car.STATUS)))


def unaskedloan():
    """the camera, a call or the radio takes the screen, and the adapter takes it again by itself after that, before this app asks for it or just then. NOT seen in a car, where it was asked 0.3 to 0.5 s after that each time"""
    connected(); live(); advance(1000); Car.insists = 520; adapter_there()
    for after in (520, 460, 300):
        Car.insists = after
        for first, wait, last in ((0, 3000, 3), (0, 3000, 6), (1, 2500, 3), (4, 2500, 6), (0, 250, 3), (2, 2500, 6)):
            Car.menu(first); advance(wait); Car.menu(last); name = "%d, then %d, and it takes the screen again after %d ms" % (first, last, after); advance(3500)
            is_quiet(name); check(name + ": the picture is there", props["live"] == 2 and Car.stream and tap(), (who_has(), Car.says[-4:])); Car.menu(Car.OTHER); advance(1500)


def unaskedmore():
    """the picture has to begin anew: the car takes the screen for that, and the adapter takes it again before it is asked"""
    connected(); live(); advance(1000)
    for after in (520, 300, 400, 460, 495, 505):
        Car.insists = after; adapter_there(); n = the_log().count("once more:"); Car.stop(); name = "it takes the screen again after %d ms" % after
        check(name + ": the stream has ended, so it begins anew", until(lambda: the_log().count("once more:") > n and props["live"] == 2 and Car.stream, 6000), (who_has(), the_log()[-600:])); is_quiet(name)
        m = the_log().count("once more:"); advance(9000); check(name + ": and that is all", the_log().count("once more:") == m and props["live"] == 2 and tap(), (props, the_log()[-900:]))
    Car.plays = False; Car.phone_sends = False; Car.stop(); check("one that never sends a picture again: given up, not tried for ever", until(lambda: props["live"] < 0, 90000), (props, the_log()[-600:])); is_quiet("given up")


def goes(by_force=False):
    """this app goes, and its threads with it. What it has put into DiPO.exe stays, and so does the thread there that reads the map's stream"""
    global came, updates
    timers.clear()
    if not by_force: threads.append(gui); gui.wake, gui.then = now, lambda: 0; until(lambda: gui not in threads)
    threads[:] = [t for t in threads if Dim.ROOM <= t.pc < Dim.END]; came = updates = 0; Decoder.use = ""
    for x in (pending, born, held, locks): x.clear()
    for h in [h for h, f in files.items() if "DIPOQUEUE" in str(f)]: del files[h]; events.pop(h, None)
def its_memory(): return next(bytes(uc.mem_read(a, end + 1 - a)) for a, end, _ in uc.mem_regions() if a == base)
def opens(memory):
    """after goes(): it is opened again, with its memory as it was before the first start. The car's programs have gone on"""
    global gui
    uc.mem_write(base, memory); props.clear(); links.clear(); cmd = alloc(256); wput(cmd, '0x00000004 %s "" "" 0:3:1:0:0x0a:2' % APP_ID)
    gui = Thread(base + entry, (1, 0, cmd), "first thread"); run(gui); advance(3500); place(4); advance(1000)
def unaskedend():
    """this app ends while the adapter's picture is shown, as when another app is opened. In the car's size: the car's own CarPlay page does not come up over that, and the next start of this app finds a stream that runs already, and whose only
    whole picture has gone by"""
    Car.fails_later = True; memory = its_memory(); small = HOME + "data\\full-try"; put(small); start(); place(4); advance(900); Car.insists = 520      # that mark: the size is left alone at this start
    for place_ in (4, 3, 2):
        pulled(); place(4); press(2, 1); advance(700); Car.unasked(); page_asks(); check("an adapter, in the car's size", until(lambda: now_is("live", "pictureHeight") == (2, 480), 5000), props); advance(2500)
        place(place_); press(2, int(place_ > 2)); advance(1500); played = Car.played; goes(); advance(4000); name = "ended from place %d" % place_
        is_quiet(name); check(name + ": the adapter has the screen, and the car's size is noted for the next one", who_has()[:2] == KEEPS[:2] and told_the_cars(), (who_has(), told()))
        check(name + ": the unit's player reads on, so the ring does not fill up", Car.player in ("waits", "reads") and Car.lost == 0 and Car.played > played, (Car.player, Car.lost, Car.played - played))
        put(small); opens(memory); press(2, 1); then = now; check("opened again: the picture is there within 4 seconds", until(lambda: props["live"] == 2 and "at" in drawn, 4000), (now - then, props, the_log()[-700:])); is_quiet("opened again"); advance(1500)


def unaskedendlarge():
    """the same in the full size. The unit's player would fail with it as soon as nobody keeps it from that, so the car takes the screen, as without all this. And from an iPhone at any time"""
    Car.fails_later = True; memory = its_memory(); connected(); live(); advance(1000); adapter_there(); goes(); advance(1000)
    check("the car has the screen, and its player has not failed", who_has()[:2] == (False, 0) and Car.player != "failed", (who_has(), Car.player))
    opens(memory); pulled(); Car.connect(); page_asks(); comes("an iPhone"); advance(1500); goes(); advance(2000); check("an iPhone is left as it was: the car takes the screen", who_has()[:2] == (False, 0), who_has())


def adapterfirst():
    """the first adapter in this car: nothing is noted for one yet, so the menu switches to the car's own page this once. From its next connection on it does not, also after the app's next start"""
    memory = its_memory(); connected(); live(); advance(1000); mark = lambda: os.path.exists(real(HOME + "data\\adapter")); check("an iPhone by cable is no adapter", not mark())
    once = lambda: os.path.exists(real(HOME + "data\\adapter-1"))
    pulled(); Car.unasked(); page_asks(); advance(1500); check("it takes the screen by itself: that is news to DiPO.exe. Once is noted, and is no adapter yet", Car.asked_menu and once() and not mark(), (Car.asked_menu, once(), mark()))
    pulled(); Car.menu(Car.OTHER); place(4); press(2, 1); advance(700); Car.unasked(); page_asks(); advance(1500); check("its next connection does the same: now it is kept", Car.asked_menu and mark() and not once(), (Car.asked_menu, once(), mark()))
    check("said in the log, each time", "once is no adapter yet" in the_log() and "for the second time in this car" in the_log())
    pulled(); Car.menu(Car.OTHER); place(4); press(2, 1); advance(700); Car.unasked(); page_asks(); comes("its next connection")
    advance(1000); pulled(); goes(); opens(memory); press(2, 1); advance(700); Car.unasked(); page_asks(); comes("after the app's next start")


def cablelaunch():
    """SensPlay 0.8.2: a unit that starts its own CarPlay page as soon as an iPhone is plugged in, with this app in its tile (seen in one car: the phone has the screen a quarter of a
    second after it has connected, and the menu says so a quarter of a second later). For the core that looks as an adapter does. It is none: nothing is noted, however often it happens"""
    start(); place(3); advance(900); marks = lambda: sorted(f for f in os.listdir(real(HOME + "data")) if f.startswith("adapter"))
    for i in range(4):
        Car.connect(); until(lambda: Car.get(Car.SESSION) == 4, 3000); advance(250); Car.phone_takes(); advance(250); Car.menu(3); advance(2500); Car.menu(Car.OTHER); advance(500); Car.put(Car.SCREEN + 0x1C, 0); advance(250); Car.unplug(); advance(2000)
    check("the phone had the screen each time, and the core saw it", the_log().count(", owner 3,") >= 4, the_log().count(", owner 3,")); check("no note of an adapter, nor the first of one", marks() == [], marks())
    check("and nothing about one in the log", "adapter" not in the_log().replace("adapter.c", ""), [l for l in the_log().splitlines() if "adapter" in l][:3])


def adapterforgot():
    """SensPlay 0.8.2: the car is noted as one with an adapter, and then only iPhones by cable come, which wait to be asked. After the third in a row the note is gone; an adapter in between begins the count anew"""
    put(HOME + "data\\adapter"); mark = lambda: os.path.exists(real(HOME + "data\\adapter")); connected(); live(); advance(1000)
    check("said at the start", "an adapter has been in this car" in the_log())
    def cable(): pulled(); Car.menu(Car.OTHER); place(4); press(2, 1); advance(700); Car.connect(); page_asks(); comes("an iPhone by cable"); advance(1000)
    pulled(); check("the first that has waited: the note stays", mark()); cable(); pulled(); check("the second: it stays", mark())
    Car.menu(Car.OTHER); place(4); press(2, 1); advance(700); Car.unasked(); page_asks(); comes("an adapter in between"); advance(1000); pulled(); check("which is one: it stays", mark())
    cable(); pulled(); check("one by cable after it", mark()); cable(); pulled(); check("two", mark()); cable(); pulled()
    check("three in a row: the car is not dealt with as one with an adapter any more, said", not mark() and "not dealt with as one with an adapter any more" in the_log() and not [f for f in os.listdir(real(HOME + "data")) if f.startswith("adapter")], os.listdir(real(HOME + "data")))
    Car.menu(Car.OTHER); place(4); press(2, 1); advance(700); Car.connect(); page_asks(); comes("the next iPhone, as in a car that never had one")


def cableonly():
    """no adapter has ever been in this car: an iPhone by cable is dealt with as ever. The screen is not noted as the phone's before that is asked, nor after the app was closed"""
    connected(); live(); advance(1000); bad = []
    def looks(ms, name):
        for _ in range(ms // 10):
            advance(10)
            if Car.get(Car.SCREEN + 0x1C) == 3 and not Car.stream and len(Car.says) == n: bad.append((name, now))
    for i in range(3):
        n = pulled(); Car.connect(); looks(900, "it connects"); page_asks(); comes("an iPhone"); advance(1000)
        n = len(Car.says) + 1; shuts(i); looks(3000, "closed"); Car.menu(3); advance(1500); Car.menu(Car.OTHER); advance(700); place(4); press(2, 1); advance(1500)
    check("nothing is noted ahead", not bad, bad[:5]); check("and it is not taken for an adapter", not os.path.exists(real(HOME + "data\\adapter")))


def waitsasked():
    """an iPhone is left as it was: the car takes the screen when this app is closed, and the car's own page asks for it, whenever that is opened"""
    start(before=Car.connect); place(4); advance(900)
    for ms in (50, 200, 500, 900, 1100, 1400, 1700, 2100, 2500, 2700, 4000):
        press(2, 1); until(lambda: props["live"] == 2, 5000); advance(1000); shuts(3); advance(ms); n = len(Car.asked_phone); Car.menu(3); advance(4000)
        check("closed, and the own page is opened after %d ms: the iPhone gives it the picture" % ms, who_has()[:2] == KEEPS[:2] and Car.get(Car.STATUS) == 3, (who_has(), Car.asked_phone[n:])); Car.menu(Car.OTHER); advance(700); place(4); advance(600)
    press(2, 1); until(lambda: props["live"] == 2, 5000); advance(1000); shuts(3); advance(6000); check("closed: the car has the screen", who_has()[:2] == (False, 0), who_has())


def waitsleft():
    """CarPlay is left by the car's symbol on its page. An iPhone does not come again by itself, so this page has its button at once"""
    connected(); live(); advance(1000); pulled(); Car.connect(); page_asks(); comes("an iPhone"); advance(3000); n = len(Car.says); Car.put(Car.SCREEN + 0x1C, 0); Car.stop(); advance(300)
    check("at once", who_has() == (False, 0, 0) and Car.says[n:] == [], (who_has(), Car.says[n:]))
    press(2, 1); comes("the button"); advance(2000); pulled(runs=True); Car.connect(); page_asks(); comes("unplugged, and the stream ends last. Connected again")


def burst():
    """an adapter for CarPlay without a cable has kept all that its iPhone has drawn since it came, and sends that at once when it has the screen for it: in a car 48 pictures within 0.11 seconds, 60 and 61 within 0.6. The
    decoder needed up to a tenth of a second there to come to the first of them"""
    Car.kept, Car.heavy, Decoder.first, Decoder.delay = 61, 3, 100, 5; connected(); live(); advance(3000)
    check("none of them is lost, and the phone is asked once", len(Decoder.given) > 150 and Decoder.given == Car.sent[:len(Decoder.given)] and Car.says == [3] and props["live"] == 2, (len(Decoder.given), len(Car.sent), Car.says, props))
    check("nor is any afterwards", len(Car.sent) - len(Decoder.given) < 5 and Car.lost == 0, (len(Car.sent), len(Decoder.given), Car.lost))
    places = sum(n % 65536 == 0 for n in sizes.values()); check("memory was taken for as many as came until none had to wait any more, and not for each place", 30 < places < 100, places)


def both_there(): return now_is("dim", "live") == (5, 2) and Dim.on_ours()
def map_by_adapter():
    """an adapter that passes the map on, shown in full view with the map on the driver display"""
    map_on(30); advance(1200); live(); check("the map is there", until(lambda: props["dim"] == 5, 3000), props); advance(2000)
    Dim.alive = False; pulled(); Dim.server(); advance(200); Dim.connect(); Car.unasked(); page_asks(); comes("an adapter")
    check("with the map", until(both_there, 6000), props); advance(4000); Car.insists = 520
def stays(name):
    advance(2500); is_quiet(name); check(name + ": the picture is there again, and none is lost", props["live"] == 2 and Car.stream and Car.lost == 0 and "a picture is lost" not in the_log(), (props, Car.lost))
    check(name + ": the map stays", both_there() and "falls behind" not in the_log(), (props, the_log()[-500:]))


def mapburst():
    """an adapter lets go of the screen and takes it again, and sends all pictures that it has kept meanwhile at once, up to 61 in the log of a car. They wait for the decoder for a moment, which is not the map's fault"""
    map_by_adapter(); Car.kept, Car.heavy = 61, 3
    for takes, Car.begins, Decoder.delay in ((484, 200, 5), (1160, 1000, 10), (250, 2100, 10)):
        lets_go(takes); advance(takes + Car.begins); stays("after %d ms, the first picture %d ms later, %d ms for each" % (takes, Car.begins, Decoder.delay)); advance(1500)
    Car.begins = 1000; Car.menu(1); advance(2700); Car.menu(3); advance(2500); stays("after a call")


def fewslots():
    """the pictures that wait for the decoder: it keeps up, so a few places are enough, and not each of the 24 keeps memory for the largest picture"""
    connected(); live(); advance(6000); given = {a for a, n in sizes.items() if n == 65536} - set(spare.get(65536, []))
    check("after hundreds of pictures only a few places have memory", len(Decoder.given) > 200 and len(given) <= 6, (len(Decoder.given), len(given)))


def crash():
    """the handler in log.c: the last of the program that runs, or somebody deals with the error after all"""
    def handler(code): w32(record, code, 0, 0, base + 0x1000, 2, 0, 0x1234); call(links["AddVectoredExceptionHandler"], info)
    def the_cars(): return picture_size() == Car.UNIT and told() == Car.UNIT[:4]
    connected(); live(); advance(1000)
    record, context, info = alloc(64), alloc(96), alloc(8); w32(info, record, context)
    n = len(Car.written); handler(0xE06D7363); check("what C++ throws and catches changes nothing", len(Car.written) == n and picture_size() == Car.OURS)
    handler(0xC0000005); check("a crash: the next iPhone gets the car's own size", the_cars(), (picture_size(), told()))
    advance(400); check("and none of the other threads, which go on until the unit has ended them, sets ours again", the_cars(), (picture_size(), told()))
    advance(4000); check("the program goes on after all: ours again", picture_size() == Car.OURS and told() == Car.OURS[:4] and props["live"] == 2, (picture_size(), told(), props))


def ringlater():
    ring = Car.shared.pop("DIPOQUEUEMEM"); connected(); Car.shared["DIPOQUEUEMEM"] = ring; advance(3000)
    Car.mem[Car.ASK_NOT] = 0; Car.menu(3); advance(3000)
    check("the ring was made only after the iPhone had come: the unit's player gets none of the large pictures either", len(Car.sent) > 50 and Car.played == 0 and Car.player == "waits", (len(Car.sent), Car.played, Car.player))


def ring_waits(ms):
    """how long a picture lies in the ring before the decoder has it"""
    wrote, got, write, given = [], [], Car.write, Decoder.given
    def writes(*a): r = write(*a); wrote.append(now); return r
    class Given(list):
        def append(self, x): got.append(now); list.append(self, x)
    Car.write, Decoder.given = writes, Given(given); advance(ms); Car.write = write
    each = [min(g - t for g in got if g >= t) for t in wrote[:-3]]; return sum(each) / len(each), max(each)


def ringearly():
    """a picture is taken as soon as it is whole, once 120 have shown that they are"""
    connected(); live(); first = ring_waits(1500); advance(2000); then = ring_waits(3000)
    check("the first ones a round later, as before", first[0] > 6 and "taken without waiting a round" in the_log(), first)
    check("then at once: what is left is the decoder's own time here", then[0] < first[0] - 4 and then[1] <= 4.1, (first, then))
    n = len(Decoder.given); check("every one, whole and in order", n > 380 and Decoder.given == Car.sent[:n] and len(Car.sent) - n < 4 and props["live"] == 2, (n, len(Car.sent)))
    place(3); advance(3000); Car.unplug(); advance(3000); Car.connect(); place(4); advance(3000); n = len(Decoder.given)
    check("after a new connection too", until(lambda: props["live"] == 2, 9000) and ring_waits(2000)[0] < first[0] - 4 and Decoder.given[-1] in Car.sent[-3:], props)


def ringhalf():
    """a writer that sets the event before all of the picture is there: nobody has seen one"""
    Car.late = 2; connected(); live(); advance(8000); n = len(Decoder.given)
    check("a round is waited for with each", "taken without waiting" not in the_log(), the_log()[-400:])
    check("every one is whole and in order", n > 400 and Decoder.given == Car.sent[:n] and len(Car.sent) - n < 4 and props["live"] == 2, (n, len(Car.sent)))


def ringhalflater():
    """and one that begins to do so when pictures are taken at once: one is spoiled, and the picture begins anew with a whole one"""
    connected(); live(); advance(5000); Car.late = 2; advance(400)
    check("it is noticed", the_log().count("was not whole at once") == 1, the_log()[-600:])
    check("the picture is back", until(lambda: props["live"] == 2, 8000), props); n = len(Decoder.given); advance(4000)
    check("and stays, whole", props["live"] == 2 and len(Decoder.given) > n + 200 and all(g in Car.sent[-300:] for g in Decoder.given[n + 5:]) and the_log().count("was not whole at once") == 1, (props, len(Decoder.given) - n))


def mapsame():
    """only what has changed goes over to the driver display: what is on show is the whole picture all the same, each time. tests/data/map_shown.txt: the sums of the pictures, drawn as a whole"""
    whole, bad, wrote, shown = set(open(os.path.join(ROOT, "tests", "data", "map_shown.txt")).read().split()), [], [0], [0]
    def written(_u, _k, _a, size, _v, _): wrote[0] += size
    def led(_u, _k, a, _s, v, _):
        if a == Dim.DU + 0x220 and v & ~15 >= Dim.PIECE: shown[0] += 1; hashlib.md5(Dim.screen(v & ~15)).hexdigest() in whole or bad.append(shown[0])
    map_on(60, pictures=100); uc.hook_add(UC_HOOK_MEM_WRITE, written, begin=Dim.PIECE, end=Dim.PIECE + 0xFFFFFF); uc.hook_add(UC_HOOK_MEM_WRITE, led, begin=Dim.DU, end=Dim.DU + 0x6FFFF)
    advance(1200); live(); until(lambda: Dim.given == 100, 9000); advance(400)
    check("each is one of the pictures, to the last dot", shown[0] > 80 and not bad, (shown[0], bad[:9])); check("the last one is the last", look_at(99) < 4, look_at(99))
    check("and less than whole ones went over", wrote[0] < shown[0] * 640 * 384 * 4 * .9, wrote[0] / shown[0])


def exits():
    """as end_it(), but the program's other threads are gone with it, as on the unit. Gives how long it took"""
    global came, updates
    timers.clear(); threads.append(gui); gui.wake, gui.then, then = now, lambda: 0, now
    while gui in threads and now - then < 20000: advance(1)
    took = now - then
    for x in (threads, pending, born, held): x.clear()
    came = updates = 0; advance(1000); return took


def mapend():
    map_on(30); advance(1200); live(); check("the map is there", until(lambda: props["dim"] == 5, 3000), props); advance(1000); took = exits()
    marks = [f for f in os.listdir(real(HOME + "data")) if f.startswith(("map-try", "soft-try", "key-try"))]
    check("closed soon after the map came: no mark says that something went down", not marks, marks)
    check("the driver display is as it was", bytes(uc.mem_read(Dim.DU, 0x70000)) == Dim.before and Dim.pieces == 0, hex(Dim.shown()))
    check("and it does not take long", took < 1500, took)


def openapp():
    """a trial: an app of the iPhone's is opened from the page"""
    map_on(60, pictures=6000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); advance(500); n = len(Dim.commands); pictures = drawn["n"]
    for which, url in ((1, "waze:"), (2, "music:"), (3, "mobilephone:"), (4, "comgooglemaps:"), (5, "maps:")):
        press(21, which); advance(360); check(url + " once, for the middle screen", [dict(c) for c in Dim.commands[n:]] == [{"type": "requestUI", "params": {"url": url}}], Dim.commands[n:]); n = len(Dim.commands)
    check("said in the log", all("[open] %s is to be opened" % u in the_log() for u in ("waze:", "music:", "mobilephone:", "comgooglemaps:", "maps:")) and the_log().count("[open] sent after") == 5)
    press(21, 0); press(21, 6); press(21, 77); advance(500); check("another number is nothing", len(Dim.commands) == n)
    check("CarPlay and the map go on", props["live"] == 2 and props["dim"] == 5 and drawn["n"] > pictures + 60, props)
    press(21, 1); press(21, 2); advance(600); check("two at once: the later one", [c["params"]["url"] for c in Dim.commands[n:]] == ["music:"], Dim.commands[n:]); n = len(Dim.commands)
    Car.menu(0); advance(300); press(21, 1); advance(3000); Car.menu(3); advance(4000); check("during the camera: sent, and CarPlay is there again after it", len(Dim.commands) == n + 1 and props["live"] == 2 and not Car.asked_menu, (Dim.commands[n:], props)); n = len(Dim.commands)
    Car.unplug(); advance(1500); press(21, 1); advance(6000); check("the cable is pulled: nothing is sent, and that is said", len(Dim.commands) == n and "[open] waze: is not sent" in the_log(), Dim.commands[n:])



def dialalone():
    """without an iPhone, and without its file"""
    [put(HOME + "data\\" + f, b"\1") for f in ("set-clock", "dim-60")]; Dim.begin(); start(); place(4); advance(300); Dim.server(); check("no iPhone: the clock is there", until(lambda: Dim.on_ours() and dial_shown(*WHEN) < 12, 5000) and props["dim"] == 1, (props, hex(Dim.shown())))
    os.remove(real(HOME + "app\\qml\\img\\hodiny.raw")); press(20, 0); advance(500); check("off: the display is the car's while no map comes", Dim.untouched(), hex(Dim.shown())); Dim.connect(); Car.connect(); check("and the map comes with the iPhone", until(lambda: props["dim"] == 5 and Dim.on_ours(), 6000), props)


def cameramap():
    """the map on the driver display goes on while the home screen covers CarPlay, of which nothing is drawn then"""
    map_on(60); advance(1500); live(); until(lambda: props["dim"] == 5, 3000); press(18, 1); advance(40000); check("the map stays", props["dim"] == 5 and "does badly" not in the_log(), props); press(18, 0); advance(15000); check("and after it", props["dim"] == 5 and "does badly" not in the_log(), props)


def camerapages():
    """the camera over each page, with a picture that runs: CarPlay in full view, the home screen, the tile"""
    connected(); live(); advance(1500)
    for name, where, cover in (("CarPlay", 4, 0), ("the home screen", 4, 1), ("the tile", 3, 1), ("CarPlay again", 4, 0)):
        place(where); press(18, cover); advance(1500)
        for ms in (18000, 700, 60):
            Car.menu(0); advance(ms); n = drawn.get("n", 0); advance(100); check("%s, the camera for %d ms: nothing is drawn beside it" % (name, ms), ms < 100 or drawn.get("n", 0) == n, drawn.get("n", 0) - n); Car.menu(3)
            check("after it the car's own page is not called up, and the screen is held", until(lambda: props["live"] == 2 and Car.stream, 9000) and not Car.asked_menu and Car.get(Car.SCREEN + 0x1C) == 3, (Car.asked_menu, props)); n = drawn.get("n", 0); advance(2000)
            check("and the picture is drawn only if it is not covered", (drawn.get("n", 0) > n) == (not cover), drawn.get("n", 0) - n)
    check("and CarPlay takes a tap", tap())


def unitends(where=4, cover=0, camera=False):
    """the unit replaces this app with its own CarPlay page while pictures come: seen in the car on 30 December 2026, where that page then showed them green and cut off. An iPhone keeps the size it was told when it connected, and the
    unit's player cannot do it. What this app has written is taken back, so the next connection is right"""
    connected(); live(); advance(2000); place(where); press(18, cover); advance(1000)
    if camera: Car.menu(0); advance(3000)
    check("before it: our size is noted", told() == Car.OURS[:4] and picture_size() == Car.OURS, (told(), picture_size()))
    if not camera: check("and pictures come", Car.stream and Car.size == (748, 856), Car.size)
    place(2); press(2, 0); end_it(); check("ended in order, without waiting long", "exit 0" in the_log(), the_log()[-300:])
    check("the unit's size is noted again, for the settings and for the next iPhone", told() == Car.UNIT[:4] and picture_size() == Car.UNIT, (told(), picture_size()))
    check("the ring is left in order", not u32(Car.DATA + 20) and not [x for x in held if "DIPOQUEUE" in x], u32(Car.DATA + 20))
    check("the log says what the iPhone that is connected keeps", "keeps 748x856 until it is connected again" in the_log(), the_log()[-600:])
    threads.clear()                                        # the program is gone, and its threads with it
    if camera: Car.menu(3); advance(1000)
    Car.never = False; Car.stream or Car.phone_takes(); advance(2500); check("the unit's own page with that iPhone: its player fails, as in the car", Car.player == "failed", (Car.player, Car.played))
    Car.unplug(); advance(1500); Car.player = "none"; w32(Car.DATA + 20, 0); w32(Car.DATA + 12, 0); w32(Car.DATA + 8, u32(Car.DATA + 4)); Car.played = 0; Car.connect(); advance(1500); Car.stream or Car.phone_takes(); advance(2500)
    check("unplugged and connected once: the unit's own size, and its player shows every picture", Car.size == (748, 480) and Car.player in ("waits", "reads") and Car.played > 50, (Car.size, Car.player, Car.played))


def unitendscovered(): unitends(cover=1)
def unitendstile(): unitends(3, 1)
def unitendscamera(): unitends(camera=True)


def homequick():
    """the round button and CarPlay in turn, faster than either is done"""
    connected(); live(); advance(1000)
    for ms in (20, 60, 130, 300, 700, 1500, 40, 250, 900, 90): press(2, 0); advance(ms); press(2, 1); advance(ms)
    check("after all of it CarPlay is there", until(lambda: props["live"] == 2 and Car.stream, 9000), (props, Car.says)); drawn.pop("at", None); advance(500); check("and drawn, in full view", drawn.get("at") == place_of(10, 56, 748, 856), drawn.get("at")); advance(400); check("and takes a tap", tap())
    for ms in (20, 200, 1200): press(2, 1); advance(ms); press(2, 0); advance(ms)
    advance(4000); n = drawn["n"]; advance(2000); check("ended last: it stays so, and nothing is drawn", props["live"] == 0 and drawn["n"] == n, (props, drawn["n"] - n))
    Car.unplug(); advance(1500); check("unplugged on the home screen: said", props["car"] == 1, props); Car.connect(); advance(1500); n = len(Car.says); advance(3000); check("connected there: CarPlay is not opened by itself", props["car"] == 2 and props["live"] == 0 and 3 not in Car.says[n:], (props, Car.says)); live()


def speed():
    """how much the program does for each picture, and for each second without one: read by test_speed.py. Counts, not times: the same on every PC"""
    def code(_uc, _at, size, _): work["code"] += size
    def write(_uc, _kind, _at, size, _value, _): work["written"] += size

    def measure(name, ms):
        for k in work: work[k] = 0
        late.clear(); came_, decoded, shown = len(Car.sent), len(Decoder.given), drawn.get("n", 0)
        advance(ms)
        got = dict(work, seconds=ms / 1000, came=len(Car.sent) - came_, decoded=len(Decoder.given) - decoded, drawn=drawn.get("n", 0) - shown, latest=max(late, default=0))
        print("count", name, json.dumps(got))

    uc.hook_add(UC_HOOK_BLOCK, code, begin=base, end=base + 0xFFFFFF)       # before anything runs: what is translated already is not counted
    uc.hook_add(UC_HOOK_MEM_WRITE, write, begin=HEAP, end=HEAP + HEAP_SIZE - 1)
    uc.hook_add(UC_HOOK_MEM_WRITE, write, begin=Share.AT, end=Share.AT + Share.SIZE - 1)
    put(HOME + "data\\share-good")                          # as it is from the second start on
    start(); place(4); advance(3000); measure("waiting", 4000)
    Car.connect(); advance(1200); live(); measure("first pictures", 500)      # these are copied in both ways in turn, later ones only in the unit's, as time stands still here
    advance(3000); measure("full view", 2000)
    place(3); advance(2000); measure("tile", 2000)
    place(2); advance(4000); measure("closed", 4000)


# ---- V60 0.6: the song, the buttons on the steering wheel, the start with the car ----
class Song:
    """the manager of DiPO.exe with its store of five songs, as Nordlys describes it for an IHU 3.0; in a 3.2 where the app expects it, or elsewhere"""
    GUESS, MANAGER, STORE, TEXTS = 0xD0574, 0x208000, 0x209000, 0x20A000
    at, way, n = GUESS, 6, 0

    def code_uses(place=None): Car.put(0x1E200, place or Song.at)       # before start(): the program's code has that address, and its checksum counts it in
    def text(t):
        """a text object, by one of the ways a text may begin"""
        a = Song.TEXTS + 0x100 * Song.n; Song.n = (Song.n + 1) % 64; raw = (t if isinstance(t, bytes) else t.encode("utf-16le")) + b"\0\0"
        Car.mem[a:a + 0x100] = bytes(0x100)
        if Song.way < 5: Car.mem[a + 4 * Song.way:a + 4 * Song.way + len(raw)] = raw
        else: Car.put(a + 4 * (Song.way - 5), a + 0x40); Car.mem[a + 0x40:a + 0x40 + len(raw)] = raw
        return a
    def begin(at=None):
        Song.at = at or Song.at; Car.put(Song.at, Song.MANAGER); Car.put(Song.MANAGER, Song.STORE, 0, 0, 0); Car.put(Song.MANAGER + 0x20, 0); Car.mem[Song.MANAGER + 0x2F] = 0
    def play(title, artist, which=0, state=1):
        e = Song.STORE + 44 + 48 * which
        Car.put(e, 0, 0, 0, 0, 0, 0)                                    # as DiPO.exe does: emptied first
        Car.put(e, 7, 1, 0x30000, Song.text(title), 0x30000, Song.text(artist)); Car.put(Song.MANAGER + 0xC, which); Car.put(Song.MANAGER + 0x20, state); Car.mem[Song.MANAGER + 0x2F] = 1
    def state(v): Car.put(Song.MANAGER + 0x20, v)
    def empty(which=0): Car.put(Song.STORE + 44 + 48 * which, 0, 0, 0, 0, 0, 0)
    def goes_on(which): Song.empty(which); Car.put(Song.MANAGER + 0xC, which)       # DiPO.exe is at its next entry and has emptied it: what it does when a song's cover or state fails to come
    def looked(): return [(a, n) for a, n in Car.read_at if (a, n) == (0xD0300, 0x500) or a in (Song.GUESS, Song.at) or Song.MANAGER <= a < Song.TEXTS + 0x4000]
    def now(): return now_is("songState", "songIs", "songPlays", "songTitle", "songArtist")


def song_begins(at=None, uses=True, way=6):
    Song.way = way
    if uses: Song.code_uses(at)
    start(before=lambda: Song.begin(at)); place(4); advance(900)
    check("off after installing: nothing of it is read", props["songOn"] == 0 and props.get("songState", 0) == 0 and not Song.looked(), (props, Song.looked()[:4]))
    Car.connect(); advance(3000); check("nor with an iPhone", not Song.looked(), Song.looked()[:4])
    press(30, 1); advance(600); check("turned on: remembered, and it looks for the place", props["songOn"] == 1 and props["songState"] == 2 and props["dialGuided"] == 1 and os.path.exists(real(HOME + "data\\set-guided")), props)


def songthe():
    """0.7.0, found by another thread: a name whose first two letters read as an address too ("Th", "Di", "Ta", "He") was refused where DiPO.exe has memory there, and nothing was shown.
    With the map on, the emulated DiPO.exe has memory at those addresses (the library's room)"""
    Song.way = 6; Song.code_uses(); map_on(60, pictures=100); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); until(lambda: Dim.given == 100, 9000); advance(400); Song.begin(); press(30, 1)
    Song.play("Morning Drive", "The Demo Band"); check("an artist that begins like an address", until(lambda: Song.now()[3:] == ("Morning Drive", "The Demo Band"), 9000), props)
    Song.play("Take Me Home", "Dido", which=1); check("and a song and an artist that both do", until(lambda: Song.now()[3:] == ("Take Me Home", "Dido"), 3000), props)
    Song.play("Hey", "", which=2); check("and a short one without an artist", until(lambda: Song.now()[3:] == ("Hey", ""), 3000), props)


def song():
    song_begins(); advance(6000); check("no music: nothing is found and nothing shown", now_is("songState", "songIs") == (2, 0), props)
    Song.play("Želva", "Olympic"); check("a song plays: its place is found where it was expected, and it is named", until(lambda: Song.now() == (3, 1, 1, "Želva", "Olympic"), 9000), props)
    log = the_log(); check("the log says where, and how sure", "the place is d0574 (expected d0574), names begin in way 6 of 8, the code uses it 1 times" in log, [x for x in log.splitlines() if "[song]" in x])
    check("its beginning was not seen: no time", props["songSeconds"] == -1, props)
    Song.play("Dej mi víc své lásky", "Olympic", which=1); t = now; check("the next one", until(lambda: Song.now()[3] == "Dej mi víc své lásky", 2000), props); advance(3000)
    check("counted from when it began, with the time its name takes to come", 5 <= props["songSeconds"] <= 7, props["songSeconds"])
    Song.state(2); advance(1000); s = props["songSeconds"]; advance(4000); check("paused: it stays, and the time stands", Song.now()[1:3] == (1, 0) and props["songSeconds"] - s <= 1, props)
    Song.state(1); advance(3000); check("and goes on", props["songPlays"] == 1 and props["songSeconds"] >= s + 2, props)
    Song.state(3); advance(1000); Song.state(1); advance(1000); check("wound: the time is not known any more", props["songSeconds"] == -1 and props["songIs"] == 1, props)
    Song.empty(1); advance(6000); check("DiPO.exe empties the place while it plays: the last one stays for a while (0.8.1: eight seconds; up to 0.8.0 for as long as the iPhone played)", Song.now()[1:4] == (1, 1, "Dej mi víc své lásky"), props)
    advance(3500); check("and is gone then, playing or not", Song.now()[1] == 0, props)
    Song.state(0); advance(2000); check("stopped, and still empty: nothing", Song.now()[1] == 0, props)
    Song.play("Ελλάδα", "Ωμέγα", which=2); check("other letters are a name too", until(lambda: Song.now()[3:] == ("Ελλάδα", "Ωμέγα"), 3000), props)
    Song.play("Jasná zpráva", "", which=3); check("one without an artist", until(lambda: Song.now()[3:] == ("Jasná zpráva", ""), 3000), props)
    Car.unplug(); advance(1500); check("the iPhone is gone: none, and it waits", now_is("songState", "songIs") == (1, 0), props)
    log = the_log(); check("what a song is called is in no log", not any(w in log for w in ("elva", "Olympic", "Dej mi", "Jasn")), [x for x in log.splitlines() if "Olympic" in x][:3])
    check("the place is remembered for the next start", open(real(HOME + "data\\song-at"), "rb").read() == struct.pack("<II", 0x4971FD1F, 0xD0574))
    press(30, 0); advance(500); n = len(Song.looked()); Car.connect(); Song.play("Okno mé lásky", "Olympic"); advance(5000); check("turned off: nothing is read any more, and nothing shown", len(Song.looked()) == n and now_is("songOn", "songState", "songIs") == (0, 0, 0), props)
    check("only ever read", not Car.written or all(a < 0xD0300 or a >= 0xD0800 for a in Car.written if isinstance(a, int)), Car.written[:5])


def songnext():
    """0.8.0, a tester's car (XC90, IHU 3.2): the strip kept the song before while the iPhone played the next one. DiPO.exe had gone on to its next entry and left it empty; the last name stayed as long as the iPhone played"""
    song_begins(); Song.play("Morning Drive", "The Demo Band"); check("a song", until(lambda: Song.now()[3:] == ("Morning Drive", "The Demo Band"), 9000), props)
    Song.goes_on(1); advance(2000); check("DiPO.exe goes on to its next entry and leaves it empty, the iPhone plays: the one before stays for a moment", Song.now()[1:4] == (1, 1, "Morning Drive"), props)
    advance(2000); check("and is gone then, though the iPhone plays", Song.now()[1:3] == (0, 1), props)
    log = the_log(); why = [x for x in log.splitlines() if "is no song now" in x]
    check("the log says why, in numbers (0.8.1: and once more when nothing is shown any longer)", len(why) == 2 and "entry 1 is no song now, and DiPO.exe has gone on to it from the one shown: kind 0, title -1 and artist -1 signs long (-1: none), play state 1, from the iPhone 1" in why[0], why)
    advance(20000); check("nothing comes back of itself, and why is said once more now that nothing is shown (0.8.1), and not again", Song.now()[1] == 0 and the_log().count("is no song now") == 2 and the_log().count("[song] nothing to show") == 1, props)
    Song.play("Take Me Home", "Dido", which=2); check("the next song that can be read is shown", until(lambda: Song.now()[3:] == ("Take Me Home", "Dido"), 3000), props)
    Song.empty(2); advance(6000); check("emptied where it was read from, the iPhone plays: it stays for eight seconds (0.8.1; up to 0.8.0 for as long as the iPhone played)", Song.now()[1:4] == (1, 1, "Take Me Home"), props)
    check("and why is said of that too", the_log().count("entry 2 is no song now: kind 0") == 1, [x for x in the_log().splitlines() if "no song" in x])
    Song.goes_on(3); advance(3600); check("gone on from a held one: gone after the moment as well", Song.now()[1] == 0, props)
    once = 0
    for i in range(12):                                                 # a name that is there for less than two looks: read once, then emptied
        Song.play("Hey Now %d" % i, "Dido", which=i % 5); advance(130 + 10 * i); Song.empty(i % 5); advance(1500)
        if Song.now()[3] == "Hey Now %d" % i and "read once before its place was emptied" in the_log(): once = 1; break
    check("a name read once before DiPO.exe emptied it is shown", once, (props, [x for x in the_log().splitlines() if "[song]" in x][-8:]))
    advance(5000); check("and stays for its eight seconds", Song.now()[1] == 1 and Song.now()[3].startswith("Hey Now"), props)
    log = the_log(); check("what a song is called is in no log", not any(w in log for w in ("Morning", "Demo", "Take Me", "Dido", "Hey Now")), [x for x in log.splitlines() if "Dido" in x][:3])
    check("only ever read", not Car.written or all(a < 0xD0300 or a >= 0xD0800 for a in Car.written if isinstance(a, int)), Car.written[:5])


def songheld():
    """0.8.1, the owner's car with 0.8.0: 21 s into a song DiPO.exe emptied the entry it was at (kind 0, no name, the iPhone plays) and wrote nothing more for four minutes. The name stayed all that time"""
    song_begins(); Song.play("Morning Drive", "The Demo Band"); check("a song", until(lambda: Song.now()[3:] == ("Morning Drive", "The Demo Band"), 9000), props)
    advance(21000); Song.empty(0); advance(3000); check("its entry is emptied while the iPhone plays: the name stays at first, so that a short gap does not show", Song.now()[1:4] == (1, 1, "Morning Drive"), props)
    Song.play("Morning Drive", "The Demo Band"); advance(2000); Song.empty(0); advance(6500); check("it comes back and goes again: the time counts anew", Song.now()[1:4] == (1, 1, "Morning Drive"), props)
    advance(2500); check("after eight seconds it is gone, though the iPhone plays", Song.now()[1:3] == (0, 1), props)
    advance(240000); check("and stays gone for the four minutes of the car", Song.now()[1] == 0, props)
    log = the_log(); check("said in the log, in numbers, and few lines", log.count("entry 0 is no song now: kind 0, title") in (2, 3) and log.count("there is none now") == 1 and log.count("[song] nothing to show") == 1, [x for x in log.splitlines() if "[song]" in x][-10:])
    Song.play("Take Me Home", "Dido", which=1); check("the next song is shown", until(lambda: Song.now()[3:] == ("Take Me Home", "Dido"), 3000), props)
    log = the_log(); check("what a song is called is in no log", not any(w in log for w in ("Morning", "Demo", "Take Me", "Dido")), 0)


def songmoved():
    """the pointer is not where it was expected, but near, and texts begin another way"""
    song_begins(at=0xD0610, way=2); Song.play("Okno mé lásky", "Olympic"); check("found there", until(lambda: Song.now() == (3, 1, 1, "Okno mé lásky", "Olympic"), 9000), props)
    check("said in the log", "the place is d0610 (expected d0574), names begin in way 2 of 8" in the_log())


def songnone():
    """this DiPO.exe has nothing of that shape where it is looked for"""
    Song.code_uses(); start(); place(4); advance(900); press(30, 1); Car.connect(); advance(30000)
    check("it goes on looking, and shows nothing", now_is("songState", "songIs") == (2, 0), props); n = the_log().count("[song] looked")
    advance(280000); check("after five minutes it says that it was not found", props["songState"] == -2, props)
    check("with few lines in the log", n <= 5 and the_log().count("[song] looked") <= 24, (n, the_log().count("[song] looked")))
    live(); check("CarPlay is as ever", props["live"] == 2)


def songfalse():
    """something there looks like a manager, but its song has no name that can be read"""
    song_begins(); Song.play(bytes([3, 0, 7, 0, 1, 0, 2, 0, 9, 0]), "Olympic"); advance(15000); check("not taken", now_is("songState", "songIs") == (2, 0) and "the place is" not in the_log(), props)
    Song.play("--", "Olympic"); advance(8000); check("nor for signs alone", props["songState"] == 2, props)
    Car.put(Song.MANAGER + 0xC, 9); Song.play("Želva", "Olympic", which=0); Car.put(Song.MANAGER + 0xC, 9); advance(8000); check("nor if it counts a sixth song", props["songState"] == 2, props)
    Car.put(Song.MANAGER + 0xC, 0); Car.put(Song.STORE + 44 + 48 * 3 + 4, 0x12345); advance(8000); check("nor if another entry is of no known kind", props["songState"] == 2, props)
    Car.put(Song.STORE + 44 + 48 * 3 + 4, 0); check("as soon as all is as it has to be, it is", until(lambda: props["songState"] == 3 and props["songTitle"] == "Želva", 9000), props)
    Song.play("Želva \U0001F422", "", which=1); check("a small picture in a name is a pair of numbers: it is read whole, and a song may be without an artist", until(lambda: [ord(c) for c in props["songTitle"]] == [0x17D, 0x65, 0x6C, 0x76, 0x61, 0x20, 0xD83D, 0xDC22] and props["songArtist"] == "", 9000), [hex(ord(c)) for c in props["songTitle"]])
    Song.play(b"\x3d\xd8\x41\x00", "Olympic", which=2); advance(4000); check("half a pair is not a name: no title is shown rather than a wrong one, the artist is", now_is("songTitle", "songArtist") == ("", "Olympic"), props)


def songtwo():
    """two places lead to a song: which one is right cannot be told"""
    song_begins(); Car.put(0xD0700, Song.MANAGER); Song.play("Želva", "Olympic"); advance(15000); check("neither is taken", now_is("songState", "songIs") == (2, 0), props)
    Car.put(0xD0700, 0); check("one alone is", until(lambda: props["songState"] == 3, 9000), props)


def songnocode():
    """the shape is there, but the program's code never uses that address"""
    song_begins(uses=False); Song.play("Želva", "Olympic"); advance(15000); check("not taken, and said in the log", now_is("songState", "songIs") == (2, 0) and "the code does not use that place" in the_log(), props)


def songwrong():
    """found, and later the place leads elsewhere"""
    song_begins(); Song.play("Želva", "Olympic"); check("found", until(lambda: props["songIs"] == 1, 9000), props)
    Car.put(Song.at, 0x7FFF0000); advance(4000); check("it leads to memory that is not there: nothing is shown, and it is looked for anew", now_is("songState", "songIs") == (2, 0) and "looked for anew" in the_log(), props)
    Car.put(Song.at, Song.MANAGER); check("and found again", until(lambda: Song.now() == (3, 1, 1, "Želva", "Olympic"), 9000), props)
    Car.put(Song.MANAGER, 0x123); advance(4000); check("a manager without a store: the same", props["songIs"] == 0, props)
    Car.put(Song.MANAGER, Song.STORE); check("found once more", until(lambda: Song.now() == (3, 1, 1, "Želva", "Olympic"), 9000), props)
    Car.lives = False; running.remove("DiPO.exe"); advance(4000); check("DiPO.exe ends: the app goes on, and shows no song", EXE in running and now_is("car", "songIs") == (0, 0), props)
    Car.lives = True; running.insert(2, "DiPO.exe"); Car.stop(); Car.begin(); Song.begin(); Car.connect(); Song.play("Jasná zpráva", "Olympic")
    check("it comes back: so does the song", until(lambda: Song.now()[3:] == ("Jasná zpráva", "Olympic"), 15000), props)
    press(2, 1); check("and so does CarPlay", until(lambda: props["live"] == 2, 6000), props)


def songother():
    """the other DiPO.exe of a 3.2: nothing is known of it"""
    start(); place(4); advance(900); press(30, 1); Car.connect(); advance(5000); check("another program: said, and nothing is read for a song", props["songState"] == -1 and not Song.looked(), (props, Song.looked()[:3]))


def strip_dots(): s = Dim.screen(Dim.shown()); return [s[4 * (y * 640 + 96):4 * (y * 640 + 96 + 448)] for y in range(384, 418)]


def songstrip():
    """the line under the iPhone's map on the driver display"""
    Song.way = 6; Song.code_uses()
    map_on(60, pictures=100); advance(1200); live(); check("the map is on the driver display", until(lambda: props["dim"] == 5, 3000) and Dim.on_ours(), props)
    until(lambda: Dim.given == 100, 9000); advance(400); Song.begin(); plain0 = strip_dots(); whole = Dim.screen(Dim.shown()); plain = [bytes(4 * 448)] * 34      # 0.6.1: the line is under the map, on black
    press(30, 1); Song.play("Želva", "Olympic"); check("the song is found", until(lambda: props["songIs"] == 1, 9000), props); advance(1500)
    line = strip_dots(); check("the line is drawn, though no new picture of the map came", line != plain and line != plain0)
    small = Dim.screen(Dim.shown()); dot = lambda s, x, y: tuple(s[4 * (y * 640 + x):4 * (y * 640 + x) + 3])
    away = [abs(p - q) for y in range(40, 384, 9) for x in range(0, 640, 11) for p, q in zip(dot(small, x, y), dot(whole, x, y + 20))]
    check("V60 0.7.2: the map keeps its size and its whole width above the line, 640 x 344: 20 rows are cut at its top and 20 at its bottom", max(away) == 0, (sum(away) / len(away), max(away)))
    check("black between it and what can be seen no more, beside the line and under it", all(dot(small, x, y) == (0, 0, 0) for y in range(384, 424, 3) for x in (0, 20, 39, 95, 544, 600, 620, 639)) and all(dot(small, x, y) == (0, 0, 0) for x in range(0, 640, 3) for y in (418, 420, 423)))
    check("the map itself reaches its edges", any(dot(small, x, 40) != (0, 0, 0) for x in range(640)) and any(dot(small, x, 383) != (0, 0, 0) for x in range(640)) and any(dot(small, 0, y) != (0, 0, 0) for y in range(40, 384)) and any(dot(small, 639, y) != (0, 0, 0) for y in range(40, 384)))
    if os.environ.get("STRIP_SHOT"):                     # for the screenshots folder: the driver display as the emulator has it, BGRA
        from PIL import Image
        Image.frombuffer("RGBA", (640, 480), bytes(Dim.screen(Dim.shown())), "raw", "BGRA", 0, 1).convert("RGB").save(os.environ["STRIP_SHOT"])
    px = lambda rows, x, y: tuple(rows[y][4 * x:4 * x + 3])
    def lit(rows, least=150): xs = [x for y in range(34) for x in range(448) if min(px(rows, x, y)) > least]; return (min(xs), max(xs)) if xs else (0, 0)
    check("0.7.0: no plate: black at both ends of it", all(px(line, x, y) == (0, 0, 0) for y in range(34) for x in list(range(8)) + list(range(440, 448))))
    bright = sum(1 for y in range(34) for x in range(448) if min(px(line, x, y)) > 200); check("with the title in white letters", 150 < bright < 1500, bright)
    a, b = lit(line); check("a note, the title and the artist, in the middle of it", abs((a + b) / 2 - 224) <= 5 and 100 < b - a < 300, (a, b))
    note = sum(1 for y in range(34) for x in range(a, a + 18) if min(px(line, x, y)) > 150); check("the note comes first", 40 < note < 220, note)
    grey = sum(1 for y in range(34) for x in range(b - 60, b + 1) if 150 < min(px(line, x, y)) <= 200 and max(px(line, x, y)) < 215); check("the artist is grey, behind the title", grey > 60, grey)
    now_all = Dim.screen(Dim.shown()); rows = lambda s, a, b: s[4 * 640 * a:4 * 640 * b]; check("above the map and below the display's rows nothing is another", rows(now_all, 0, 40) == rows(whole, 0, 40) and rows(now_all, 424, 480) == rows(whole, 424, 480))
    Song.play("Dej mi víc své lásky", "Olympic", which=1); advance(5000); timed = strip_dots(); a2, b2 = lit(timed); check("the next song: another line, in the middle too, and no time is counted in it", timed != line and abs((a2 + b2) / 2 - 224) <= 5 and b2 - a2 > b - a, (a2, b2))
    advance(3000); check("it is not drawn anew with each second", strip_dots() == timed)
    Song.state(2); advance(1500); paused = strip_dots(); check("paused: dimmer, at the same place", paused != timed and lit(paused, 90) == (a2, b2) and sum(1 for y in range(34) for x in range(448) if min(px(paused, x, y)) > 200) == 0, lit(paused, 90)); Song.state(1); advance(1500); check("and as before when it goes on", strip_dots() == timed)
    Song.play("A very long title of a song that never ends, " * 2, "And a band with a long name too", which=2); advance(1500); long_ = strip_dots(); a3, b3 = lit(long_)
    check("a long one ends within the line, with three dots, and the artist gives way", long_ != timed and all(px(long_, x, y) == (0, 0, 0) for y in range(34) for x in list(range(8)) + list(range(440, 448))) and b3 - a3 > 400, (a3, b3))
    Song.play("Krátká", "A band whose name is so long that it would not fit behind any title at all, whatever it was", which=0); advance(1500); half = strip_dots(); a4, b4 = lit(half); check("a long artist is cut, the title is whole", half != long_ and b4 - a4 > 400 and all(px(half, x, y) == (0, 0, 0) for y in range(34) for x in list(range(8)) + list(range(440, 448))), (a4, b4))
    press(30, 0); advance(1500); check("turned off: the map as it was, in its full size", strip_dots() == plain0 and Dim.screen(Dim.shown()) == whole)
    press(30, 1); check("on again", until(lambda: strip_dots() != plain, 5000)); Car.unplug(); advance(3000); check("without an iPhone there is no line", props["songIs"] == 0)


def songdial():
    """V60 0.6 on 0.5.0: the line with the song and the clock between the dials. The line belongs to the iPhone's map: over the app's own picture there is none"""
    Song.way = 6; Song.code_uses(); put(HOME + "data\\set-clock", b"\1"); put(HOME + "data\\set-song", b"\1")
    map_on(60, pictures=6000); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    clock = lambda: Dim.on_ours() and dial_shown(*WHEN) < 12; map_ = lambda: Dim.on_ours() and dial_shown(*WHEN) > 40
    check("nobody guides: the clock", until(clock, 3000), props); advance(500); bare = strip_dots()
    Song.begin(); Song.play("Želva", "Olympic"); check("the song is found", until(lambda: props["songIs"] == 1, 9000), props); advance(1500)
    check("the clock stays as it is: no line over it", clock() and strip_dots() == bare, dial_shown(*WHEN))
    px = lambda rows, x, y: tuple(rows[y][4 * x:4 * x + 3]); white = lambda rows: sum(1 for y in range(34) for x in range(448) if min(px(rows, x, y)) > 200)
    guides(1); check("the iPhone guides: its map", until(map_, 600), props); advance(1500); check("and the line with the song is over it", 150 < white(strip_dots()) < 1500, white(strip_dots()))
    guides(0); check("the route ends: the clock again", until(clock, 8000), props); advance(1000); check("without the line, dot for dot as before", strip_dots() == bare)
    guides(1); check("and with the next route the line is back", until(map_, 600) and until(lambda: 150 < white(strip_dots()) < 1500, 2000), white(strip_dots()))
    check("the car's own pictures were not drawn in", all(Dim.screen(a) == b"\x77" * (640 * 480 * 4) for a in Dim.CAR))


def songdump():
    """a copy of DiPO.exe as it is in memory, for a USB stick"""
    Song.code_uses(); start(before=Song.begin); place(4); advance(900); Song.play("Želva", "Olympic"); os.makedirs(real("\\UH1")); put("\\UH1\\holiday.jpg", b"mine")
    advance(8000); check("nothing goes to a stick by itself", os.listdir(real("\\UH1")) == ["holiday.jpg"])
    press(31, 0); check("a tap: it reads", props["dumpSaid"] == 1, props); check("and then it is there", until(lambda: props["dumpSaid"] == 3, 15000), props)
    to = real("\\UH1\\CarPlayV60-zaznam"); check("two files", sorted(os.listdir(to)) == ["dipo-4971fd1f.bin", "dipo-4971fd1f.txt"], os.listdir(to))
    b = open(os.path.join(to, "dipo-4971fd1f.bin"), "rb").read(); check("the program as it lies in memory, from 10000 on", len(b) == 0x180000 and b[0xE000:0x28000] == bytes(Car.mem[0x1E000:0x38000]) and b[0xC0300:0xC0800] == bytes(Car.mem[0xD0300:0xD0800]))
    t = open(os.path.join(to, "dipo-4971fd1f.txt"), encoding="latin-1").read(); check("and what the places hold, in numbers", "d0574 -> 208000: 209000" in t and "DiPO.exe 4971fd1f, 1572864 of 1572864 bytes" in t, t[:300])
    check("no name of a song is in either", "elva".encode("utf-16le") not in b and "Olympic" not in t and b"O\0l\0y\0m\0p\0i\0c" not in b)
    check("what was on the stick is untouched", open(real("\\UH1\\holiday.jpg"), "rb").read() == b"mine"); check("nothing was written into DiPO.exe", not [a for a in Car.written if isinstance(a, int) and a >= 0xD0300])
    press(31, 0); check("once more: the same", until(lambda: props["dumpSaid"] == 3, 15000)); Car.connect(); advance(1500); live(); check("CarPlay is as ever", props["live"] == 2)


def libdump():
    """V60 0.7.2: with the map on, the same tap also saves the car's DipoClient.dll as it lies in memory and the words of the iPhone's session, to find where the icon among the iPhone's apps would be heard"""
    Song.code_uses(); map_on(60, pictures=100); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); until(lambda: Dim.given == 100, 9000); advance(400); os.makedirs(real("\\UH1"))
    before = list(Car.written); press(31, 0); check("a tap: it reads", props["dumpSaid"] == 1, props); check("and then it is there", until(lambda: props["dumpSaid"] == 3, 30000), props)
    to = real("\\UH1\\CarPlayV60-zaznam"); check("three files", sorted(os.listdir(to)) == ["dipo-4971fd1f.bin", "dipo-4971fd1f.txt", "dipoclient-4971fd1f.bin"], os.listdir(to))
    t = open(os.path.join(to, "dipo-4971fd1f.txt"), encoding="latin-1").read(); found = re.search(r"DipoClient.dll at (\w+): (\d+) of 1048576 bytes", t); check("the text says where the library is", found, t[:600])
    at = int(found.group(1), 16); b = open(os.path.join(to, "dipoclient-4971fd1f.bin"), "rb").read(); check("the library as it lies in memory", len(b) == 0x100000 and at == Dim.LIB and found.group(2) == "1048576", (hex(at), len(b), found.group(2))); m = bytes(uc.mem_read(at, 0x100000)); check("byte for byte", b == m, [hex(i) for i in range(0, 0x100000, 0x1000) if b[i:i + 0x1000] != m[i:i + 0x1000]][:20])
    words = re.findall(r"session \+(\w+): (\w+) (\w+) (\w+) (\w+); in the library: (\w+) (\w+) (\w+) (\w+)", t); check("eight lines of the session's words", [w[0] for w in words] == ["0", "10", "20", "30", "40", "50", "60", "70"], t[-900:])
    where = re.search(r"session at (\w+)", t); mem = where and bytes(uc.mem_read(int(where.group(1), 16), 128)); check("they are the session's, as they lie there", where and [int(x, 16) for w in words for x in w[1:5]] == list(struct.unpack("<32I", mem)), (where, words))
    check("and those that point into the library are told as places in it", all(int(w[5 + i], 16) == (int(w[1 + i], 16) - at if 0 <= int(w[1 + i], 16) - at < 0x100000 else 0) for w in words for i in range(4)), words)
    check("nothing was written into DiPO.exe for it", Car.written == before, Car.written[len(before):]); check("CarPlay goes on", props["live"] == 2 and props["dim"] == 5, props)
    press(31, 0); check("once more: the same", until(lambda: props["dumpSaid"] == 3, 30000)); check("CarPlay is as ever", props["live"] == 2)


def artdump():
    """V60 0.7.2: the same tap also saves what the album's cover needs: the words of the object for shared memory behind the store of songs, the picture that one of them leads to, as far as it
    can be read, and the code of the library whose function the program calls for it. All of it read, nothing written, and no name of a song in the text"""
    song_begins(); Song.play("Želva", "Olympic"); check("the song's place is found", until(lambda: Song.now()[0] == 3, 9000), props); os.makedirs(real("\\UH1"))
    picture = b"\xFF\xD8\xFF\xE0" + bytes((i * 7 + i // 251) & 255 for i in range(0x6000 - 4)); uc.mem_map(0x7F0000, 0x6000); uc.mem_write(0x7F0000, picture)      # behind it nothing: there the copy has to end
    Car.put(0xBF300, 0x12345678, 0x9ABCDEF0); Car.put(Song.STORE + 0x12C, 0xBF300, 0x44, 0x7F0000, 0x5123, 0x7F0001, 0x90000000); Car.put(0xC1ACC, 0x7E3234); uc.mem_map(0x7E0000, 0x8000); uc.mem_write(0x7E0000, bytes((i * 13 + i // 97) & 255 for i in range(0x8000)))
    before = list(Car.written); press(31, 0); check("a tap: it reads", props["dumpSaid"] == 1, props); check("and then it is there", until(lambda: props["dumpSaid"] == 3, 30000), props)
    to = real("\\UH1\\CarPlayV60-zaznam"); check("four files", sorted(os.listdir(to)) == ["dipo-4971fd1f.bin", "dipo-4971fd1f.txt", "obal-4971fd1f.bin", "sdilena-4971fd1f.bin"], os.listdir(to))
    t = open(os.path.join(to, "dipo-4971fd1f.txt"), encoding="latin-1").read()
    check("the text says where the store and the object are, and where the picture was found", "the store of songs at 209000, the object for shared memory at 20912c; picture found at 7f0000, 24576 bytes of it could be read" in t, t[:900])
    check("the object's words, and the first bytes of what each leads to", "  +12c: bf300 -> 78 56 34 12 f0 de bc 9a 00 00" in t and "  +130: 44\n" in t and "  +134: 7f0000 -> ff d8 ff e0 " in t and "  +138: 5123\n" in t and "  +13c: 7f0001\n" in t and "  +140: 90000000\n" in t, t[:1500])
    check("the picture, up to where memory ends", open(os.path.join(to, "obal-4971fd1f.bin"), "rb").read() == picture)
    check("the library's code around the function that the program calls", "its CAlloc at 7e3234, copied from 7e0000, 32768 of 32768 bytes" in t and open(os.path.join(to, "sdilena-4971fd1f.bin"), "rb").read() == bytes(uc.mem_read(0x7E0000, 0x8000)), t[:1500])
    b = open(os.path.join(to, "dipo-4971fd1f.bin"), "rb").read(); check("no name of a song is in the text or the program's copy", "Olympic" not in t and "elva" not in t and b"O\0l\0y\0m\0p\0i\0c" not in b)
    check("nothing was written into DiPO.exe for it", Car.written == before, Car.written[len(before):]); check("the song is named as before", Song.now() == (3, 1, 1, "Želva", "Olympic"), props)
    Car.put(Song.STORE + 0x134, 0x7F0000 + 0x6000); press(31, 0); check("once more, and now no word leads to a picture", until(lambda: props["dumpSaid"] == 3, 30000))
    t = open(os.path.join(to, "dipo-4971fd1f.txt"), encoding="latin-1").read(); check("said so: found at 0", "picture found at 0, 0 bytes" in t and "  +134: 7f6000\n" in t, t[:900])


def artdumpnone():
    """0.7.2: no song's place is known and the program has no address of that library: the text says so, and there are the two files of before"""
    Song.code_uses(); start(before=Song.begin); place(4); advance(900); os.makedirs(real("\\UH1")); press(31, 0); check("saved", until(lambda: props["dumpSaid"] == 3, 15000), props)
    to = real("\\UH1\\CarPlayV60-zaznam"); check("two files", sorted(os.listdir(to)) == ["dipo-4971fd1f.bin", "dipo-4971fd1f.txt"], os.listdir(to))
    t = open(os.path.join(to, "dipo-4971fd1f.txt"), encoding="latin-1").read(); check("and it says so", "no store of songs is known" in t and "its address at c1acc is none" in t, t)


def libdumpnone():
    """no map and no iPhone: the copy of DiPO.exe is saved as before, and the text says that the library is not known"""
    Song.code_uses(); start(before=Song.begin); place(4); advance(900); os.makedirs(real("\\UH1")); press(31, 0); check("saved", until(lambda: props["dumpSaid"] == 3, 15000), props)
    to = real("\\UH1\\CarPlayV60-zaznam"); check("two files", sorted(os.listdir(to)) == ["dipo-4971fd1f.bin", "dipo-4971fd1f.txt"], os.listdir(to))
    t = open(os.path.join(to, "dipo-4971fd1f.txt"), encoding="latin-1").read(); check("and it says so", "where it is is not known yet" in t and "no session of an iPhone now" in t, t)


def songdumpless():
    global free_mb
    kept = lambda: sorted(f for f in (os.listdir(real(HOME + "data\\kept")) if os.path.isdir(real(HOME + "data\\kept")) else []))
    free_mb = 40; start(); place(4); advance(900); press(31, 0); check("0.8.3: no stick, and the unit has little room: said, and nothing is kept", until(lambda: props["dumpSaid"] == 10, 15000) and not kept(), (props, kept()))
    free_mb = 2000; press(31, 0); check("0.8.3: no stick: the copy is kept in the unit", until(lambda: props["dumpSaid"] == 7, 15000), props)
    names = kept(); check("under the names it has on a stick", any(f.startswith("dipo-") and f.endswith(".bin") for f in names) and any(f.endswith(".txt") for f in names) and all(re.match(r"(dipo|dipoclient|obal|sdilena)-[0-9a-f]{8}\.(bin|txt)$", f) for f in names), names)
    whole = {f: open(real(HOME + "data\\kept\\" + f), "rb").read() for f in names}
    put(HOME + "data\\kept\\another", b"not ours")
    press(31, 0); check("a tap without a stick: said, and it stays", until(lambda: props["dumpSaid"] == 8, 15000) and kept() == sorted(names + ["another"]), (props, kept()))
    put("\\UH1\\CarPlayV60-zaznam", b"a file of that name"); press(31, 0); check("a stick that does not take it: said, and it stays", until(lambda: props["dumpSaid"] == 9, 15000) and kept() == sorted(names + ["another"]), (props, kept()))
    os.remove(real("\\UH1\\CarPlayV60-zaznam")); press(31, 0); check("a stick that takes it: done", until(lambda: props["dumpSaid"] == 3, 15000), props)
    check("every file is there, byte for byte", all(os.path.exists(real("\\UH1\\CarPlayV60-zaznam\\" + f)) and open(real("\\UH1\\CarPlayV60-zaznam\\" + f), "rb").read() == whole[f] for f in names), os.listdir(real("\\UH1\\CarPlayV60-zaznam")))
    check("and only then, and only ours, deleted in the unit", kept() == ["another"], kept())
    check("the log says each step", all(w in the_log() for w in ("kept in the unit, for a stick later", "no stick was found, it stays in the unit", "the stick does not take it, it stays in the unit", "on the stick, and deleted in the unit", "the unit has 40 MB free")), [l for l in the_log().splitlines() if "[song]" in l][-8:])


def wheel_key(code, down=True, repeat=False):
    """a key comes to the window, as the unit's Qt gives it; what the app answers: 1 would keep it from the unit"""
    w32(SCRATCH + 192, 6 if down else 7, code, int(repeat)); return call(u32(u32(filters[0]) + 20), filters[0], 0x7000F000, SCRATCH + 192) & 255


def wheel():
    start(); place(4); advance(900); check("the app listens to the keys of its window", len(filters) == 1 and now_is("keyOn", "keyLearnt") == (0, 0), (filters, props))
    kept = [wheel_key(0x01000083), wheel_key(0x01000083, down=False)]; advance(300); check("a button: noted, shown, and left to the unit", kept == [0, 0] and now_is("keyCode", "keyCount") == (0x01000083, 1) and "[key] 1000083 down" in the_log() and "[key] 1000083 up" in the_log(), (kept, props))
    check("it does nothing else", "keyTaps" not in props)
    wheel_key(0x01000083, repeat=True); check("held down: counted once", props["keyCount"] == 1)
    press(33, 1); check("one is to be chosen", props["keyLearning"] == 1); kept = wheel_key(0x01000082); check("the next one is it, and is left to the unit too", kept == 0 and now_is("keyLearning", "keyLearnt") == (0, 0x01000082), props)
    wheel_key(0x01000082, down=False); wheel_key(0x01000082); check("its switch is off: it changes nothing", "keyTaps" not in props)
    press(32, 1); check("on: remembered", props["keyOn"] == 1 and os.path.exists(real(HOME + "data\\set-key")))
    kept = [wheel_key(0x01000082), wheel_key(0x01000082, down=False)]; check("pressed: the page is told once, and the unit gets it all the same", kept == [0, 0] and props["keyTaps"] == 1, (kept, props))
    wheel_key(0x01000083); check("another one: not", props["keyTaps"] == 1 and props["keyCode"] == 0x01000083)
    for i in range(300): wheel_key(0x20 + i % 7)
    advance(500); check("many keys: the log takes two hundred", len(re.findall(r"\[key\] \w+ (?:down|up)", the_log())) == 200, the_log().count("[key] "))
    check("the choice outlasts the app", [open(real(HOME + "data\\key-%d" % i), "rb").read()[0] for i in range(4)] == [0x82, 0, 0, 1])
    Car.connect(); advance(1200); live(); wheel_key(0x01000082); check("with CarPlay on the screen too", props["keyTaps"] == 2 and props["live"] == 2)


def manifest_line(): t = open(real(HOME + "app\\ManifestFile.ini"), "rb").read().decode("utf-16"); return re.search(r'^(.)erviceProcessName1 = "CarPlayV60Start.exe"$', t, re.M).group(1)
def start_marks(): return sorted(f for f in os.listdir(real(HOME + "data")) if f.startswith("start"))


def wheelless():
    """V60 0.6: the unit's Qt lacks a function that the wheel's keys need. The app starts, and only they are off"""
    Vehicle.missing = "QKeyEvent"; connected(); live(); advance(500)
    check("the app runs and CarPlay is shown", props["live"] == 2, props)
    check("the page is told that there are no keys, and no filter is put on the window", props["lateKeys"] == 0 and props["lateWords"] == 1 and not filters, (props, filters))
    check("said in the log, each by its name", the_log().count("what needs it stays off") == 2 and "key@QKeyEvent" in the_log() and "isAutoRepeat" in the_log(), the_log()[-600:])


def songwordless():
    """V60 0.6: the unit's Qt lacks the function that brings words to the page. The line on the driver display is there all the same"""
    Vehicle.missing = "0QVariant@@QAA@ABVQString"; Song.way = 6; Song.code_uses()
    map_on(60, pictures=100); advance(1200); live(); check("the map is on the driver display", until(lambda: props["dim"] == 5, 3000) and Dim.on_ours(), props)
    until(lambda: Dim.given == 100, 9000); advance(400); Song.begin(); plain = strip_dots()
    press(30, 1); Song.play("Želva", "Olympic"); check("the song is found", until(lambda: props["songIs"] == 1, 9000), props); advance(1500)
    check("the page has no words of it, and knows why", props.get("songTitle", "") == "" and props["lateWords"] == 0 and props["lateKeys"] == 1, props)
    check("the line is drawn over the map", strip_dots() != plain)


def bootswitch():
    before = open(os.path.join(PKG, "ManifestFile.ini"), "rb").read()
    start(); place(4); advance(900); check("as installed: off, the line sleeps, nothing was started", props.get("boot", 0) == 0 and manifest_line() == ";" and not Boot.probes and not start_marks(), (props, start_marks()))
    check("the app says that it is open", "event CarPlayV60IsOpen" in files.values())
    press(34, 1); check("turned on", until(lambda: props.get("boot") == 1, 5000), props)
    check("the small program was tried first, with the word that keeps it from doing anything", Boot.probes == [(HOME + "app\\CarPlayV60Start.exe", "probe")], Boot.probes)
    after = open(real(HOME + "app\\ManifestFile.ini"), "rb").read(); diff = [i for i in range(len(before)) if before[i] != after[i]]
    check("one letter of the app's own manifest is another, and nothing else", manifest_line() == "S" and len(after) == len(before) and len(diff) == 1 and after[diff[0]:diff[0] + 2] == b"S\0", diff)
    check("and it is noted", start_marks() == ["start"], start_marks())
    press(34, 0); check("turned off: all as it was", until(lambda: props.get("boot") == 0, 5000) and open(real(HOME + "app\\ManifestFile.ini"), "rb").read() == before and not start_marks(), (props, start_marks()))
    press(34, 1); press(34, 0); press(34, 1); check("tapped quickly: the last one counts", until(lambda: props.get("boot") == 1, 8000) and manifest_line() == "S", props); advance(2000); check("and stays", props["boot"] == 1 and manifest_line() == "S")


def bootnot():
    start(); place(4); advance(900)
    Boot.code = 42; press(34, 1); check("the unit lacks what the small program needs: it stays off, said", until(lambda: props.get("boot") == -2, 5000) and manifest_line() == ";" and not start_marks(), (props, start_marks()))
    Boot.code, Boot.loads = 43, False; press(34, 1); advance(300); check("it does not load here: the same", until(lambda: props.get("boot") == -2, 5000) and manifest_line() == ";" and not start_marks(), props)
    Boot.loads, Boot.hangs = True, True; press(34, 1); check("meanwhile it says that it is trying", until(lambda: props.get("boot") == 3, 2000), props); check("it does not end: the same", until(lambda: props.get("boot") == -2, 12000) and manifest_line() == ";" and not start_marks(), props)
    Boot.hangs = False; Boot.code = 7; press(34, 1); advance(300); check("it ends in a way that is not known: the same", until(lambda: props.get("boot") == -2, 5000) and manifest_line() == ";", props)
    Boot.code = 43; press(34, 1); check("and when all is well it goes on", until(lambda: props.get("boot") == 1, 5000) and manifest_line() == "S", props)


def bootbad():
    """the unit has started the small program three times, and the app was never seen to open beside it"""
    def before(): put(HOME + "data\\start", b"1"); put(HOME + "data\\start-try", b"111")
    start(before=before); place(4); advance(1500); check("the app turns it off by itself, and says so", props.get("boot") == 2 and manifest_line() == ";" and not start_marks(), (props, start_marks()))


def boothidden(wanted=True):
    """V60 0.8.2: after a cold start the unit starts the app by itself, a minute after it was switched on, as a tile that is not to be seen (state 2), and the iPhone comes half a minute later
    (seen in one car). Such an app is not open: the small program has to ask the unit for it. Up to 0.8.1 it said that it was open, and nothing was ever asked for"""
    def before():
        global layout
        layout = (0, 0, 0, 0, 0, 0, 2)
        if wanted: put(HOME + "data\\start", b"1")
    start(before=before); advance(8000)
    check("not to be seen: the app does not say that it is open", "event CarPlayV60IsOpen" not in files.values(), [f for f in files.values() if str(f).startswith("event")])
    check("the line sleeps as the small program has left it, and nothing is noted", manifest_line() == ";" and start_marks() == (["start"] if wanted else []), (manifest_line(), start_marks()))
    place(3); advance(1500)
    check("on the home screen: now it says that it is open", "event CarPlayV60IsOpen" in files.values())
    check("and the unit may start the small program again" if wanted else "and the line stays asleep, as nobody wants it", manifest_line() == ("S" if wanted else ";") and props.get("boot", 0) == (1 if wanted else 0), (manifest_line(), props.get("boot")))
    place(2); advance(1500); check("a tile that is put away afterwards is still an app that was opened: the driver has left it", "event CarPlayV60IsOpen" in files.values())


def boothiddenoff():
    """the same with the switch off"""
    boothidden(wanted=False)


def start_log(): p = real(HOME + "data\\out\\start.log"); return open(p, encoding="latin-1").read() if os.path.exists(p) else ""
def line_is(letter): p = real(HOME + "app\\ManifestFile.ini"); t = open(p, "rb").read().decode("utf-16"); open(p, "wb").write(re.sub(r'^.(erviceProcessName1 = )', letter + r"\1", t, flags=re.M).encode("utf-16"))


def starter(up=20, arguments="", notes={"start": b"1"}, line="S", before=lambda: None):
    """the unit starts the small program, so many seconds after it was switched on"""
    global now, gui
    now = up * 1000.0
    for name, data in notes.items(): put(HOME + "data\\" + name, data)
    os.makedirs(real(HOME + "data"), exist_ok=True); line_is(line); Car.begin(); before()
    cmd = alloc(256); wput(cmd, arguments)
    gui = Thread(base + entry, (1, 0, cmd), "first thread")
    return run(gui)
def at(second): advance(second * 1000.0 - now)
def untouched(): return not Car.written                # files: each write is looked at as it is made, see MAY_WRITE


def starterprobe():
    """the app asks whether the program loads in this unit: it says so and does nothing else"""
    before = open(os.path.join(PKG, "ManifestFile.ini"), "rb").read()
    check("it ends by itself", starter(400, "probe", notes={}, line=";") == "TerminateProcess" and Starter.code == 43, Starter.code)
    check("and has said so", "asked by the app whether it loads: yes; the unit's libraries: all there" in start_log(), start_log())
    advance(120000); check("nothing else: no word to the unit, no mark, the manifest as it was", not Starter.reported and not Starter.asked and not start_marks() and open(real(HOME + "app\\ManifestFile.ini"), "rb").read() == before, (Starter.reported, Starter.asked, start_marks()))
    check("nothing is written into DiPO.exe, nor read of it", not Car.written and not Car.read_at, Car.read_at[:3])


def starterprobeless():
    """a unit whose library lacks the function that opens an app"""
    Vehicle.missing = "RequestActivateQtApplication"
    check("it says that it loads, and that the unit lacks something", starter(400, "probe", notes={}, line=";") == "TerminateProcess" and Starter.code == 42 and "NOT as expected" in start_log(), (Starter.code, start_log()))


def starteroff():
    """started by the unit though nobody wants it (the mark is gone, the line is awake)"""
    check("it reports to the unit, which waits for that", starter(notes={}) == "exec" and Starter.reported and Starter.reported[0] < 20500, Starter.reported)
    check("the line is put to sleep", manifest_line() == ";" and "it is not wanted" in start_log(), start_log())
    at(300); check("and it does nothing", not Starter.asked and not start_marks() and not Car.read_at, (Starter.asked, start_marks()))


def starterfirst():
    """the first start by the unit after the switch was turned on"""
    Starter.comes = 9000
    check("it reports to the unit", starter() == "exec" and Starter.reported is not None)
    check("first of all the line sleeps again, and the start is counted", manifest_line() == ";" and start_marks() == ["start", "start-try"] and os.path.getsize(real(HOME + "data\\start-try")) == 1, start_marks())
    at(74); check("nothing before the home screen is up", not Starter.asked)
    at(78); check("then the unit is asked for this app, once", [(t, f) for _, t, f in Starter.asked] == [("0x0000009c", 0)] and 75000 <= Starter.asked[0][0] <= 77000, Starter.asked)
    at(95); check("the app has opened beside it: from now on the unit may start it, and the start was a good one", manifest_line() == "S" and start_marks() == ["start", "start-ok"], (manifest_line(), start_marks(), start_log()))
    at(400); check("it is asked for once only, also if the app is closed later", len(Starter.asked) == 1 and (owned.clear() or True)); at(700); check("closed by hand: it stays closed", len(Starter.asked) == 1)
    check("only the camera's place is read of DiPO.exe, besides the program itself for its checksum", {a for a, n in Car.read_at if not 0x1E000 <= a < 0x38000} == {0xC2ADC}, sorted({a for a, n in Car.read_at})[:5])
    check("nothing is written into DiPO.exe, and no file but its own", untouched(), Car.written)
    check("each second costs little", work["calls"] < 40000, work["calls"])


def starterdead():
    """the unit is asked, and the app does not open"""
    starter(); at(140); check("asked twice, 25 s apart, and then no more", len(Starter.asked) == 2 and 25000 <= Starter.asked[1][0] - Starter.asked[0][0] <= 27000, Starter.asked)
    at(700); check("it gives up", len(Starter.asked) == 2 and "the app does not open" in start_log())
    check("the line stays asleep, and the start stays counted as a bad one", manifest_line() == ";" and start_marks() == ["start", "start-try"], start_marks())


def starterbad():
    """two starts in a row were bad ones"""
    starter(notes={"start": b"1", "start-try": b"11"}); at(200)
    check("it turns itself off: no mark, the line asleep, nothing asked", not start_marks() and manifest_line() == ";" and not Starter.asked and "did not go well: it goes off" in start_log(), (start_marks(), start_log()))


def starterbadwell():
    """two bad starts of one that has worked in this car: a drive of a minute counts as one, too"""
    Starter.comes = 5000
    starter(notes={"start": b"1", "start-ok": b"1", "start-try": b"11"}); check("the line stays awake", manifest_line() == "S")
    at(100); check("it goes on, and a good start wipes the count", len(Starter.asked) == 1 and start_marks() == ["start", "start-ok"], (Starter.asked, start_marks()))


def starterbadfour():
    """four of them"""
    starter(notes={"start": b"1", "start-ok": b"1", "start-try": b"1111"}); at(200)
    check("off", not start_marks() and manifest_line() == ";" and not Starter.asked, start_marks())


def starterstick():
    """a USB stick with a file CarPlayV60-off"""
    starter(before=lambda: put("\\UH1\\CarPlayV60-off.txt", b"")); at(200)
    check("it turns itself off and asks for nothing", not start_marks() and manifest_line() == ";" and not Starter.asked and "the USB stick says no" in start_log(), (start_marks(), start_log()))
    check("the stick is untouched", os.listdir(real("\\UH1")) == ["CarPlayV60-off.txt"])


def startersticklate():
    """the stick is put in after the unit has started"""
    starter(); at(40); os.makedirs(real("\\UH2\\CarPlayV60-off")); at(200)
    check("off as well", not start_marks() and manifest_line() == ";" and not Starter.asked, (start_marks(), Starter.asked))


def startercamera():
    """the car reverses while the unit starts"""
    Starter.comes = 5000
    starter(); Car.put(Car.STATUS, 0); at(120); check("the app is not opened over the camera", not Starter.asked and "the camera or a call has the screen" in start_log(), Starter.asked)
    Car.put(Car.STATUS, 2); at(123); check("nor at once when it is over", not Starter.asked)
    at(127); check("four seconds later it is", len(Starter.asked) == 1 and 124000 <= Starter.asked[0][0] <= 126000, Starter.asked)


def startercall():
    """a call"""
    starter(); Car.put(Car.STATUS, 1); at(700); check("never over a call: after ten minutes the app is left closed", not Starter.asked and "the app is left closed" in start_log(), start_log())
    Car.put(Car.STATUS, 2); at(800); check("for good", not Starter.asked)


def starternodipo():
    """the car's CarPlay program is not there yet, so what is on the screen cannot be told"""
    Starter.comes = 5000
    running.remove("DiPO.exe"); starter(); at(100); check("the app is not opened meanwhile", not Starter.asked and "cannot be told yet" in start_log(), start_log())
    running.insert(2, "DiPO.exe"); at(140); check("it is, once that program is there and neither camera nor call", len(Starter.asked) == 1, Starter.asked)


def starterother():
    """another DiPO.exe than this car's (run as starterother_new)"""
    starter(); at(300); check("the app is not opened by itself: what is on the screen cannot be told", not Starter.asked and "the app is left closed" in start_log(), start_log())
    check("nothing but the program's own code was read of it", all(0x1E000 <= a < 0x38000 for a, n in Car.read_at), Car.read_at[:3])


def starterhand():
    """the unit starts the program later, because somebody opens the app"""
    starter(up=400); at(430); check("it asks for nothing", not Starter.asked and "is opened by hand" in start_log())
    owned.append("CarPlayV60IsOpen"); at(460); check("the app opens beside it: that is a good start", manifest_line() == "S" and start_marks() == ["start", "start-ok"], start_marks())


def starteropen():
    """the app is open already"""
    owned.append("CarPlayV60IsOpen"); starter(); at(200); check("it asks for nothing, and counts no bad start", not Starter.asked and start_marks() == ["start"], (Starter.asked, start_marks()))


def starterhidden():
    """V60 0.8.2: the times seen in one car. The unit starts the app as a tile that is not to be seen in second 61: that does not say that it is open (boothidden), so it is asked for.
    It is seen from second 80 on, the iPhone comes in second 95 and the unit ends the app: it is not asked for again"""
    starter(); at(74); check("nothing before the home screen is up", not Starter.asked)
    at(78); check("the unit is asked for the app, once", [(t, f) for _, t, f in Starter.asked] == [("0x0000009c", 0)], Starter.asked)
    owned.append("CarPlayV60IsOpen"); at(94); check("it is seen: a good start", manifest_line() == "S" and start_marks() == ["start", "start-ok"], (manifest_line(), start_marks()))
    owned.clear(); at(700); check("the unit ends the app when the iPhone takes the screen, or the driver closes it: it stays closed", len(Starter.asked) == 1, Starter.asked)


def starterupdate():
    """Homebrew has an update of the app, which the unit cannot unpack while a program of the app runs"""
    zip_ = "\\HDD3\\homebrew\\Store\\qta\\0x0000009C.zip"
    Starter.comes = 5000
    starter(before=lambda: put(zip_, b"old")); at(150); check("one that lay there before is none", Vehicle.ended is None and len(Starter.asked) == 1, Vehicle.ended)
    put(zip_, b"a new one"); os.utime(real(zip_), (2000000000, 2000000000)); at(153); check("a new one: the program ends itself and makes room", Vehicle.ended is not None and "makes room" in start_log(), start_log())


def of_the_screen():
    s = Dim.told["displays"][-1]; a = s["viewAreas"][0]["safeArea"]
    return s["widthPixels"], s["heightPixels"], s["widthPhysical"], s["heightPhysical"], a["originXPixels"], a["originYPixels"], a["widthPixels"], a["heightPixels"]
NEAR, FAR, SAID = (640, 384, 115, 69, 96, 16, 448, 352), (960, 576, 172, 104, 144, 24, 672, 528), (640, 384, 172, 103, 96, 16, 448, 352)
def anew(): Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(pictures=100); Car.connect(); advance(1200)


def mapfar():
    """V60 0.6: more around the car, by a larger picture made to fit (from the wishes thread's prototype), or by the millimetres alone"""
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000)
    check("as installed: the display as it is", of_the_screen() == NEAR and props.get("dimFar", 0) == 0, of_the_screen()); url = Dim.told["displays"][-1]["initialURL"]
    press(35, 1); advance(600); check("the larger picture chosen: remembered, and the page says that the iPhone has to connect anew", now_is("dimFar", "dim") == (1, 2) and os.path.exists(real(HOME + "data\\map-far")) and not os.path.exists(real(HOME + "data\\map-far-2")), props)
    check("the map that is shown goes on meanwhile", Dim.on_ours())
    anew(); check("the next connection hears of the larger display, and nothing else is other", of_the_screen() == FAR and Dim.told["displays"][-1]["initialURL"] == url, of_the_screen())
    check("0.6.1: and that it is to send 15 a second, as its decoder did not keep up with 30 in the car", Dim.told["displays"][-1]["maxFPS"] == 15, Dim.told["displays"][-1]["maxFPS"])
    check("the map is there", until(lambda: props["dim"] == 5, 6000) and Dim.on_ours(), props)
    until(lambda: Dim.given >= 100, 9000); advance(600); d = look_at(99); check("it fills the same place, the whole of it, as ffmpeg has the small one", d < 6, d)
    edges = Dim.screen(Dim.shown()); check("above and below it is black", not any(edges[i] for i in range(0, 640 * 40 * 4, 4)) and not any(edges[i] for i in range(640 * 424 * 4, len(edges), 4)))
    check("the car's own pictures were not drawn in", all(Dim.screen(a) == b"\x77" * (640 * 480 * 4) for a in Dim.CAR))
    advance(11000); check("the middle screen has its 60 a second", re.search(r"\[speed\] a second: (59|60) came, (59|60) decoded, (59|60) drawn", the_log()), the_log()[-900:])
    press(35, 2); advance(600); check("the millimetres alone chosen", now_is("dimFar", "dim") == (2, 2) and os.path.exists(real(HOME + "data\\map-far-2")) and not os.path.exists(real(HOME + "data\\map-far")), props)
    anew(); check("the same dots, said to be a display half as large again", of_the_screen() == SAID and Dim.told["displays"][-1]["initialURL"] == url, of_the_screen())
    check("at the rate that was chosen", Dim.told["displays"][-1]["maxFPS"] == 60, Dim.told["displays"][-1]["maxFPS"])
    check("and the map comes", until(lambda: props["dim"] == 5, 6000), props)
    until(lambda: Dim.given >= 100, 9000); advance(600); check("dot for dot", look_at(99) < 4, look_at(99))
    press(35, 0); advance(600); check("taken back: it waits for the next connection", now_is("dimFar", "dim") == (0, 2) and not os.path.exists(real(HOME + "data\\map-far")) and not os.path.exists(real(HOME + "data\\map-far-2")), props)
    anew(); check("and then all is as it was", of_the_screen() == NEAR and Dim.told["displays"][-1]["maxFPS"] == 60 and until(lambda: props["dim"] == 5, 6000), of_the_screen())
    until(lambda: Dim.given >= 100, 9000); advance(600); check("with the small picture, dot for dot", look_at(99) < 4, look_at(99))
    press(35, 7); advance(300); check("a number that is none: the last that there is", props["dimFar"] == 2)
    press(35, 0); advance(300); press(4, 0); advance(500); check("the map off: the driver display is the car's again", Dim.untouched() and Dim.pieces == 0, props)
    check("the code that was put there never left its own memory and the library's", not Dim.strayed, Dim.strayed[:5])


def songstripfar():
    """0.6.1: the line under the map with the larger picture. 0.7.2: 960 x 576 is made 640 x 384 as ever, and 20 rows are cut at its top and its bottom"""
    Song.way = 6; Song.code_uses(); map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); press(35, 1); advance(400); anew()
    check("the larger picture is there", of_the_screen() == FAR and until(lambda: props["dim"] == 5 and Dim.on_ours(), 6000), props); until(lambda: Dim.given >= 100, 9000); advance(600); check("in the full size", look_at(99) < 6, look_at(99))
    Song.begin(); press(30, 1); Song.play("Želva", "Olympic"); check("the song is found", until(lambda: props["songIs"] == 1, 9000), props); advance(1500)
    small = Dim.screen(Dim.shown()); dot = lambda x, y: tuple(small[4 * (y * 640 + x):4 * (y * 640 + x) + 3])
    check("V60 0.7.2: the map in its whole width above the line; black beside the line and under it", any(dot(x, y) != (0, 0, 0) for y in range(40, 384, 5) for x in (0, 20, 620, 639)) and all(dot(x, y) == (0, 0, 0) for y in range(384, 424, 3) for x in (0, 20, 39, 95, 544, 600, 620, 639)) and all(dot(x, y) == (0, 0, 0) for x in range(0, 640, 3) for y in (418, 420, 423)))
    check("the map reaches its edges", any(dot(x, 40) != (0, 0, 0) for x in range(640)) and any(dot(x, 383) != (0, 0, 0) for x in range(640)) and any(dot(0, y) != (0, 0, 0) for y in range(40, 384)) and any(dot(639, y) != (0, 0, 0) for y in range(40, 384)))
    def light(x0, y0): b = [dot(x0 + i, 40 + y0 - 20 + j) for j in range(0, 32, 4) for i in range(0, 40, 4)]; return sum((29 * p[0] + 150 * p[1] + 77 * p[2]) / 256 for p in b) / len(b)
    want = [int(v) for v in open(os.path.join(ROOT, "tests", "data", "map.txt")).read().splitlines()[99].split()]; d = max(abs(a - b) for a, b in zip([light(x, r) for r in range(32, 352, 32) for x in range(0, 640, 40)], want[16:16 * 11]))
    check("and is the same picture in the same size, without 20 rows at its top and at its bottom, as ffmpeg has it", d < 8, d)
    check("the line is under it", any(dot(x, y) != (0, 0, 0) for y in range(384, 418) for x in range(96, 544)))
    press(30, 0); advance(1500); check("turned off: the full size again", look_at(99) < 6, look_at(99))
    check("the code that was put there never left its own memory and the library's", not Dim.strayed, Dim.strayed[:5])


def mapshows():
    """V60 0.6, after ps-1985's core: what the map comes with. The iPhone hears of it when it connects, in the first address and in the one it is asked with"""
    AREA = (96, 16, 448, 352)
    URLS = {0: "maps:/car/instrumentcluster?showETA=yes&maneuverLayout=topAligned", 1: "maps:/car/instrumentcluster/map?showETA=yes&maneuverLayout=topAligned", 2: "maps:/car/instrumentcluster/map?showETA=no&maneuverLayout=topAligned"}
    def kept(): return sorted(f for f in os.listdir(real(HOME + "data")) if f in ("dim-eta", "dim-plain"))
    def hears(what, name):
        s = Dim.told["displays"][-1]; a = s["viewAreas"][0]["safeArea"]
        check(name + ": the first address", s["initialURL"] == URLS[what], s["initialURL"])
        check(name + ": the area is the one it has had", (a["originXPixels"], a["originYPixels"], a["widthPixels"], a["heightPixels"]) == AREA and (s["widthPhysical"], s["heightPhysical"]) == (115, 69), s)
        check(name + ": the map is there, asked for with the same address", until(lambda: props["dim"] == 5, 6000) and [c["params"]["url"] for c in Dim.commands if c["type"] == "showUI"][-1:] == [URLS[what]], (props, Dim.commands))
    def anew(): Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(); Car.connect(); advance(1200)
    map_on(60); advance(1200); live(); hears(0, "nothing chosen, the next turn as ever"); check("and nothing is kept of that", props["dimShows"] == 0 and not kept(), (props, kept()))
    n = len(Dim.commands)
    for what, mark in ((1, ["dim-eta"]), (2, ["dim-plain"]), (0, [])):
        press(36, what); advance(400); check("%d is chosen: the page knows, it is kept, and the iPhone has to be connected again" % what, now_is("dimShows", "dim") == (what, 2) and kept() == mark, (props, kept()))
        check("the iPhone that is there is told nothing", len(Dim.commands) == n, Dim.commands); anew(); hears(what, "after that, %d" % what); n = len(Dim.commands)
    press(36, 1); press(36, 0); advance(400); check("chosen and taken back: all is as it was", now_is("dimShows", "dim") == (0, 5), props)
    press(36, 9); advance(400); check("what there is not is what it has been", now_is("dimShows", "dim") == (0, 5) and not kept(), props)
    press(4, 0); advance(400); press(36, 2); advance(400); check("while the map is off it is only kept", now_is("dimShows", "dim") == (2, 0) and kept() == ["dim-plain"] and Dim.untouched(), props)
    check("the code that was put there never left its own memory and the library's", not Dim.strayed, Dim.strayed[:5])


def mapshowslater():
    """V60 0.6, after the review's N1: what is chosen during a connection does not reach the iPhone that is there, not even when it is told once more to show the map after the camera"""
    OLD_URL, NEW_URL = "maps:/car/instrumentcluster?showETA=yes&maneuverLayout=topAligned", "maps:/car/instrumentcluster/map?showETA=no&maneuverLayout=topAligned"
    map_on(60, pictures=20000); advance(1500); live(); until(lambda: props["dim"] == 5, 3000); advance(3000); urls = lambda: [c["params"]["url"] for c in Dim.commands if c["type"] == "showUI"]; n = len(urls())
    press(36, 2); press(35, 1); advance(600); check("chosen: the page says that the iPhone has to connect anew", now_is("dimShows", "dimFar", "dim") == (2, 1, 2), props)
    Car.menu(0); advance(1000); Dim.given = 1 << 20; advance(1000); Car.menu(3); advance(5500)
    check("it is told once more to show the map, with the address that it has had", len(urls()) == n + 1 and urls()[-1] == OLD_URL, urls())
    Dim.alive = False; Car.unplug(); advance(1000); Dim.server(); advance(200); Dim.connect(pictures=100); Car.connect(); advance(1200); s = Dim.told["displays"][-1]
    check("the next connection hears of both", s["initialURL"] == NEW_URL and s["widthPixels"] == 960, s); check("and the map comes, asked for with the new address", until(lambda: props["dim"] == 5, 6000) and urls()[-1] == NEW_URL, (props, urls()))


def mapshown():
    put(HOME + "data\\dim-60"); put(HOME + "data\\dim-eta"); Dim.begin(); start(); place(4); advance(300); Dim.server(); advance(500)
    check("what was chosen is remembered from the last start", now_is("dim", "dimRate", "dimShows") == (1, 60, 1), props)
    Dim.connect(); Car.connect(); s = Dim.told["displays"][-1]
    check("and the first iPhone hears of it", s["initialURL"] == "maps:/car/instrumentcluster/map?showETA=yes&maneuverLayout=topAligned", s)


def mapfarkept():
    """chosen before the app was started"""
    Dim.begin(); put(HOME + "data\\map-far"); put(HOME + "data\\dim-60"); start(); place(4); advance(300); Dim.server(); advance(800)
    check("it is remembered", now_is("dim", "dimFar", "dimRate") == (1, 1, 60), props)
    Dim.connect(); Car.connect(); advance(1500); check("and the first iPhone is told so", of_the_screen() == FAR, of_the_screen())


def mapfarthrough():
    """an iPhone that sends the small picture all the same"""
    map_on(60); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); press(35, 1); advance(400); Dim.stubborn = True; anew()
    check("told of the larger display", of_the_screen() == FAR, of_the_screen())
    check("the small picture it sends is shown", until(lambda: props["dim"] == 5, 6000) and Dim.on_ours(), props)
    until(lambda: Dim.given >= 100, 9000); advance(600); check("dot for dot, as it came", look_at(99) < 4, look_at(99))


def mapfar30():
    """an IHU 3.0 has no time for the larger picture: there it stays as it is"""
    map_on(30); advance(1200); live(); until(lambda: props["dim"] == 5, 3000); press(35, 1); advance(400); anew()
    check("told of the display as it is", of_the_screen() == NEAR, of_the_screen())
    check("and the map comes", until(lambda: props["dim"] == 5, 6000), props)


def sizekept():
    """V60 0.6.1, if chosen: when the app ends, iPhones that come later are still told the large size, so one that is connected while the app is closed is shown in full when it is opened"""
    put(HOME + "data\\set-size", b"\1"); connected(); live(); check("the page is told that it is chosen", props.get("keepSize") == 1, props)
    end_it(); advance(13000); check("the app has ended: the settings, which scale touches, are the unit's again; what the next iPhone is told stays", "exit 0" in the_log() and picture_size() == Car.UNIT and told() == Car.OURS[:4] and "is still told 748x856" in the_log(), (picture_size(), told(), the_log()[-400:]))
    Car.unplug(); advance(1500); Car.connect(); advance(1500); check("an iPhone that comes now gets the large size", Car.size == (748, 856), Car.size)


def sizekeptnext():
    """V60 0.6.1: the app is opened, and an iPhone is there that was told the large size while the app was closed (sizekept): it is shown in full, without connecting anew"""
    def before(): Car.connect(); struct.pack_into("<4I", Car.mem, Car.TOLD + 0x18, *Car.OURS[:4]); Car.unplug(); Car.connect()
    put(HOME + "data\\set-size", b"\1"); start(before=before); check("it has the large size from the start", Car.size == (748, 856), Car.size); place(4); advance(900); n = len(Car.lib)
    press(2, 1); check("shown in full", until(lambda: now_is("live", "pictureHeight") == (2, 856), 6000) and picture_size() == Car.OURS and len(Car.lib) == n, (props, picture_size(), Car.lib))
    press(38, 0); advance(300); check("turned off: said", props.get("keepSize") == 0, props); end_it(); advance(13000); check("then the end is as ever: the next iPhone is told the unit's size", "exit 0" in the_log() and picture_size() == Car.UNIT and told() == Car.UNIT[:4], (picture_size(), told()))


def sizekept30():
    """V60 0.6.1: on an IHU 3.0 that choice changes nothing"""
    put(HOME + "data\\set-size", b"\1"); connected(); end_it(); advance(13000); check("the end is as ever", "exit 0" in the_log() and "is still told" not in the_log() and told() == Car.UNIT[:4], (told(), the_log()[-300:]))


MEANT = {"shareoffnone": ["no memory for picture 2"], **{s: ["[video]"] for s in ("mapchipbad", "mapchipbuffers", "mapchipstops", "mapchipfarbad")}, "mapchipfarslow": ["too much for this unit"], **{s: ["[video]", "overtaken by the writer", "once more: "] for s in ("badhandle", "badstate", "badidle", "badbuffers")},
         "mapfusedipo": ["DiPO.exe has ended"], "mapshowslater": ["told once more to show the map"], "wheelless": ["what needs it stays off"], "songwordless": ["what needs it stays off"], "songnocode": ["the code does not use that place"], "songwrong": ["does not lead to a song's manager any more", "DiPO.exe has ended", "DiPO.exe cannot be read"],      # V60 0.6: the errors that a story is about, and no others
         "starterdead": ["the app does not open"], "starterbad": ["did not go well: it goes off"], "starterbadfour": ["did not go well: it goes off"], "starterprobeless": ["the unit's libraries lack a function"],
         "dialfacebad": ["[dial] no ", "cannot be used"], "bootnot": ["the small program does not load in this unit"], "bootbad": ["and it did not go well: that goes off"]}
print("----", CASE)
globals()[STORY]()
broken = [hex(a) for a, n in sizes.items() if bytes(uc.mem_read(a + n, 16)) != b"\xA5" * 16]
check("no write behind a block of memory", not broken, broken)
errors = [x for x in the_log().splitlines() if "ERROR" in x or " there is no " in x]
if VERBOSE: print(the_log())
check("no errors in the log but those expected", STORY in ("songdumpless", "unaskedbusy", "unaskedmore", "mapsession", "ringhalf", "ringhalflater", "dialoff", "dialhold", "mapfarslow", "mapfarslowkept", "maphold", "mapstep", "mapbusy", "ringlater", "crash", "owncarcrash", "mapcamera", "mapsilent", "mapcamerakey", "carleft", "carhang", "carhanglater", "carhangdll", "carhangphone", "adapteralways", "drawncut", "drawnturn", "drawnpile", "drawnfails", "mapslow", "mapwrong", "mapdeaf", "mapother", "mapdown", "maptries", "mapdriver", "sharedown", "sharetwice", "directstart", "broken", "silent", "busy", "lastcall", "secondchance", "nothing", "gone", "stale", "other", "wrongplaces", "pinchother", "closed", "refused", "race", "race2", "toolate", "slow", "strange", "nolist", "notjoined", "nokey", "camerafirst", "covered", "notmade", "reverse_late", "rejoinpending", "rejoinsilent", "rejoinmutekept", "rejoinendjam", "rejoinlost", "rejointired", "rejoinmend", "rejoinmend2", "reverse_jam", "rejoinjam", "beginjam", "beginlost", "crossed") or CASE == "map_new" or not [e for e in errors if not any(w in e for w in MEANT.get(STORY, ()))], errors)
sys.exit(1 if fails else 0)
