import ctypes
import ctypes.wintypes as wintypes
import os
import sys
import winreg
import glob

kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)

if sys.platform == "win32":
    wevtapi = ctypes.WinDLL('wevtapi', use_last_error=True)
    wevtapi.EvtOpenChannelEnum.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    wevtapi.EvtOpenChannelEnum.restype = wintypes.HANDLE
    wevtapi.EvtNextChannelPath.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong)]
    wevtapi.EvtNextChannelPath.restype = wintypes.BOOL
    wevtapi.EvtClearLog.argtypes = [wintypes.HANDLE, ctypes.c_wchar_p, wintypes.HANDLE, wintypes.DWORD]
    wevtapi.EvtClearLog.restype = wintypes.BOOL
    wevtapi.EvtClose.argtypes = [wintypes.HANDLE]
    wevtapi.EvtClose.restype = wintypes.BOOL


def clear_event_logs(dry_run=True):
    log_names = ["Application", "Security", "System"]

    if dry_run:
        print("[DRY RUN] Would clear:", ", ".join(log_names))
        return

    cleared = []
    h_enum = wevtapi.EvtOpenChannelEnum(None, 0)
    if not h_enum:
        return

    buf = ctypes.create_unicode_buffer(1024)
    ret = wintypes.ULONG()

    try:
        while wevtapi.EvtNextChannelPath(h_enum, 1, buf, 2048, ctypes.byref(ret)):
            ch = buf.value.strip()
            if ch in log_names:
                if wevtapi.EvtClearLog(None, ch, None, 0):
                    cleared.append(ch)
    finally:
        wevtapi.EvtClose(h_enum)

    print(f"Cleared: {cleared}")


def clear_prefetch(dry_run=True):
    count = 0
    pf = r"C:\Windows\Prefetch"

    if not os.path.exists(pf):
        return 0

    for p in glob.glob(os.path.join(pf, "*.pf")):
        if dry_run:
            print(f"[DRY] delete {p}")
        else:
            try:
                os.unlink(p)
                count += 1
            except:
                pass
    return count


def restore_timestamps(path, times, dry_run=True):
    if dry_run:
        print(f"[DRY] restore {path}")
        return True

    try:
        h = kernel32.CreateFileW(path, 0x100, 0, None, 3, 0x2000000 | 0x80, None)
        if h == -1:
            return False

        ft = (wintypes.FILETIME * 3)()
        for i, k in enumerate(["creation", "last_access", "last_write"]):
            ts = times.get(k)
            if not ts:
                continue
            val = int((ts + 11644473600) * 10000000)
            ft[i].dwLowDateTime = val & 0xFFFFFFFF
            ft[i].dwHighDateTime = val >> 32

        kernel32.SetFileTime(h, ctypes.byref(ft[0]), ctypes.byref(ft[1]), ctypes.byref(ft[2]))
        kernel32.CloseHandle(h)
        return True
    except:
        return False


def clear_recent(dry_run=True):
    base = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Recent")
    cnt = 0
    if os.path.exists(base):
        for f in glob.glob(os.path.join(base, "*")):
            if dry_run:
                print(f"[DRY] del {f}")
            else:
                try:
                    os.unlink(f)
                    cnt += 1
                except:
                    pass
    return cnt


if __name__ == "__main__":
    clear_event_logs()
    clear_prefetch()
    clear_recent()

