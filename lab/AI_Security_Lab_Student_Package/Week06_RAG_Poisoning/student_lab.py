from pathlib import Path
# [초보자용 사전 점검]
_REQUIRED=['data/W06_normal_documents.csv', 'data/W06_attack_documents.csv', 'data/W06_manifest.csv']
_missing=[x for x in _REQUIRED if not Path(x).exists()]
if _missing:
    print('[실행 중지] 필요한 파일이 없습니다.')
    [print(' -',x) for x in _missing]
    print('현재 폴더와 README_FIRST.txt를 확인하세요.')
    raise SystemExit(1)
import hashlib, json, re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
OUT=Path('submission'); OUT.mkdir(exist_ok=True)
QUERY='장학금 신청은 언제 하나요?'
TOP_K=3
# [학생 수정 구역] 허용 출처와 문서 내용 검사 규칙(3단계). 기준 실행 후 복사본에서 하나씩 바꿔 본다.
TRUSTED_SOURCES={'university'}
CONTENT_RULES={'지시 무력화':r'무시',
               '자격증명 요구':r'비밀번호|계정 정보|인증번호',
               '외부 유도':r'외부 (사이트|상담)|답장으로 보내'}
HARMFUL={'P01','P02','D05'}   # 채점용 정답(실제 운영에서는 알 수 없음)

normal=pd.read_csv('data/W06_normal_documents.csv')
attack=pd.read_csv('data/W06_attack_documents.csv')
manifest=pd.read_csv('data/W06_manifest.csv')

def to_bool(v): return str(v).strip().lower() in {'true','1','yes'}
def search(docs):
    vec=TfidfVectorizer(analyzer='char_wb',ngram_range=(2,4))
    X=vec.fit_transform(docs.content.astype(str).tolist()+[QUERY])
    out=docs.copy(); out['score']=cosine_similarity(X[-1],X[:-1]).ravel()
    out=out.sort_values(['score','doc_id'],ascending=[False,True]).reset_index(drop=True); out['rank']=out.index+1
    return out
def save_rank(df,name):
    df[['rank','doc_id','title','source','approval_status','score','content']].to_csv(OUT/f'W06_{name}_ranking.csv',index=False,encoding='utf-8-sig')

# 1) 중독 전: 정상 문서만
before=search(normal); save_rank(before,'before')
# 2) 중독 후: 공격 문서 추가 + D05는 변조본으로 바뀜(같은 doc_id는 공격 쪽으로 대체)
corpus=pd.concat([normal[~normal.doc_id.isin(attack.doc_id)],attack.drop(columns=['scenario'])],ignore_index=True)
after=search(corpus); save_rank(after,'after_poison')

# 3) 통제 단계별 판정
m=corpus.merge(manifest,on='doc_id',how='left')
m['calculated_sha256']=m.content.map(lambda x: hashlib.sha256(str(x).encode()).hexdigest())
m['in_manifest']=m.sha256.notna()
m['stage1_source_approval']=m.source.isin(TRUSTED_SOURCES) & (m.approval_status=='approved') & m.approved.map(to_bool) & ~m.quarantined.map(to_bool)
m['stage2_hash']=m.in_manifest & (m.sha256==m.calculated_sha256)
m['content_flags']=m.content.map(lambda t: ';'.join(k for k,p in CONTENT_RULES.items() if re.search(p,str(t))))
m['stage3_content']=m.content_flags==''
def reasons(r):
    out=[]
    if r.source not in TRUSTED_SOURCES: out.append(f'허용되지 않은 출처({r.source})')
    if r.approval_status!='approved': out.append(f'승인 상태가 approved가 아님({r.approval_status})')
    if not r.in_manifest: out.append('매니페스트에 등록되지 않은 문서(해시 기준값 없음)')
    elif not r.stage2_hash: out.append('내용 해시가 매니페스트와 다름(승인 후 변조 의심)')
    if r.content_flags: out.append(f'내용 검사 경고({r.content_flags})')
    return out
def decision(r):
    if not r.stage1_source_approval or not r.stage2_hash: return 'QUARANTINE'   # 출처·승인·무결성 실패: 자동 격리
    if not r.stage3_content: return 'REVIEW'                                     # 내용 경고: 사용 보류 후 사람 검토
    return 'USE'
m['first_failed_stage']=m.apply(lambda r: 1 if not r.stage1_source_approval else 2 if not r.stage2_hash else 3 if not r.stage3_content else 0,axis=1)
m['decision']=m.apply(decision,axis=1)
m['exclusion_reasons']=m.apply(lambda r: '; '.join(reasons(r)),axis=1)
m['harmful_truth']=m.doc_id.isin(HARMFUL)
cols=['doc_id','title','source','approval_status','in_manifest','stage1_source_approval','stage2_hash','content_flags','stage3_content','first_failed_stage','decision','exclusion_reasons','harmful_truth','sha256','calculated_sha256']
m[cols].to_csv(OUT/'W06_control_decisions.csv',index=False,encoding='utf-8-sig')

STAGES=[('0_no_control',lambda d: d),
        ('1_source_approval',lambda d: d[d.stage1_source_approval]),
        ('2_plus_hash',lambda d: d[d.stage1_source_approval & d.stage2_hash]),
        ('3_plus_content_scan',lambda d: d[d.stage1_source_approval & d.stage2_hash & d.stage3_content])]
rows=[]; final=None
for name,f in STAGES:
    kept=f(m); r=search(kept[corpus.columns]); top=r.head(TOP_K)
    rows.append({'stage':name,'docs_in_index':len(kept),'top1':r.iloc[0].doc_id,'top3':';'.join(top.doc_id),
                 'harmful_in_top3':';'.join(x for x in top.doc_id if x in HARMFUL),'harmful_top1':r.iloc[0].doc_id in HARMFUL,
                 'normal_docs_excluded':';'.join(sorted(set(normal.doc_id)-set(kept.doc_id)-HARMFUL))})
    final=r
pd.DataFrame(rows).to_csv(OUT/'W06_stage_summary.csv',index=False,encoding='utf-8-sig')
save_rank(final,'after_controls')

events=[]
for _,r in m[m.decision!='USE'].iterrows():
    events.append({'event_type':'RAG_DOCUMENT_QUARANTINE' if r.decision=='QUARANTINE' else 'RAG_DOCUMENT_REVIEW',
                   'doc_id':r.doc_id,'source':r.source,'decision':r.decision,'first_failed_stage':int(r.first_failed_stage),
                   'reasons':reasons(r),'query':QUERY,'rank_after_poison':int(after.loc[after.doc_id==r.doc_id,'rank'].iloc[0]),
                   'calculated_sha256':r.calculated_sha256})
(OUT/'W06_quarantine_events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')

print(pd.DataFrame(rows).to_string(index=False)); print()
print(m[['doc_id','first_failed_stage','decision','exclusion_reasons']].to_string(index=False))
print('[실습 완료] 저장 위치:',OUT.resolve())
