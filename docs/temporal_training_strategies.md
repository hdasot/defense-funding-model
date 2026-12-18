# Training strategy registry | Phase 5B.1

The [protocol](../configs/phase5b1.md) limits new funding fits to 120. Retain the annual 4A M3 ridge C=.1 and M5 Elastic Net C=.1 with L1 fraction .5, plus the [5A](nonlinear_modeling_methodology.md) M20 and M22 C settings. Annual linear controls differ from the older fixed-validation row-weighted settings. Fixed estimators score 2017 and 2018 separately without refitting. Position has only fixed predictions. Expanding models refit annually. A fixed model trained through June 2014 is ineligible to score January 2016 under the strict maturity rule.

Annual training ends June 2013, June 2014 and June 2015 respectively. Use age in months from the latest training origin. Require the 30-month deadline strictly before assessment. Include age below window length, never future cohort frequencies or assessment labels. Fit imputation, missing indicators and scaling where needed on the retained observations. Tree inputs keep the enclosing training fold's branch schema, so unused branch columns in short windows can be constant. The approved dynamic bank remains available over the original history.

|Label|Definition|
|---|---|
|expand|All mature observations with inverse within-training firm frequency, cached annual baselines|
|roll24/36/48/60|Most recent complete months with inverse frequency recomputed in the window|
|half12/24/36/60|Observation weight 2 raised to minus age divided by half-life|
|firm24|Inverse firm frequency times 24-month decay, so older firms receive less total mass|
|component|Start with inverse firm frequency and divide by each broad department group's total training mass|
|row|Supplementary no-decay unit-weight control to distinguish age effects from relaxing company balance|

Normalize weights to mean one. Kish ESS equals squared total weight divided by sum of squared weights. This describes concentration, not independent firms. A design needs 24 months, two classes and ESS at least 200. These feasibility gates do not guarantee power. No full 60-month window exists. Rolling 36 months supports two years, 48 months only one. No truncated substitute is scored.

The primary matrix has 108 model-year records including 12 reused baselines. After the initial comparisons, the need to isolate the weighting change motivated a supplementary control with 12 records using the same settings, reusing four 2017 fits. This adds eight fits for 104 new fits overall. No other search. The control is explanatory and cannot be promoted on these results.

First appearance is evaluated once per firm. Other probability panels use equal firm mass or unit observation weight. Unseen is relative to each actual window so membership can differ. Primary monthly screening uses a ceiling tenth and fractional boundary ties. Average monthly precision and within-month lift equally. Omit undefined lift when no events exist. Emerging monitoring excludes prior picks within each annual run and averages 100 seeded tie simulations. It resets each January and differs from the continuous fixed 24-month policy. Coverage divides by all distinct emerging firms. Conditional differences subtract that estimator's expanding result, with 2,000 paired first-company draws and 2,000 circular three-month block draws retaining complete monthly lists. Intervals omit fitting uncertainty, multiplicity and future regimes.

## Replay

Use the existing Phase 5A environment, hashes and verified development caches. Run these modules from the repository root with the environment active. Keep Python assertions enabled.

```powershell
python -m src.models.temporal
python -m src.models.temporal_eval
python -m src.models.shift
python -m src.models.domain
python -m src.models.temporal_focus
python -m src.models.temporal_control
python -m src.models.temporal_report
python -m unittest discover -s tests
```

Only local aggregate reports and code belong in Git. The 5B.1 artifact path incorporates the 5A hash, plan and training module. The manifest records additional source and output hashes. Before reuse, verify those hashes and use a new version for changed diagnostics. Checkpoints skip finished fits and analyses. Timing sums completed stage wall times, including shared preparation on first use, excluding interpreter startup, final rendering and tests. Windows process peak includes shared caches. No unchanged inference benchmark was repeated.
