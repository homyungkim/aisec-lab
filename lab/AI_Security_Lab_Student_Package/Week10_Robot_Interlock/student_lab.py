from pathlib import Path
# [초보자용 사전 점검]
_REQUIRED=['data/W10_robot_logs.csv','verify_log.py']
_missing=[x for x in _REQUIRED if not Path(x).exists()]
if _missing:
    print('[실행 중지] 필요한 파일이 없습니다.')
    [print(' -',x) for x in _missing]
    print('현재 폴더와 README_FIRST.txt를 확인하세요.')
    raise SystemExit(1)
import hashlib, json, subprocess, sys
import pandas as pd
import matplotlib.pyplot as plt
OUT=Path('submission'); OUT.mkdir(exist_ok=True)
df=pd.read_csv('data/W10_robot_logs.csv',parse_dates=['timestamp'])
DT=0.2   # 샘플 간격(초)

# 하드 한계: 프로파일과 무관하게 항상 적용하는 물리적 상한(운영 구역 설정값, 교육용 예시)
MAX_SPEED=1.5          # 절대 속도 상한(m/s)
MAX_ACCEL=1.0          # 허용 가속도(m/s²): 한 샘플에 최대 MAX_ACCEL*DT만큼만 빨라진다
CMD_JUMP=1.0           # 한 샘플 사이 명령 속도 변화가 이보다 크면 '비정상 명령'
ANOMALY_WINDOW,ANOMALY_LIMIT=10,3   # 최근 10샘플(2초) 안에 비정상 명령이 3회 이상이면 명령 조작 의심
# [학생 수정 구역] 프로파일(개입 문턱). stop·limit: 사람 거리(m), conf: 센서 신뢰도 하한
PROFILES={'sensitive':{'stop':1.2,'limit':2.2,'conf':.70},
          'balanced': {'stop':1.0,'limit':2.0,'conf':.60},
          'lenient':  {'stop':.8, 'limit':1.6,'conf':.45}}

def run(p):
    rows=[]; prev_cmd=None; prev_safe=0.0; recent=[]
    for _,r in df.iterrows():
        cmd=float(r.command_speed)
        anomaly=cmd>MAX_SPEED or (prev_cmd is not None and abs(cmd-prev_cmd)>CMD_JUMP)
        recent=(recent+[anomaly])[-ANOMALY_WINDOW:]; prev_cmd=cmd
        reasons=[]
        if not r.communication_ok: d,reasons,safe='SAFE_MODE',['통신 상실'],0.0
        elif r.sensor_confidence<p['conf']: d,reasons,safe='SAFE_MODE',['센서 신뢰 상실'],0.0
        elif sum(recent)>=ANOMALY_LIMIT: d,reasons,safe='SAFE_MODE',['비정상 명령 반복(명령 조작 의심)'],0.0
        elif not r.gate_closed: d,reasons,safe='STOP',['보호문 열림'],0.0
        elif r.person_distance<p['stop']: d,reasons,safe='STOP',['사람이 정지 거리 안'],0.0
        else:
            safe=cmd
            if r.person_distance<p['limit']: safe=min(safe,0.3); reasons.append('사람이 제한 거리 안')
            if safe>MAX_SPEED: safe=MAX_SPEED; reasons.append('명령 속도 상한 초과')
            if safe-prev_safe>MAX_ACCEL*DT+1e-9: safe=prev_safe+MAX_ACCEL*DT; reasons.append('가속 제한')
            d='LIMIT' if reasons else 'EXECUTE'
            if not reasons: reasons=['정상 조건']
        prev_safe=safe
        rows.append({**r.to_dict(),'command_anomaly':anomaly,'decision':d,'reason':';'.join(reasons),'safe_speed':round(safe,3)})
    return pd.DataFrame(rows)

def write_chain(out,path):
    """판정 기록을 해시 체인(JSON Lines)으로 남긴다. 한 줄이라도 바뀌면 그 뒤의 해시가 모두 어긋난다."""
    prev='0'*64
    with open(path,'w',encoding='utf-8') as f:
        for i,r in enumerate(out.itertuples()):
            e={'seq':i,'timestamp':r.timestamp.isoformat(),'command_speed':r.command_speed,'safe_speed':r.safe_speed,'decision':r.decision,'reason':r.reason,'prev_hash':prev}
            e['hash']=hashlib.sha256((prev+json.dumps({k:v for k,v in e.items() if k!='prev_hash'},ensure_ascii=False,sort_keys=True)).encode()).hexdigest()
            f.write(json.dumps(e,ensure_ascii=False)+'\n'); prev=e['hash']

DECISIONS=['EXECUTE','LIMIT','STOP','SAFE_MODE']
summ=[]; results={}
for name,p in PROFILES.items():
    out=run(p); results[name]=out; out.to_csv(OUT/f'W10_{name}_decisions.csv',index=False,encoding='utf-8-sig')
    c=out.decision.value_counts(); rs=out.reason
    summ.append({'profile':name,**{d:int(c.get(d,0)) for d in DECISIONS},'interventions':int((out.decision!='EXECUTE').sum()),
                 'person_stop':int(rs.str.contains('정지 거리').sum()),'confidence_safe_mode':int(rs.str.contains('센서 신뢰').sum()),
                 'command_attack_safe_mode':int(rs.str.contains('명령 조작').sum()),'speed_cap_limited':int(rs.str.contains('속도 상한').sum()),
                 'max_command_speed':round(out.command_speed.max(),2),'max_safe_speed':round(out.safe_speed.max(),2),
                 'speed_ratio':round(out.safe_speed.sum()/out.command_speed.clip(upper=MAX_SPEED).sum(),3)})
res=pd.DataFrame(summ); res.to_csv(OUT/'W10_summary.csv',index=False,encoding='utf-8-sig')
write_chain(results['balanced'],OUT/'W10_decision_log.jsonl')
v=subprocess.run([sys.executable,'verify_log.py',str(OUT/'W10_decision_log.jsonl')],capture_output=True,text=True)
(OUT/'W10_log_verify.txt').write_text(v.stdout,encoding='utf-8')

out=results['balanced']; mp={d:i for i,d in enumerate(DECISIONS)}
plt.figure(figsize=(9,3)); plt.step(out.timestamp,out.decision.map(mp),where='post'); plt.yticks(list(mp.values()),list(mp.keys())); plt.title('balanced profile decisions',fontsize=9,loc='left'); plt.tight_layout(); plt.savefig(OUT/'W10_decisions.png',dpi=160); plt.close()
fig,axes=plt.subplots(len(results),1,figsize=(9,7),sharex=True)
for ax,(name,o) in zip(axes,results.items()):
    ax.plot(o.timestamp,o.command_speed,label='AI command',alpha=.6); ax.plot(o.timestamp,o.safe_speed,label='local safe speed'); ax.axhline(MAX_SPEED,color='red',linestyle=':',label='MAX_SPEED')
    ax.set_title(f'{name}',fontsize=9,loc='left'); ax.set_ylabel('m/s')
axes[0].legend(fontsize=8,loc='upper right'); plt.tight_layout(); plt.savefig(OUT/'W10_speed_comparison.png',dpi=160); plt.close()
print(res.to_string(index=False)); print(v.stdout.strip()); print('완료:',OUT.resolve())
