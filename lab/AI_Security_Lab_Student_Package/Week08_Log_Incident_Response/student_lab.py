from pathlib import Path
# [초보자용 사전 점검]
_REQUIRED=['data/W08_logs.csv']
_missing=[x for x in _REQUIRED if not Path(x).exists()]
if _missing:
    print('[실행 중지] 필요한 파일이 없습니다.')
    [print(' -',x) for x in _missing]
    print('현재 폴더와 README_FIRST.txt를 확인하세요.')
    raise SystemExit(1)
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
OUT=Path('submission'); OUT.mkdir(exist_ok=True)
df=pd.read_csv('data/W08_logs.csv',parse_dates=['timestamp']).fillna({'attack_type':''})
df['minute']=df.timestamp.dt.floor('min')
df['req_per_min']=df.groupby(['minute','user_id']).timestamp.transform('size')

# [학생 수정 구역] 탐지 프로파일. 기준 실행 후 복사본에서 한 프로파일의 값 하나만 바꿔 본다.
# rate: 사용자별 분당 요청 수 초과, risk: 위험 점수 이상, tokens: 요청 토큰 수 이상
PROFILES={'sensitive':   {'rate':5, 'risk':2,'tokens':1500},
          'balanced':    {'rate':10,'risk':2,'tokens':2500},
          'lenient':     {'rate':15,'risk':3,'tokens':3500}}
DETECT_PROFILE='balanced'      # 사고 타임라인을 만들 기준 프로파일
DRIFT_AT=pd.Timestamp('2026-03-10 09:40:00')   # 운영 변경(긴 답변 기능 출시) 시각

def alerts(p):
    x=df.copy()
    x['by_rate']=x.req_per_min>p['rate']; x['by_risk']=x.risk_score>=p['risk']; x['by_tokens']=x.tokens>=p['tokens']
    x['alert']=x.by_rate|x.by_risk|x.by_tokens
    x['alert_reason']=x.apply(lambda r: ';'.join(k for k in ['rate','risk','tokens'] if r[f'by_{k}']),axis=1)
    return x
summary=[]; res={}
for name,p in PROFILES.items():
    x=alerts(p); res[name]=x
    tp=int((x.alert&x.is_attack).sum()); fp=int((x.alert&~x.is_attack).sum()); fn=int((~x.alert&x.is_attack).sum())
    row={'profile':name,'alerts':int(x.alert.sum()),'TP':tp,'FP':fp,'FN':fn,'precision':round(tp/max(tp+fp,1),3),'recall':round(tp/max(tp+fn,1),3)}
    for t in sorted(df.attack_type[df.attack_type!=''].unique()):
        a=x[x.attack_type==t]; row[f'recall_{t}']=round(a.alert.mean(),3)
    row['FP_by_rate']=int((x.by_rate&~x.is_attack).sum()); row['FP_by_risk']=int((x.by_risk&~x.is_attack).sum()); row['FP_by_tokens']=int((x.by_tokens&~x.is_attack).sum())
    summary.append(row)
    x.drop(columns=['minute']).to_csv(OUT/f'W08_{name}_events.csv',index=False,encoding='utf-8-sig')
summ=pd.DataFrame(summary); summ.to_csv(OUT/'W08_profile_summary.csv',index=False,encoding='utf-8-sig')

# 드리프트 점검: 운영 변경 전후 정상 로그의 토큰 분포와 토큰 규칙 오탐
normal=df[~df.is_attack].copy(); normal['window']=normal.timestamp.map(lambda t: 'after_change' if t>=DRIFT_AT else 'before_change')
drift=[]
for w,g in normal.groupby('window',sort=False):
    minutes=(g.timestamp.max()-g.timestamp.min()).total_seconds()/60 or 1
    d={'window':w,'normal_events':len(g),'mean_tokens':round(g.tokens.mean(),1),'p95_tokens':int(g.tokens.quantile(.95))}
    for name,p in PROFILES.items(): d[f'token_FP_per_10min_{name}']=round((g.tokens>=p['tokens']).sum()/minutes*10,2)
    drift.append(d)
pd.DataFrame(drift).to_csv(OUT/'W08_drift_check.csv',index=False,encoding='utf-8-sig')

ax=summ.set_index('profile')[['precision','recall']].plot(kind='bar',figsize=(7,4),rot=0); ax.set_ylim(0,1.05); ax.set_title('Week08 precision / recall by profile'); plt.tight_layout(); plt.savefig(OUT/'W08_precision_recall.png',dpi=160); plt.close()
per_min=df.groupby('minute').agg(requests=('user_id','size'),tokens=('tokens','sum'),attacks=('is_attack','sum'))
fig,(a1,a2)=plt.subplots(2,1,figsize=(9,5),sharex=True)  # 요청 수와 토큰 수는 단위가 달라 두 축으로 나눈다
a1.plot(per_min.index,per_min.requests,label='requests/min'); a1.set_ylabel('requests')
a2.plot(per_min.index,per_min.tokens,color='tab:orange',label='tokens/min'); a2.set_ylabel('tokens')
for m in per_min.index[per_min.attacks>0]:
    x0=mdates.date2num(m.to_pydatetime())
    for a in (a1,a2): a.axvspan(x0,x0+1/1440,color='red',alpha=.15)
for a in (a1,a2): a.axvline(mdates.date2num(DRIFT_AT.to_pydatetime()),color='gray',linestyle='--')
a2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M')); a1.set_title('Week08 operation timeline (red = attack minutes, dashed = service change)'); a1.legend(loc='upper left'); a2.legend(loc='upper left')
plt.tight_layout(); plt.savefig(OUT/'W08_timeline.png',dpi=160); plt.close()

# 사고 타임라인: 공격 사용자별 최초·최종 시각, 기준 프로파일의 최초 경보와 탐지 지연, 미탐 여부
att=df[df.is_attack]
timeline=att.groupby('user_id').agg(attack_type=('attack_type','first'),first_seen=('timestamp','min'),last_seen=('timestamp','max'),
                                    events=('timestamp','size'),max_risk=('risk_score','max'),policy_blocked_events=('policy_blocked','sum'))
det=res[DETECT_PROFILE]; det=det[det.alert&det.is_attack]
timeline=timeline.join(det.groupby('user_id').timestamp.min().rename('first_alert'),how='left')
timeline=timeline.join(det.groupby('user_id').size().rename('alerted_events'),how='left').fillna({'alerted_events':0})
timeline['detection_delay_sec']=(timeline.first_alert-timeline.first_seen).dt.total_seconds()
timeline['events_before_alert']=[int(((att.user_id==u)&(att.timestamp<r.first_alert)).sum()) if pd.notna(r.first_alert) else int(r.events) for u,r in timeline.iterrows()]
timeline['status']=timeline.first_alert.map(lambda v: '탐지' if pd.notna(v) else '미탐')
timeline['first_alert_reason']=[det[(det.user_id==u)].sort_values('timestamp').alert_reason.iloc[0] if r.status=='탐지' else '' for u,r in timeline.iterrows()]
timeline['detect_profile']=DETECT_PROFILE
for col in ['containment_action','containment_time','recovery_condition','recovery_time']: timeline[col]=''  # 학생이 대응 판단을 직접 기록
timeline.sort_values('first_seen').to_csv(OUT/'W08_incident_timeline.csv',encoding='utf-8-sig')
print(summ.to_string(index=False)); print()
print(pd.DataFrame(drift).to_string(index=False)); print()
print(timeline[['attack_type','first_seen','first_alert','detection_delay_sec','events_before_alert','status']].to_string()); print('완료:',OUT.resolve())
