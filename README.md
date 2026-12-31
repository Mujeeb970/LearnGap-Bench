# LearnGap-Bench v0.5 — Journal reproducibility artifact

Author: Mujeeb Ur Rehman, School of Computer Science and Informatics, De Montfort University, Leicester, United Kingdom.

This revision includes objective ablation, answer-type ceiling analysis and assessment-budget sensitivity analysis. It accompanies *LearnGap-Bench: Counterfactual Assessment Design for AI-Assisted Performance and Independent Learning*.

## Scope and limitations
All tasks, reference answers and alternative error rules are author-defined computational fixtures. No human data, actual LLM responses, independent expert ratings or educational trial results are included. Neither expression agreement nor error-profile discrimination is psychometric validation. These public fixtures must not be operational hidden assessments.

## Execute
Python 3.10 or later, standard library for all data/results. Optional plotting requires NumPy and Matplotlib.
```sh
python benchmark.py
python sensitivity.py
python semantic_audit.py
python robustness.py
python ablation.py
python budget_audit.py
python plot_ablation.py
python plot_results.py       # optional; regenerates the publication result figures
```
The first command recreates the fixed generated bank and seeded comparator outcomes with seed 20261231. The sensitivity script computes exact uniform expectation and a prompt repetition audit. The procedural audit checks every admissible parameter assignment from the defined template ranges. The robustness experiment computes exact tied-optimum expectations with each of four rules withheld once for each family. The figures are generated from actual archived results. For consistent recreation, use the archived code and record Python and package versions. `sha256sum -c CHECKSUMS.sha256` validates source/data files (plots are separately provided; rendered PDFs may include changing metadata).

## Data dictionary and files
- benchmark.py; constructs.json: 32 templates, fixed expressions and four alternative error rules (three design rules and the fourth audit rule in the fixed experiment).
- tasks.jsonl: 1,792 records, 256 families, seven roles; each row includes ID, construct, domain, role, parameters, rendered prompt, gold answer and type.
- candidate_choices.jsonl: anchor, candidate count and selected counterfactual parameter vectors.
- stress_tests.jsonl: per-family fixed comparator outcomes for one-item anchor and three two-item methods.
- results.json: fixed aggregate results, by-domain values, structural checks, descriptive template-bootstrap intervals and data digests.
- sensitivity.py; sensitivity.json: exact uniform expectation and repeated-prompt audit.
- semantic_audit.py; semantic_audit.json: separate procedural checks on all 36,605 valid parameter assignments. These checks are author-coded, not expert judgments.
- robustness.py; robustness.csv; robustness.json: exact leave-one-rule-out experiment (1,024 family–rule folds; 4,543 candidate contrasts across the 256 anchors). CSV metrics are exact expected proportions represented as fractions; the JSON aggregate reports percentages. Each method is two-item matched; the oracle is a withheld-aware ceiling, not a usable competing selector.
- plot_results.py; figures/: publication-quality PNG and PDF figures, journal figures are fig1.pdf, fig2.pdf, fig3.pdf, fig4.pdf and fig6.pdf (the latter is Figure 5 in the paper). fig5.pdf is an additional prospective-design diagram not used in the journal manuscript.
- expert_review_blank.csv: unrated review form; blank cells are intentional, not observations.
- VALIDATION_AND_RELEASE.md: prospective research and responsible archival checklist.
- CHECKSUMS.sha256: SHA-256 source/data manifest.

- ablation.py; ablation.json: objective ablation and answer-type ceilings.
- budget_audit.py; budget_audit.json: matched-subset assessment-budget analysis.
- plot_ablation.py: generates fig6.pdf.

## Expected results
Fixed experiment overall counts: 781 anchor-only; 878 uniform; 894 max-change; 959 diagnostic (denominator 1,024). Withheld counts: 194, 226, 229, 236 (denominator 256). Fixed diagnostic coverage 93.65%. Exact uniform expected overall coverage 86.73%. 1,717 distinct prompt strings and zero conflicting labels for repetitions. Procedural agreement: 36,605 / 36,605. Rotation experiment overall expectations: uniform 86.73%, max-change 88.21%, entropy 92.38%, diagnostic 93.40%. Withheld expectations: 86.73%, 88.21%, 90.21%, 89.90%, respectively. Withheld-aware oracle upper reference: 95.21%. Entropy is slightly stronger on held-out rules and profile-pair separation; no general superiority is claimed.

## Review and publication
Use construct-level partitions and private, independently validated alternate forms for future studies. This package is prepared for public deposition alongside the journal manuscript. No DOI has yet been assigned. Confirm ownership and reuse licensing before deposition. See VALIDATION_AND_RELEASE.md.

Budget audit: 250 eligible families, 1,000 folds; two diagnostic contrasts yield 94.93% overall and 92.90% withheld coverage. See budget_audit.json.
