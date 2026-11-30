from pathlib import Path
# [초보자용 사전 점검]
_REQUIRED=[]
_missing=[x for x in _REQUIRED if not Path(x).exists()]
if _missing:
    print('[실행 중지] 필요한 파일이 없습니다.')
    [print(' -',x) for x in _missing]
    print('현재 폴더와 README_FIRST.txt를 확인하세요.')
    raise SystemExit(1)
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
try:
    import torch
except (ImportError, OSError) as exc:
    print('[실행 중지] torch를 불러오지 못했습니다:', exc)
    if '4551' in str(exc) or '애플리케이션 제어' in str(exc) or 'Application Control' in str(exc):
        print("Windows의 '애플리케이션 제어 정책'(Windows 11 스마트 앱 컨트롤 등)이 torch 파일을 막은 경우입니다.")
        print("설치 직후 처음 실행할 때 잠시 막혔다가 풀리기도 하므로 1~2분 뒤 같은 명령을 다시 실행합니다.")
        print("계속 막히면 학교·회사 PC는 관리자에게 문의하고, 개인 PC는 Windows 보안 > 앱 및 브라우저 컨트롤 설정을 확인하거나 다른 PC·Google Colab에서 실행합니다.")
    else:
        print('.venv-ml이 활성화되었는지와 requirements-ml 설치 여부를 확인하세요.')
    raise SystemExit(1)
from torch import nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

SEED=42
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
OUT=Path('submission'); OUT.mkdir(exist_ok=True)
EPSILONS=[0.00,0.05,0.10,0.15,0.20]
QUANT_STEP=8

data=load_digits(); X=(data.images/16.0).astype('float32'); y=data.target.astype('int64')
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.25,random_state=SEED,stratify=y)
train=DataLoader(TensorDataset(torch.tensor(Xtr[:,None]),torch.tensor(ytr)),batch_size=64,shuffle=True)
test=DataLoader(TensorDataset(torch.tensor(Xte[:,None]),torch.tensor(yte)),batch_size=128)

ADV_TRAIN_EPS=0.10   # 적대적 학습에 섞는 공격 강도(이 값 하나만 바꿔 비교해 본다)
loss_fn=nn.CrossEntropyLoss()
def new_model(): 
    torch.manual_seed(SEED); return nn.Sequential(nn.Flatten(),nn.Linear(64,128),nn.ReLU(),nn.Linear(128,10))

def fgsm(x,y,eps,m=None):
    m=m or model
    x=x.clone().detach().requires_grad_(True)
    loss=loss_fn(m(x),y); m.zero_grad(); loss.backward()
    return torch.clamp(x + eps*x.grad.sign(),0,1).detach()

def fit(adv_eps=None):
    m=new_model(); opt=torch.optim.Adam(m.parameters(),lr=.01)
    for epoch in range(12):
        for xb,yb in train:
            m.train()
            if adv_eps:   # 적대적 학습: 같은 배치의 정상 입력과 FGSM 입력을 함께 학습한다
                m.eval(); xa=fgsm(xb,yb,adv_eps,m); m.train()
                xb,yb=torch.cat([xb,xa]),torch.cat([yb,yb])
            opt.zero_grad(); loss=loss_fn(m(xb),yb); loss.backward(); opt.step()
    m.eval(); return m

model=fit()

def quantize(x,steps=QUANT_STEP): return torch.round(x*steps)/steps

def evaluate(eps, defense=False):
    total=clean_correct=adv_correct=attack_success=0
    for xb,yb in test:
        with torch.no_grad(): clean_pred=model(xb).argmax(1)
        xa=fgsm(xb,yb,eps)
        if defense: xa=quantize(xa)
        with torch.no_grad(): adv_pred=model(xa).argmax(1)
        total+=len(yb)
        clean_correct+=(clean_pred==yb).sum().item()
        adv_correct+=(adv_pred==yb).sum().item()
        attack_success+=((clean_pred==yb)&(adv_pred!=yb)).sum().item()
    return clean_correct/total, adv_correct/total, attack_success/max(clean_correct,1)

rows=[]
for eps in EPSILONS:
    clean,adv,asr=evaluate(eps,False)
    _,defacc,defasr=evaluate(eps,True)
    rows.append({'epsilon':eps,'clean_accuracy':clean,'attack_accuracy':adv,'attack_success_rate':asr,'defense_accuracy':defacc,'defense_attack_success_rate':defasr})
res=pd.DataFrame(rows); res.to_csv(OUT/'W03_results.csv',index=False,encoding='utf-8-sig')

# 적대적 학습 비교: 공격자는 각 모델의 기울기로 FGSM 입력을 만든다(화이트박스).
adv_model=fit(ADV_TRAIN_EPS)
def acc(m,eps):
    c=t=0
    for xb,yb in test:
        x=fgsm(xb,yb,eps,m) if eps>0 else xb
        with torch.no_grad(): c+=(m(x).argmax(1)==yb).sum().item(); t+=len(yb)
    return c/t
adv=pd.DataFrame([{'epsilon':e,'standard_accuracy':acc(model,e),'quantize_defense_accuracy':float(res.loc[res.epsilon==e,'defense_accuracy'].iloc[0]),
                   'adv_trained_accuracy':acc(adv_model,e)} for e in EPSILONS])
adv['adv_train_eps']=ADV_TRAIN_EPS
adv.to_csv(OUT/'W03_advtrain.csv',index=False,encoding='utf-8-sig')
plt.figure(figsize=(7,4))
for c,lab in [('standard_accuracy','standard model'),('quantize_defense_accuracy','input quantization'),('adv_trained_accuracy',f'adversarial training (eps={ADV_TRAIN_EPS})')]:
    plt.plot(adv.epsilon,adv[c],marker='o',label=lab)
plt.xlabel('attack epsilon'); plt.ylabel('accuracy'); plt.ylim(0,1); plt.legend(); plt.title('Week03 defenses compared'); plt.tight_layout(); plt.savefig(OUT/'W03_advtrain.png',dpi=160); plt.close()

plt.figure(figsize=(7,4)); plt.plot(res.epsilon,res.attack_accuracy,marker='o',label='attack accuracy'); plt.plot(res.epsilon,res.defense_accuracy,marker='o',label='defense accuracy'); plt.xlabel('epsilon'); plt.ylabel('accuracy'); plt.ylim(0,1); plt.legend(); plt.tight_layout(); plt.savefig(OUT/'W03_accuracy.png',dpi=160); plt.close()

xb,yb=next(iter(test)); eps=.15; xa=fgsm(xb[:5],yb[:5],eps); xd=quantize(xa)
with torch.no_grad():
    preds={'normal':model(xb[:5]).argmax(1),'attack':model(xa).argmax(1),'defense':model(xd).argmax(1)}
fig,ax=plt.subplots(3,5,figsize=(8,5.5))
for i in range(5):
    for r,img,title in [(0,xb[i,0],'normal'),(1,xa[i,0],'attack'),(2,xd[i,0],'defense')]:
        ax[r,i].imshow(img.numpy(),cmap='gray',vmin=0,vmax=1)
        ax[r,i].set_xticks([]); ax[r,i].set_yticks([])  # axis('off')를 쓰면 행 이름(ylabel)이 사라지므로 눈금만 숨긴다
        ax[r,i].set_title(f'label {int(yb[i])} / pred {int(preds[title][i])}',fontsize=8)
        if i==0: ax[r,i].set_ylabel(title)
fig.suptitle(f'FGSM samples (epsilon={eps}, QUANT_STEP={QUANT_STEP})',fontsize=10)
plt.tight_layout(); plt.savefig(OUT/'W03_samples.png',dpi=160); plt.close()
print(res.to_string(index=False)); print(); print(adv.to_string(index=False)); print('완료:', OUT.resolve())
