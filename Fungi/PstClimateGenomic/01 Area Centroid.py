# Task: Suitable-area totals and centroid displacements
# Input: archived result tables under the project data root
# Output: QC tables and figures in the output directory
# Run: python 01_area_centroid.py [output_dir]; set env PST_ROOT to the data root

from pathlib import Path
import os
import sys
deps = Path(__file__).resolve().parents[1] / 'pydeps'
if deps.is_dir():
    sys.path.insert(0, str(deps))
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root = Path(os.environ.get('PST_ROOT', '.'))
out = Path(sys.argv[1]) if len(sys.argv)>1 else Path('review_output/python') / Path(__file__).stem
out.mkdir(exist_ok=True, parents=True)

tab = root/'Suitable region/local_gis_editable/outputs/tables_equal_area_5km'
a = pd.read_csv(tab/'province_area_by_suitability_class_km2_equal_area_5km.csv')
z = pd.read_csv(tab/'high_suitability_centroid_and_shift_equal_area_5km.csv')
keys = ['scenario','map_type']
if a.duplicated(keys+['province_id','class']).any() or not a['class'].isin(range(1,5)).all():
    raise ValueError('Check class codes or duplicate rows')
if not np.isfinite(a.area_km2).all() or (a.area_km2<0).any():
    raise ValueError('Invalid area')
tot = a.groupby(keys+['class'],as_index=False).area_km2.sum()
base = z.loc[z.scenario=='current',['map_type','longitude','latitude']]
d = z.merge(base,on='map_type',suffixes=('','0'),validate='many_to_one')
lat, lat0, delta = np.radians([d.latitude,d.latitude0,d.longitude-d.longitude0])
h = np.sin((lat-lat0)/2)**2 + np.cos(lat)*np.cos(lat0)*np.sin(delta/2)**2
d['km'] = 2*6371.0088*np.arcsin(np.sqrt(np.clip(h,0,1)))
v = tot[tot['class']==4].merge(d,on=keys,validate='one_to_one')
if len(v)!=15 or len(tot)!=60:
    raise ValueError('Incomplete scenarios')
np.testing.assert_allclose(v.area_km2,v.area_basis_km2,atol=1e-5,rtol=0,equal_nan=False)
np.testing.assert_allclose(v.km,v.shift_from_current_km,atol=1e-5,rtol=0,equal_nan=False)
tot.to_csv(out/'area_by_class.csv',index=False)
v[keys+['km','shift_from_current_km']].to_csv(out/'shift_check.csv',index=False)
fig,axes=plt.subplots(3,1,figsize=(11,8),layout='constrained')
for ax,m in zip(axes,['summer','winter','overlap']):
    t=tot[tot.map_type==m].pivot(index='scenario',columns='class',values='area_km2')
    ax.bar(t.index,t[3],color='#B4D9DB',label='Medium')
    ax.bar(t.index,t[4],bottom=t[3],color='#245577',label='High')
    ax.set(title=m,ylabel='Area (km²)')
    ax.tick_params(axis='x',labelsize=8)
    ax.legend(loc='upper left',bbox_to_anchor=(1,1))
fig.savefig(out/'areas.pdf')
