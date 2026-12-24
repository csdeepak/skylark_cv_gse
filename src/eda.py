"""Data facts that decide the validation split. Prints tables only; no evaluation images are viewed."""
import pandas as pd, numpy as np
from PIL import Image
S=['Not Started','Auguring','Piling','Piling Cap','Rafter','Bracing','Purlin','Module Completed']
d=pd.read_csv('data/development/observations.csv'); e=pd.read_csv('data/evaluation-inputs/observations.csv')
t=pd.read_csv('data/evaluation-inputs/targets.csv').observation_id
R={s:i for i,s in enumerate(S)}; d['y']=d.stage.map(R); e['y']=e.stage.map(R)
T=e[e.observation_id.isin(t)]; H=e[e.stage.notna()]
print('dev',len(d),'eval',len(e),'targets',len(T),'blank',e.stage.isna().sum())
print(pd.DataFrame({'dev':d.stage.value_counts(),'evalhist':H.stage.value_counts()}).reindex(S))
for c in ['site_id','region_id','table_id','survey_id']:
    print(c,'dev',d[c].nunique(),'targets',T[c].nunique(),'shared',len(set(d[c])&set(T[c])),'targets in shared',T[c].isin(d[c]).sum())
print('dev site x stage\n',pd.crosstab(d.site_id.str[:6],d.stage)[S]); print('target per site\n',T.site_id.str[:6].value_counts())
print('evalhist site x stage\n',pd.crosstab(H.site_id.str[:6],H.stage).reindex(columns=S,fill_value=0))
print('obs/table dev',d.groupby('table_id').size().value_counts().sort_index().to_dict())
for n,x in (('dev',d),('targets',T)):
    print(n,'has prev',x.previous_observation_id.notna().mean().round(3),x.gap_category.value_counts(dropna=False).to_dict(), 'survey_index',x.survey_index.value_counts().sort_index().to_dict())
a=pd.concat([d,e]).drop_duplicates('observation_id').set_index('observation_id').y
p=d[d.previous_observation_id.notna()].copy(); p['py']=p.previous_observation_id.map(a)
print('dev transitions prev->cur\n',pd.crosstab(p.py,p.y)); print('same',(p.py==p.y).mean(),'backward',(p.y<p.py).mean())
print('targets with labelled prev',T.previous_observation_id.map(a).notna().sum()); print('prev stage of targets',T.previous_observation_id.map(a).value_counts().sort_index().to_dict())
r=[]
for x in d.sample(400,random_state=0).itertuples():
    im=Image.open('data/development/'+x.image_path); m=np.array(Image.open('data/development/'+x.mask_path).convert('L'))>0
    r.append((*im.size,im.mode,m.mean()))
r=pd.DataFrame(r,columns=['w','h','mode','maskfrac']); print(r.describe().round(2)); print(r['mode'].value_counts().to_dict(), r.groupby(['w','h']).size().sort_values().tail(5).to_dict())
