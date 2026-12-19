# Task: Wind-resistance MRM coefficients
# Input: archived result tables under the project data root
# Output: QC tables and figures in the output directory
# Run: python 03_wind_MRM.py [output_dir]; set env PST_ROOT to the data root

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

co=pd.read_csv(root/'mrm_analysis/output/figures/fst_geo_wind850_host_coefficients_source_data.csv')
if len(co)!=3 or not np.isfinite(co.beta).all() or not co.p.between(0,1).all():
    raise ValueError('Invalid coefficient table')
fig,ax=plt.subplots(figsize=(8,4),layout='constrained')
ax.axvline(0,ls='--',color='gray')
ax.hlines(co.term,0,co.beta,color='black')
ax.scatter(co.beta,co.term,color='black')
ax.set_xlabel('Standardized coefficient')
fig.savefig(out/'MRM.pdf')
