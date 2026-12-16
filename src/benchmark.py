"""Windows process peak working set and wall time for the complete local run."""
import ctypes
from ctypes import wintypes
from time import monotonic
from . import run_linkage, research, diagnostics


class Memory(ctypes.Structure):
    _fields_=[('cb',wintypes.DWORD),('faults',wintypes.DWORD),('peak',ctypes.c_size_t),
              ('other',ctypes.c_size_t*7)]


if __name__=='__main__':
    start=monotonic()
    run_linkage.run()
    research.run()
    diagnostics.run()
    mem=Memory()
    mem.cb=ctypes.sizeof(mem)
    if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(mem),mem.cb):
        raise ctypes.WinError()
    print('seconds, peak MiB',monotonic()-start,mem.peak/2**20)
