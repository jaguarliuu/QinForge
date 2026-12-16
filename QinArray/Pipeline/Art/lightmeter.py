import os
from pathlib import Path
import bpy, numpy as np
im=bpy.data.images.load(str(Path(os.environ.get("QIN_BULK","D:/QinForge"))/"Art/Library/kloppenheim_06_puresky/kloppenheim_06_puresky_2k.hdr"))
w,h=im.size
im0=np.empty((h,w,4),dtype=np.float32)
im.pixels.foreach_get(im0.ravel())
im=im0[::-1,:,:3]
y,x=np.unravel_index(np.argmax(im.sum(axis=2)),im.shape[:2]);print(im.shape,x,y,im[y,x],np.percentile(im,[5,50,75,85,98,99.9]),180.-x/im.shape[1]*360,90.-y/im.shape[0]*180,im[:h//2].mean((0,1)))
print(bpy.context.scene.view_settings.bl_rna.properties["look"].enum_items.keys())

