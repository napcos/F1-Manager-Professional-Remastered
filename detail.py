"""Rendering delle piccole risorse del CD, senza modifiche alla cache sorgente."""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageFilter
from hd import scale2x

def smooth(im,photo=False):
    # Riduzione del retino a risoluzione nativa. I campioni oltre un bordo
    # contribuiscono meno. Nessun colore trasparente entra nella media.
    rgba=np.asarray(im.convert('RGBA'),dtype=np.float32)
    a=rgba[:,:,:3]
    h,w=a.shape[:2]
    pad=np.pad(rgba,((1,1),(1,1),(0,0)),mode='edge')
    total=a.copy()
    weight=np.ones((h,w,1),np.float32)
    for y,x in ((0,0),(0,1),(0,2),(1,0),(1,2),(2,0),(2,1),(2,2)):
        p=pad[y:y+h,x:x+w]
        delta=p[:,:,:3]-a
        error=(delta*delta).mean(axis=2,keepdims=True)
        k=(.65 if x!=1 and y!=1 else 1.)*np.exp(-error/(950 if photo else 6700))*p[:,:,3:]/255
        total+=p[:,:,:3]*k
        weight+=k
    result=Image.fromarray(np.rint(total/weight).clip(0,255).astype('uint8'))
    if im.mode=='RGBA':result.putalpha(im.getchannel('A'))
    return result

def sprite(im):
    # Scale2x su indici di colore comuni a tutti i canali.
    rgba=np.asarray(im.convert('RGBA'))
    palette,ids=np.unique(rgba.reshape(-1,4),axis=0,return_inverse=True)
    if len(palette)>256:return smooth(im)
    ids=ids.reshape(im.height,im.width).astype('uint8')
    up=Image.fromarray(palette[scale2x(ids)])
    if im.mode=='RGB':up=up.convert('RGB')
    base=smooth(im).resize(up.size,Image.Resampling.BICUBIC)
    return Image.blend(base,up,.24)

@lru_cache(maxsize=96)
def _master(kind,mode,size,raw):
    src=Image.frombytes(mode,size,raw)
    return Image.blend(src,smooth(src,True),.57) if kind=='portrait' else sprite(src)

def render(im,size,kind,enabled=True):
    enlarge=enabled and size[0]>im.width
    if enlarge:im=_master(kind,im.mode,im.size,im.tobytes())
    result=im.resize(size,Image.Resampling.LANCZOS)
    if enlarge or kind=='portrait':
        strength=78 if enlarge else 65
        radius=max(1,size[0]/(100 if kind=='portrait' else max(70,im.width)))
        filt=ImageFilter.UnsharpMask(radius,strength,4)
        if result.mode=='RGBA':
            rgb=result.convert('RGB').filter(filt)
            rgb.putalpha(result.getchannel('A'))
            return rgb
        return result.filter(filt)
    return result
