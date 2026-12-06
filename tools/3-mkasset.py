from PIL import Image, ImageFilter, ImageDraw
import numpy as np

src = Image.open('/tmp/base_native.png').convert('RGB')
a = np.asarray(src).astype(np.float32)
H, W = a.shape[:2]
img = a.copy()

rects = {
 'meutime':   (66, 5, 116, 21, 'clone', 120),
 'nv50':      (221, 10, 244, 20, 'flat', 10),
 'titulares': (84, 25, 132, 40, 'flat', 10),
 'jogadores': (200, 25, 272, 40, 'flat', 10),
 'impulsos':  (342, 25, 401, 40, 'flat', 10),
 'escalacao': (355, 39, 413, 55, 'flat', 10),
 'ativa':     (357, 52, 388, 64, 'flat', 75),
 'esquemas':  (378, 124, 428, 137, 'right', 10),
 'maiorger':  (378, 142, 428, 156, 'right', 10),
 'definir':   (378, 159, 428, 177, 'right', 10),
 'escalacoes':(378, 185, 428, 198, 'right', 10),
 'watermark': (444, 184, 478, 220, 'vert', 10),
}

filled = img.copy()
for k,(x0,y0,x1,y1,mode,q) in rects.items():
    w = x1-x0
    if mode=='clone':
        for y in range(y0,y1):
            src_x = q
            filled[y, x0:x1] = img[y, src_x:src_x+w]
    elif mode=='right':
        for y in range(y0,y1):
            filled[y, x0:x1] = np.percentile(img[y, x1:x1+4], q, axis=0)
    elif mode=='flat':
        for y in range(y0,y1):
            L = np.percentile(img[y, max(0,x0-6):x0], q, axis=0)
            R = np.percentile(img[y, x1:min(W,x1+6)], q, axis=0)
            filled[y, x0:x1] = (L+R)*0.5
    else:
        for x in range(x0,x1):
            T = np.percentile(img[max(0,y0-6):y0, x], q, axis=0)
            if y1 < H:
                B = np.percentile(img[y1:min(H,y1+6), x], q, axis=0)
                filled[y0:y1, x] = (T+B)*0.5
            else:
                filled[y0:y1, x] = T

for k,(x0,y0,x1,y1,mode,q) in rects.items():
    m = Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle([x0,y0,x1-1,y1-1], fill=255)
    if k!='ativa': m = m.filter(ImageFilter.GaussianBlur(1.0))
    img = np.asarray(Image.composite(Image.fromarray(np.clip(filled,0,255).astype(np.uint8)),
                                     Image.fromarray(np.clip(img,0,255).astype(np.uint8)), m)).astype(np.float32)

out = Image.fromarray(np.clip(img,0,255).astype(np.uint8))
# replace clip's letterbox margins by smooth extension of the screen edge
ar_=np.asarray(out).astype(np.float32)
L0,R0=44,435
for x in range(0,L0): ar_[:,x]=ar_[:,L0+3]
for x in range(R0,W): ar_[:,x]=ar_[:,R0-1]
ext=Image.fromarray(ar_.astype(np.uint8))
bl=ext.filter(ImageFilter.GaussianBlur(5))
ar2=np.asarray(ext).astype(np.float32); b2=np.asarray(bl).astype(np.float32)
ar2[:,:L0]=b2[:,:L0]*0.97; ar2[:,R0:]=b2[:,R0:]*0.97
out=Image.fromarray(np.clip(ar2,0,255).astype(np.uint8))

# Athletic crest from his own home-screen art, over the clip's crest plate
home = Image.open('/tmp/fm18/app/assets/home.jpg').convert('RGB')
crest = home.crop((598,24,662,76))
cx0,cy0,cx1,cy1 = 197, 3, 219, 22
tw, th = cx1-cx0, cy1-cy0
pw, ph = crest.size; ar = tw/th
if pw/ph > ar:
    nw = int(ph*ar); crest = crest.crop(((pw-nw)//2,0,(pw+nw)//2,ph))
else:
    nh = int(pw/ar); crest = crest.crop((0,(ph-nh)//2,pw,(ph+nh)//2))
out.paste(crest.resize((tw,th), Image.LANCZOS),(cx0,cy0))
out.save('/tmp/patched_native.png')

# ---- upscale to phone-native 2340 wide, light sharpen, faint grain
TW_W = 2340
TW_H = int(round(H*TW_W/W))
big = out.resize((TW_W, TW_H), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))
arr = np.asarray(big).astype(np.float32)
rng = np.random.default_rng(7)
arr += rng.normal(0, 1.6, arr.shape)
big = Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
big.save('/tmp/fm18/app/assets/team_en.jpg', quality=90, subsampling=0, optimize=True)
print('team_en.jpg', big.size)
