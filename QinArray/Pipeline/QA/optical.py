"""Optical check for the calibrated 16:9 order takes of the TianShu release.
The decoder has no access to UE memory, its logs or its overlay text.
Reads central pixel medians. No image is changed. Requires Pillow and NumPy.
"""
from pathlib import Path
import argparse,json,subprocess
import numpy as np
from PIL import Image
def lattice(image,corners):
    # Calibrated field corners only. The desktop and any on-screen numbers are excluded.
    source=np.asarray([[0,0],[60,0],[60,50],[0,50]],'f8')
    mat=[];dst=[]
    for (x,y),(u,v) in zip(source,corners):
        mat.extend([[x,y,1.,0,0,0,-x*u,-y*u],[0,0,0,x,y,1.,-x*v,-y*v]]);dst.extend([u,v])
    a,b,c,d,e,f,g,h=np.linalg.solve(mat,dst)
    t=np.linspace(.105,.895,11)
    px=np.arange(60)[None,:,None,None]+t[None,None,None,:]
    py=np.arange(50)[::-1,None,None,None]+t[None,None,:,None]
    u=((a*px+b*py+c)/(g*px+h*py+1.)).astype(int)
    v=((d*px+e*py+f)/(g*px+h*py+1.)).astype(int)
    red=image[v,u,0]
    return red
def mask(word):
    pat=np.zeros((50,60),bool)
    pat[0,29:31]=True
    for i in range(8):pat[0,[26-i*3,33+i*3]]=bool(word>>i&1)
    for i in range(1,50):
        line=pat[i-1]
        pat[i,1:]^=line[:-1];pat[i,:-1]^=line[1:]
    return pat
def board(word):
    pat=np.ones((50,60),bool)
    for i in range(8):
        x=7+i*6
        if word>>(7-i)&1:
            pat[6:10:3,x:x+4:3]=False
        else:pat[6:10,x:x+4]=False
    if word==1:
        pat[16:41,28:32]=False
        pat[16:19,23:37]=False
        for i in range(6):pat[32+i:35+i,22+i:24+i]=False
        return pat
    segments=[(1,38,12,3),(11,29,3,10),(11,18,3,10),(1,16,12,3),(0,18,3,10),(0,29,3,10),(1,27,12,3)]
    digits=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    s=str(word)
    for pos,char in enumerate(s):
        left=23+18*pos-9*(len(s)-1)
        for name in digits[int(char)]:
            x,y,w,h=segments[ord(name)-97]
            pat[y:y+h,left+x:left+x+w]=False
    return pat
FC=[(439,101),(1153,92),(1200,835),(409,845)]
BC=[(426,76),(1174,76),(1174,824),(426,824)]
words=(1,0,0,53,4,43,204,251,82,66,80)

def require(ok,message):
    if not ok:raise ValueError(message)
def carriers(raw):
    # The two reference axes occupy the facing edges of the middle rows
    # and columns. At these camera heights the antialiased edge also spans a
    # second sample. Use the same exclusion for every image, before decoding.
    median=np.median(raw,axis=(2,3))
    axis=(24,25)
    for y in range(50):
        r=slice(2,None) if y==24 else slice(None,-2) if y==25 else slice(None)
        for x in (range(60) if y in axis else (29,30)):
            c=slice(2,None) if x==30 else slice(None,-2) if x==29 else slice(None)
            median[y,x]=np.median(raw[y,x,r,c])
    return median

def inspect(image,mode):
    h,w=image.shape[:2]
    require(w*9==h*16 and w>=1600,'Expected 16:9 at least 1600 pixels wide')
    initial=mode=='fractal'
    raw=lattice(image,np.asarray(FC if initial else BC)*w/1600.)
    med=carriers(raw)
    # The final page has a gradual shade over its lowest rows. Do not
    # sample the subtitle area. The thresholds are camera-specific.
    row=np.arange(50)[:,None];col=np.arange(60)[None,:]
    visible=np.ones((50,60),bool)
    if not initial:visible&=(row>=10)|((row>=6)&(col>=7))
    threshold=94 if initial else np.where(row>=14,85,55)
    phase=med<threshold
    if initial:
        require(phase[0,29] and phase[0,30],'missing centre')
        word=sum(int(phase[0,26-3*i])<<i for i in range(8))
        reference=mask(word)
    else:
        glyphs=[i for i in range(256) if np.array_equal(board(i)[16:41],phase[16:41])]
        require(len(glyphs)==1,'no unique decimal readout')
        word=glyphs[0]
        binary=sum(int(np.sum(phase[6:10,x:x+4])>8)<<(7-i) for i,x in enumerate(range(7,53,6)))
        require(word==binary,('decimal vs binary',word,binary))
        reference=board(word)
    mismatch=int(np.sum((reference!=phase)&visible))
    require(mismatch==0,(mode,word,'cell mismatches',mismatch,np.argwhere((reference!=phase)&visible)[:5]))
    result=dict(width=w,zone=mode,word=word,cells=int(visible.sum()),mismatch=mismatch,
                minimum_margin=float(abs(med-threshold)[visible].min()))
    if initial:result['population']=int(phase.sum())
    else:result['binary']=format(binary,'08b')
    return result
def still(f):
    with Image.open(f) as im:
        return np.array(im)
def frame(clip,n,w):
    output=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str((n-.1)/24),'-i',str(clip),
        '-an','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
    return np.frombuffer(output,dtype='u1').reshape(w*9//16,w,3)
def suite(source,movies=None):
    report=[]
    for mode,n in [('fractal',4),('answer',11)]:
        for i in range(n):
            f=source/f'order_{i:02d}_{mode}.png'
            record=inspect(still(f),mode)
            # Expected values are consulted only after fixed decoding.
            require(record['word']==words[i],f)
            report.append(dict(file=f.name,**record))
    if movies:
        for suffix,w in [('UHD',3840),('1080p',1920)]:
            film=movies/f'River_{suffix}.mp4'
            for mode,t in [('fractal',1442),('answer',1820)]:
                record=inspect(frame(film,t,w),mode)
                require(record['word']==1,(film,t))
                report.append(dict(file=film.name,frame=t,**record))
    return report
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stills',type=Path)
    ap.add_argument('--movies',type=Path)
    ap.add_argument('--report',type=Path)
    a=ap.parse_args()
    result=suite(a.stills,a.movies)
    total=sum(r['cells'] for r in result)
    for r in result:print(r['file'],r['zone'],r['word'],r['cells'],r['minimum_margin'])
    if a.report:
        with a.report.open('x',encoding='utf8') as f:json.dump(dict(status='PASS',cells=total,reads=result),f,indent=2)
    print(f'PASS {len(result)} calibrated optical reads / {total} eligible tiles')

