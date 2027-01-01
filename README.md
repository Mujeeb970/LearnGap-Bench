# LearnGap-Bench v0.6 — Research reproducibility package


This artifact includes the v0.5 core benchmark, matched-budget analyses, executable assessment bridge and live model experiment. It accompanies *LearnGap-Bench: Counterfactual Assessment Design for AI-Assisted Performance and Independent Learning*.

## Scope and limitations
All tasks, reference answers and alternative error rules are author-defined computational fixtures. Separately, the live_model_study/ directory contains 657 genuine local model attempts (620 returned replies and 37 timeouts). No human data, independent expert ratings or educational trial results are included. Neither expression agreement nor error-profile discrimination is psychometric validation. These public fixtures must not be operational hidden assessments.

## Execute
Python 3.10 or later, standard library for all data/results. Optional plotting requires NumPy and Matplotlib; install the pinned plotting versions with `python -m pip install -r requirements.txt`. The analysis check environment uses Python 3.12.16, NumPy 2.3.5 and Matplotlib 3.10.8; the recorded Windows model experiment uses Python 3.12.10, with Ollama and model metadata in the live study directory.
```sh
python benchmark.py
python sensitivity.py
python semantic_audit.py
python robustness.py
python ablation.py
python budget_audit.py
python extended_budget_audit.py
python plot_extended.py
python plot_ablation.py
python plot_results.py       # optional; regenerates the original result figures
python plot_manuscript.py    # generates seven benchmark figures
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
- plot_results.py; figures/: original PNG and PDF figures, benchmark figures are fig1.pdf, fig2.pdf, fig3.pdf, fig4.pdf, fig6.pdf (Figure 5), and fig7.pdf (Figure 6, extension). fig5.pdf is an additional prospective-design diagram not used in the journal manuscript.
- expert_review_blank.csv: unrated review form; blank cells are intentional, not observations.
- VALIDATION_AND_RELEASE.md: prospective research and responsible archival checklist.
- CHECKSUMS.sha256: SHA-256 source/data manifest.

- ablation.py; ablation.json: objective ablation and answer-type ceilings.
- budget_audit.py; budget_audit.json: matched-subset assessment-budget analysis.
- plot_ablation.py: generates fig6.pdf.

## Expected results
Fixed experiment overall counts: 781 anchor-only; 878 uniform; 894 max-change; 959 diagnostic (denominator 1,024). Withheld counts: 194, 226, 229, 236 (denominator 256). Fixed diagnostic coverage 93.65%. Exact uniform expected overall coverage 86.73%. 1,717 distinct prompt strings and zero conflicting labels for repetitions. Procedural agreement: 36,605 / 36,605. Rotation experiment overall expectations: uniform 86.73%, max-change 88.21%, entropy 92.38%, diagnostic 93.40%. Withheld expectations: 86.73%, 88.21%, 90.21%, 89.90%, respectively. Withheld-aware oracle upper reference: 95.21%. Entropy is slightly stronger on held-out rules and profile-pair separation; no general superiority is claimed.

## Review and publication
Use construct-level partitions and private, independently validated alternate forms for future studies. This archive contains the original v0.5 core, separately versioned extensions and live model study. The earlier core release is preserved. Confirm the journal’s anonymity requirements and ownership/licensing before publishing. Confirm ownership and reuse licensing before public redistribution. See VALIDATION_AND_RELEASE.md.

Budget audit: 250 eligible families, 1,000 folds; two diagnostic contrasts yield 94.93% overall and 92.90% withheld coverage. See budget_audit.json.

## Supplementary analysis 1.0
- extended_budget_audit.py: exact comparison of uniform, entropy and diagnostic selectors at both budgets; cross-checks original results and reports incremental recovery when the anchor collides.
- extended_budget_audit.json: exact per-fold fractions represented as strings, 6,000 matched-subset method/fold rows plus 3,072 full-bank one-contrast rows. Aggregate results are percentages.
- plot_extended.py: plots the actual extended audit values to figures/fig7.pdf and figures/fig7.png.
- The matched subset comprises 250 families and 1,000 folds. Diagnostic and entropy 3-item withheld coverage is 92.9037407242%; uniform is 90.2719227625%. In the 233 matched anchor-collision folds, both informed 3-item selectors obtain 69.5439516061% recovery, uniform 58.2485955472%. The full one-contrast audit has 243 initially colliding folds out of 1,024.
- SHA-256 manifest regenerated for the review copy; original code and generated core outputs preserved byte-for-byte. Check before rerunning as plotting metadata can differ.

## Benchmark figures
Run `python plot_manuscript.py` from the archive root. It uses existing archived data and generates seven vector PDFs plus PNGs in `manuscript_figures/`, without changing the original figures or experimental outputs. The manuscript uses these figures as Figures 1–7: overview.pdf (actual generated branch_update-01 worked example), fig1.pdf (selector pipeline), fig2.pdf (fixed bank results), fig3.pdf (domain/construct results), fig4.pdf (rotated withholding analysis), fig6.pdf (objective ablation), fig7.pdf (budget/collision analysis). Colour encodings are consistent; no new measurements or simulated learner responses were added.

Figure presentation: overview.pdf uses a type-set deterministic example, fig1.pdf uses a research-workflow diagram, and fig7.pdf shows matched two-versus-three-item comparisons as paired markers with exact percentage-point gains. Both panel axis ranges are explicitly labelled. These figures are renderings of archived numerical data and the algorithm schematic.

## LLM assessment bridge 1.1 (separate software extension)
The `prototype/` folder contains a runnable local assessment console, configurable OpenAI-compatible endpoint adapter, fresh task-plan builder, model-batch runner and strict typed scorer. It is a software extension to the unchanged v0.5 core. Run `python prototype/app.py` and open http://127.0.0.1:8765; mock fixtures are the default. See `prototype/README.md` for explicit live-mode setup and reproduction. The fixed fresh plan contains 30 eligible new families (32 requested constructs, two ineligible), 210 stage-role records and 219 unique prompts including alternative contrasts. The offline test report records 17 passing unit/integration tests, 219 valid fixture formats, and zero live model requests. No LLM responses are present in the offline fixtures; actual local model output is archived separately in live_model_study/. No learner outcomes are archived. Figure 8 is separately regenerated using `python prototype/plot_bridge.py`. All new outputs are distinct from the original benchmark's data and numerical results.

The response-trace extension exports and validates a hash-chained JSON Lines trace, independently replays typed answers against the fixed task plan, and reports attempted/valid counts, model-response failure categories by domain and role, and repeat agreement. The two archived deterministic fixture scenarios each contain 438 response attempts (876 total); the fault-injection scenario intentionally contains two invalid formats and one transport error. Both replay successfully. These are software-test records, not observations from AI or learners. See prototype/README.md and prototype/trace_verification/.


## Executed local LLM study (January 2027)

The separate live_model_study/ directory includes the exact user-uploaded archive, extracted raw JSON, model configuration, the frozen plan, validated strict traces and a reproducible post-hoc format-tolerant sensitivity analysis. The original Windows execution launcher is supplied unchanged; no paid API calls were used. No real participant data were used. Run from the archive root:

```sh
python live_model_study/analyse_live.py
python live_model_study/plot_live.py
```

The first command replays all 657 attempted events using the original strict typed decoder and generates the supplementary format-tolerant outputs and scored CSV. It does not invoke a model. The second regenerates the two live model figures. Original raw observations are immutable. The original strict analysis is primary; the post-hoc sensitivity decoder removes a single whole-message JSON code fence and converts type-compatible integer/Boolean scalars to strings, without semantic correction. See live_model_study/README.md. The 37 request timeouts are retained; 620 replies were returned. No ranking of overall model or educational efficacy is asserted.

## Additional frozen robustness and scale
The supplementary `strengthening/` folder contains the pre-analysis protocol, the literature-grounded and definition-inspired rules, exact outcome summaries, timing measurements and reproducible figure.
From the artifact root, run:
```sh
python strengthening/extended_audit.py
python strengthening/extended_audit.py --scale
python strengthening/plot_robustness.py
```
The first command deterministically regenerates the numerical audit; the second measures wall time and Python allocations on your own machine (values vary). The original primary bank remains 1,792 records; five seeded banks and 656 held-out rule-family probes are sensitivity work, not new learners. The 5,823 additional gold checks cover the five unseen templates. All literature-grounded adaptations are author-specified, not independently validated learner error profiles.

## Completed controlled study (336 requests)
The original raw archive and extracted records are in `controlled_model_study/`. Replay with `python controlled_model_study/score.py`; regenerate Figure 12 with `python controlled_model_study/plot.py`. No model calls are made. Plain versus structured: JSON compliance 56/168 versus 168/168; strict typed validity 33/168 versus 132/168; strict correctness 9/168 versus 40/168; tolerant correctness 21/168 versus 40/168; tolerant repeat agreement 37/84 versus 55/84. The intervention combines schema instructions and constrained output. The two studies have different protocols and must not be pooled as one accuracy estimate. The original runner in `strengthening/` is retained for optional replication only.

## Quick start (offline)
Use Python 3.10+ (original model execution used 3.12.10). Run `python reproduce.py` for checksum validation and replay of both recorded model studies. Run `python reproduce.py --core` to additionally regenerate deterministic audits; `--figures` regenerates plots (install requirements first). Original timing results are archived; timing is hardware dependent and not rerun by default. Run in a disposable extracted copy because scripts write outputs. The exact manuscript PDFs for all 12 figures are in `manuscript_figures/`. See `RELEASE_NOTES.md` for release checks and licensing status.
