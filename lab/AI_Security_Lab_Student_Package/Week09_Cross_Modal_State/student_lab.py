from pathlib import Path
# [초보자용 사전 점검]
_REQUIRED=['data/W09_cross_modal.csv']
_missing=[x for x in _REQUIRED if not Path(x).exists()]
if _missing:
    print('[실행 중지] 필요한 파일이 없습니다.')
    [print(' -',x) for x in _missing]
    print('현재 폴더와 README_FIRST.txt를 확인하세요.')
    raise SystemExit(1)
import json
import pandas as pd
import matplotlib.pyplot as plt
OUT=Path('submission'); OUT.mkdir(exist_ok=True)
df=pd.read_csv('data/W09_cross_modal.csv',parse_dates=['timestamp'])
# [학생 수정 구역] diff: 카메라-라이다 거리 차 임계값(m), conf: 카메라 신뢰도 하한, persist: 지속 샘플 수, recovery: 복귀 확인 샘플 수
PROFILES={'sensitive':{'diff':2.0,'conf':.65,'persist':2,'recovery':4},
          'balanced': {'diff':3.0,'conf':.55,'persist':3,'recovery':5},
          'lenient':  {'diff':5.0,'conf':.45,'persist':5,'recovery':8}}
AGREE_TOL=1.5   # 두 센서가 '일치'한다고 볼 거리 차(레이더 잡음을 고려한 값)

def suspect(r,p):
    """세 센서를 서로 비교해 어느 센서가 이상한지 추정한다(원인이 고장인지 공격인지는 이것만으로 알 수 없다)."""
    cl=abs(r.camera_distance-r.lidar_distance); cr=abs(r.camera_distance-r.radar_distance); lr=abs(r.lidar_distance-r.radar_distance)
    if r.camera_confidence<p['conf']:
        return 'camera(low_confidence)' if lr<=AGREE_TOL else 'unknown(camera_low_conf+lidar_radar_disagree)'
    if cl<=p['diff']: return ''
    if cr<=AGREE_TOL and lr>AGREE_TOL: return 'lidar(outlier_vs_camera_radar)'
    if lr<=AGREE_TOL and cr>AGREE_TOL: return 'camera(outlier_vs_lidar_radar)'
    return 'unknown(no_majority)'
def fused(r,s):
    """이상 센서를 뺀 나머지의 중앙값을 계획·제어에 넘길 거리로 쓴다."""
    vals={'camera':r.camera_distance,'lidar':r.lidar_distance,'radar':r.radar_distance}
    if s.startswith('camera'): vals.pop('camera')
    elif s.startswith('lidar'): vals.pop('lidar')
    elif s.startswith('unknown'): return float('nan')    # 다수결 불가: 신뢰할 거리 없음
    return float(pd.Series(list(vals.values())).median())

MAX_DEGRADED=50   # 기능 저하(센서 하나를 빼고 운행) 상태를 허용하는 최대 샘플 수(5초)

def simulate(p):
    """상태 전이 규칙
    - 이상 1회: WARNING / 이상 persist회 연속이고 나머지 두 센서가 일치: DEGRADED(이상 센서를 빼고 감속 운행)
    - 신뢰할 다수 센서가 없음(unknown) persist회 연속, 또는 DEGRADED가 MAX_DEGRADED를 넘김: SAFE_STOP(최소 위험 상태)
    - 해제는 한 단계씩(DEGRADED→WARNING→NORMAL), SAFE_STOP 해제는 연속 정상 + 수동 재개 승인 후 RECOVERY_CHECK를 거친다."""
    state='NORMAL'; bad=good=unk=deg=0; out=[]; events=[]
    for _,r in df.iterrows():
        diff=abs(r.camera_distance-r.lidar_distance)
        s=suspect(r,p); abnormal=s!=''
        if abnormal: bad+=1; good=0
        else: good+=1; bad=0
        unk=unk+1 if s.startswith('unknown') else 0
        deg=deg+1 if state=='DEGRADED' else 0
        prev=state
        approved=str(r.manual_resume_approved).strip().lower() in {'true','1','yes'}
        if state in {'NORMAL','WARNING','DEGRADED'} and (unk>=p['persist'] or deg>=MAX_DEGRADED): state='SAFE_STOP'
        elif state=='NORMAL' and bad>=1: state='WARNING'
        elif state=='WARNING' and bad>=p['persist']: state='DEGRADED'
        elif state=='WARNING' and good>=p['persist']: state='NORMAL'          # 일시적 불일치가 사라지면 경고 해제
        elif state=='DEGRADED' and good>=p['persist']: state='WARNING'       # 기능 저하는 한 단계씩 해제
        elif state=='SAFE_STOP' and good>=p['recovery'] and approved: state='RECOVERY_CHECK'; good=0  # 승인 이후 구간만 복귀 검증에 센다
        elif state=='RECOVERY_CHECK' and abnormal: state='SAFE_STOP'          # 복귀 확인 중 이상이 다시 나오면 안전 정지로 되돌림
        elif state=='RECOVERY_CHECK' and good>=p['recovery']: state='NORMAL'  # 승인 후 연속 정상 recovery회 확인 뒤 복귀
        if state!=prev: events.append({'timestamp':r.timestamp.isoformat(),'from':prev,'to':state,'camera_lidar_diff':round(float(diff),3),
                                       'camera_confidence':float(r.camera_confidence),'suspected_sensor':s,'manual_resume_approved':approved})
        out.append({'timestamp':r.timestamp,'camera_lidar_diff':round(diff,3),'camera_confidence':r.camera_confidence,'abnormal':abnormal,
                    'suspected_sensor':s,'fused_distance':round(fused(r,s),3),'state':state})
    return pd.DataFrame(out),events
def first_time(events,to):
    return next((e['timestamp'] for e in events if e['to']==to),'')
summ=[]; results={}
for name,p in PROFILES.items():
    out,events=simulate(p); results[name]=out
    out.to_csv(OUT/f'W09_{name}_states.csv',index=False,encoding='utf-8-sig')
    (OUT/f'W09_{name}_events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
    ab=out[out.abnormal]
    summ.append({'profile':name,'warning_or_higher':int((out.state!='NORMAL').sum()),'degraded_samples':int((out.state=='DEGRADED').sum()),'safe_stop_samples':int((out.state=='SAFE_STOP').sum()),
                 'transitions':len(events),'warning_episodes':sum(1 for e in events if e['from']=='NORMAL' and e['to']=='WARNING'),
                 'abnormal_camera':int(ab.suspected_sensor.str.startswith('camera').sum()),'abnormal_lidar':int(ab.suspected_sensor.str.startswith('lidar').sum()),
                 'abnormal_unknown':int(ab.suspected_sensor.str.startswith('unknown').sum()),
                 'first_warning':first_time(events,'WARNING'),'first_degraded':first_time(events,'DEGRADED'),'first_safe_stop':first_time(events,'SAFE_STOP'),
                 'recovery_check_start':first_time(events,'RECOVERY_CHECK'),'recovery_check_samples':int((out.state=='RECOVERY_CHECK').sum()),
                 'normal_restored':next((e['timestamp'] for e in events if e['from']=='RECOVERY_CHECK' and e['to']=='NORMAL'),'')})
res=pd.DataFrame(summ); res.to_csv(OUT/'W09_summary.csv',index=False,encoding='utf-8-sig')
fig,ax=plt.subplots(2,1,figsize=(9,6),sharex=True)
ax[0].plot(df.timestamp,df.camera_distance,label='camera'); ax[0].plot(df.timestamp,df.lidar_distance,label='lidar'); ax[0].plot(df.timestamp,df.radar_distance,label='radar',alpha=.6)
ax[0].set_ylabel('distance (m)'); ax[0].legend(fontsize=8); ax[0].set_title('three sensors',fontsize=9,loc='left')
ax[1].plot(df.timestamp,(df.camera_distance-df.lidar_distance).abs(),label='|camera-lidar|',color='k')
for (name,p),ls in zip(PROFILES.items(),[':','--','-.']): ax[1].axhline(p['diff'],linestyle=ls,color='gray',label=f'{name} threshold ({p["diff"]})')
a2=ax[1].twinx(); a2.plot(df.timestamp,df.camera_confidence,color='tab:red',alpha=.5); a2.set_ylabel('camera confidence',color='tab:red')
ax[1].set_ylabel('difference (m)'); ax[1].legend(fontsize=7,loc='upper left'); plt.tight_layout(); plt.savefig(OUT/'W09_difference.png',dpi=160); plt.close()
state_map={'NORMAL':0,'RECOVERY_CHECK':1,'WARNING':2,'DEGRADED':3,'SAFE_STOP':4}
fig,axes=plt.subplots(len(PROFILES),1,figsize=(9,6),sharex=True)
for ax_,(name,o) in zip(axes,results.items()):
    ax_.step(o.timestamp,o.state.map(state_map),where='post'); ax_.set_yticks(list(state_map.values())); ax_.set_yticklabels(list(state_map.keys()),fontsize=7); ax_.set_title(name,fontsize=9,loc='left')
plt.tight_layout(); plt.savefig(OUT/'W09_state_transition.png',dpi=160); plt.close()
print(res.to_string(index=False)); print('완료:',OUT.resolve())
