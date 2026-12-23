"""Quita el ruido de cada pase de luz con la libreria OpenImageDenoise que trae Blender."""
import ctypes as C, numpy as np, glob, os, sys
_lib=None
def lib():
    global _lib
    if _lib: return _lib
    d=os.path.dirname(glob.glob(sys.prefix+'/lib/python*/site-packages/bpy/lib/libOpenImageDenoise.so.2')[0]); os.environ.setdefault('OIDN_VERBOSE','0')
    L=C.CDLL(os.path.join(d,'libOpenImageDenoise.so.2')); v=C.c_void_p
    L.oidnNewDevice.restype=v; L.oidnNewDevice.argtypes=[C.c_int]; L.oidnCommitDevice.argtypes=[v]; L.oidnNewFilter.restype=v; L.oidnNewFilter.argtypes=[v,C.c_char_p]
    L.oidnSetSharedFilterImage.argtypes=[v,C.c_char_p,v,C.c_int,C.c_size_t,C.c_size_t,C.c_size_t,C.c_size_t,C.c_size_t]; L.oidnSetFilterBool.argtypes=[v,C.c_char_p,C.c_bool]; L.oidnCommitFilter.argtypes=[v]; L.oidnExecuteFilter.argtypes=[v]; L.oidnReleaseFilter.argtypes=[v]
    L.oidnGetDeviceError.argtypes=[v,C.POINTER(C.c_char_p)]; L.oidnGetDeviceError.restype=C.c_int
    dev=L.oidnNewDevice(1); L.oidnCommitDevice(dev); _lib=(L,dev); return _lib
def denoise(img,alb=None,nor=None,hdr=True):
    L,dev=lib(); h,w=img.shape[:2]; F3=3; keep=[]
    a=np.ascontiguousarray(img,np.float32); o=np.empty_like(a); f=L.oidnNewFilter(dev,b'RT')
    def st(n,x): keep.append(x); L.oidnSetSharedFilterImage(f,n,x.ctypes.data_as(C.c_void_p),F3,w,h,0,0,0)
    st(b'color',a); st(b'output',o)
    if alb is not None: st(b'albedo',np.ascontiguousarray(np.clip(alb,0,1),np.float32))
    if nor is not None and alb is not None: st(b'normal',np.ascontiguousarray(nor,np.float32))
    L.oidnSetFilterBool(f,b'hdr',hdr); L.oidnCommitFilter(f); L.oidnExecuteFilter(f)
    m=C.c_char_p(); e=L.oidnGetDeviceError(dev,C.byref(m))
    if e: print('oidn error',e,m.value)
    L.oidnReleaseFilter(f); return o
