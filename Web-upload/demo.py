"""One-pair overfit check only. No patient or test-set metrics."""
import json
from pathlib import Path
import torch
import numpy as np
from PIL import Image
from archs_GBC import GBC_Rolling_Unet_S
from losses import BCEDiceWithGeometryLoss

torch.set_num_threads(2)
def read(folder, suffix, mode, method):
    f=Path("inputs/busi",folder,"malignant (210)"+suffix+".png")
    return torch.tensor(np.array(Image.open(f).convert(mode).resize((96,96),method)),dtype=torch.float32)/255

x=read("images","","RGB",Image.Resampling.BILINEAR).permute(2,0,1)[None].contiguous()
y=read("masks/0","_mask","L",Image.Resampling.NEAREST)[None,None].round()
assert 0<y.sum()<y.numel()
results={}
pictures=[x.mean(1),y]
for mode in ["original","paper","mean","shrink"]:
    torch.manual_seed(42)
    net=GBC_Rolling_Unet_S(1,img_size=96)
    net.gbc.course_mode=mode
    opt=torch.optim.Adam(net.parameters(),lr=.003)
    criterion=BCEDiceWithGeometryLoss(div_weight=.01,scale_weight=.01)
    history=[]
    for step in range(40):
        opt.zero_grad()
        loss=criterion(net(x),y,net)
        assert torch.isfinite(loss)
        loss.backward()
        opt.step()
        history.append(loss.item())
    net.eval()
    with torch.no_grad():
        p=(net(x)>0).float()
        assert p.shape==y.shape
        pictures.append(p)
        dice=float(2*(p*y).sum()/(p.sum()+y.sum()))
    print(mode,history[0],history[-1],dice,flush=True)
    results[mode]=dict(loss=history,dice=dice)
Path("evidence").mkdir(exist_ok=True)
Path("evidence/run.json").write_text(json.dumps(results,indent=2))
Image.fromarray(np.hstack([a.squeeze().numpy()*255 for a in pictures]).astype('uint8')).resize((1152,192),0).save("evidence/masks.png")
