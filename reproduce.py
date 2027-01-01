"""Offline replay; never calls a model."""
import argparse, hashlib, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser(); p.add_argument('--core',action='store_true'); p.add_argument('--figures',action='store_true'); a=p.parse_args()
for line in (root/'CHECKSUMS.sha256').read_text().splitlines():
    digest,name=line.split('  ',1)
    if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest: raise SystemExit('Checksum mismatch: '+name)
print('Archive checksums verified',flush=True)
def run(name): subprocess.run([sys.executable,str(root/name)],cwd=root,check=True)
if a.core:
    for name in ['benchmark.py','sensitivity.py','semantic_audit.py','robustness.py','ablation.py','budget_audit.py','extended_budget_audit.py','strengthening/extended_audit.py']: run(name)
for name in ['live_model_study/analyse_live.py','controlled_model_study/score.py']: run(name)
if a.figures:
    for name in ['plot_results.py','plot_ablation.py','plot_extended.py','plot_manuscript.py','figure_sources/plot_overview.py','prototype/plot_bridge.py','strengthening/plot_robustness.py','live_model_study/plot_live.py','controlled_model_study/plot.py']: run(name)
    import shutil
    shutil.copyfile(root/'strengthening/robustness_extension.pdf',root/'manuscript_figures/robustness_extension.pdf')
print('Offline replay complete')
