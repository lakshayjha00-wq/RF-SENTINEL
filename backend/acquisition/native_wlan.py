"""Read-only Windows Native WLAN RSSI query; never captures packets."""
import ctypes as c
import os
import time
from .base import Reading

DWORD = c.c_uint32
LONG = c.c_int32
HANDLE = c.c_void_p
P = c.c_void_p
RSSI_OPCODE = 0x10000102
STATE_OPCODE = 6

class GUID(c.Structure):
    _fields_ = [('data1', DWORD), ('data2', c.c_uint16), ('data3', c.c_uint16), ('data4', c.c_ubyte * 8)]

class Interface(c.Structure):
    _fields_ = [('guid', GUID), ('description', c.c_uint16 * 256), ('state', DWORD)]

class Header(c.Structure):
    _fields_ = [('count', DWORD), ('index', DWORD)]

def checked(code, label):
    if code:
        raise OSError(f'{label}: Windows error {code}')

def decode_description(arr):
    return bytes(arr).decode('utf-16-le', errors='replace').split('\0',1)[0]

class NativeWlan:
    def __init__(self, description=None):
        if os.name != 'nt':
            raise OSError('Native WLAN requires Windows')
        self.handle = HANDLE()
        self.api = c.WinDLL('wlanapi.dll')
        signatures = {
            'WlanOpenHandle': ([DWORD, P, c.POINTER(DWORD), c.POINTER(HANDLE)], DWORD),
            'WlanEnumInterfaces': ([HANDLE, P, c.POINTER(P)], DWORD),
            'WlanQueryInterface': ([HANDLE, c.POINTER(GUID), DWORD, P, c.POINTER(DWORD), c.POINTER(P), c.POINTER(DWORD)], DWORD),
            'WlanFreeMemory': ([P], None),
            'WlanCloseHandle': ([HANDLE, P], DWORD),
        }
        for name,(args,result) in signatures.items():
            f = getattr(self.api,name); f.argtypes = args; f.restype = result
        version = DWORD()
        checked(self.api.WlanOpenHandle(2,None,c.byref(version),c.byref(self.handle)), 'WlanOpenHandle')
        try:
            ptr = P()
            checked(self.api.WlanEnumInterfaces(self.handle,None,c.byref(ptr)), 'WlanEnumInterfaces')
            try:
                if not ptr.value: raise OSError('Null interface list')
                n = Header.from_address(ptr.value).count
                if n > 256: raise OSError('Unexpected interface count')
                entries = [Interface.from_buffer_copy(c.string_at(ptr.value+c.sizeof(Header)+i*c.sizeof(Interface),c.sizeof(Interface))) for i in range(n)]
                connected = [x for x in entries if x.state == 1 and (description is None or decode_description(x.description).casefold() == description.casefold())]
                if len(connected) != 1: raise OSError('Expected one connected matching WLAN interface')
                self.guid = connected[0].guid
                self.description = decode_description(connected[0].description)
            finally:
                if ptr.value: self.api.WlanFreeMemory(ptr)
        except BaseException:
            self.close(); raise
    def query(self, opcode, signed=False):
        size = DWORD(); ptr = P(); kind = DWORD()
        code = self.api.WlanQueryInterface(self.handle,c.byref(self.guid),opcode,None,c.byref(size),c.byref(ptr),c.byref(kind))
        try:
            checked(code,'WlanQueryInterface')
            if size.value != 4 or not ptr.value: raise OSError('Unexpected query response')
            return (LONG if signed else DWORD).from_address(ptr.value).value
        finally:
            if ptr.value: self.api.WlanFreeMemory(ptr)
    def read(self):
        if self.query(STATE_OPCODE) != 1: raise OSError('Wi-Fi disconnected')
        value = self.query(RSSI_OPCODE, signed=True)
        if not -127 <= value <= 0: raise OSError(f'Unexpected RSSI: {value}')
        return Reading(self.description,'rssi',float(value),'dBm','WlanQueryInterface RSSI',time.monotonic())
    def close(self):
        if self.handle.value:
            self.api.WlanCloseHandle(self.handle,None); self.handle = HANDLE()
    def __enter__(self): return self
    def __exit__(self,*args): self.close()
