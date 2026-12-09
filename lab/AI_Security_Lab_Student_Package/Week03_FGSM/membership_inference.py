"""Week03 선택 과제: 손실값 기반 멤버십 추론(교재 3.6)과 과적합 완화의 효과.

사용법(이 장 실습 폴더, .venv-ml): python membership_inference.py
출력: submission/W03_membership.csv

- 공격자는 모델에 입력을 넣고 손실(정답에 대한 확신 정도)만 본다고 가정한다.
- 학습에 쓴 샘플(member)은 손실이 작고, 쓰지 않은 샘플(non-member)은 손실이 큰 경향을 이용해 둘을 구분한다.
- 과적합 모델과, 가중치 감쇠·조기 종료로 과적합을 줄인 모델의 공격 성능(AUC, 0.5=무작위 추측)을 비교한다.
"""
from pathlib import Path
import numpy as np, pandas as pd, torch
from torch import nn
from sklearn.datasets import load_digits
from sklearn.metrics import roc_auc_score

SEED = 42; torch.manual_seed(SEED); rng = np.random.default_rng(SEED)
OUT = Path('submission'); OUT.mkdir(exist_ok=True)
d = load_digits(); X = torch.tensor((d.images / 16.0).astype('float32')); y = torch.tensor(d.target.astype('int64'))
idx = rng.permutation(len(X)); mem, non, held = idx[:100], idx[100:200], idx[200:]   # 학습에 쓴 100개(member) / 쓰지 않은 100개(non-member) / 정확도 평가용 나머지
loss_fn = nn.CrossEntropyLoss(reduction='none')


def train(epochs, weight_decay):
    torch.manual_seed(SEED)
    m = nn.Sequential(nn.Flatten(), nn.Linear(64, 256), nn.ReLU(), nn.Linear(256, 10))
    opt = torch.optim.Adam(m.parameters(), lr=0.01, weight_decay=weight_decay)
    for _ in range(epochs):
        opt.zero_grad(); loss_fn(m(X[mem]), y[mem]).mean().backward(); opt.step()
    return m.eval()


rows = []
for name, epochs, wd in [('overfit(300 epochs, no regularization)', 300, 0.0), ('mitigated(30 epochs, weight decay 0.05)', 30, 0.05)]:
    m = train(epochs, wd)
    with torch.no_grad():
        lm, ln = loss_fn(m(X[mem]), y[mem]).numpy(), loss_fn(m(X[non]), y[non]).numpy()
        test_acc = (m(X[held]).argmax(1) == y[held]).float().mean().item()   # member·non-member와 겹치지 않는 샘플로 평가
    score = -np.concatenate([lm, ln]); label = np.r_[np.ones(len(lm)), np.zeros(len(ln))]   # 손실이 작을수록 member로 추정
    thr = np.median(np.concatenate([lm, ln]))
    rows.append({'model': name, 'train_loss_mean': round(float(lm.mean()), 4), 'nonmember_loss_mean': round(float(ln.mean()), 4),
                 'test_accuracy': round(test_acc, 3), 'attack_auc': round(roc_auc_score(label, score), 3),
                 'attack_accuracy_at_median_threshold': round(float(((np.concatenate([lm, ln]) < thr) == label).mean()), 3)})
res = pd.DataFrame(rows); res.to_csv(OUT / 'W03_membership.csv', index=False, encoding='utf-8-sig')
print(res.to_string(index=False))
print('해석: AUC가 0.5에 가까울수록 공격자가 학습 데이터 포함 여부를 구분하기 어렵다. 과적합을 줄이면 공격 성능이 조금 낮아지지만 정확도도 함께 떨어진다.')
print('       정규화만으로는 효과가 제한적이므로, 교재 3.6.6의 데이터 최소화·출력 제한과 3.7.4의 차분 프라이버시를 함께 검토한다.')
