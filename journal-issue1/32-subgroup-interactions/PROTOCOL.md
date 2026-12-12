# Protocol: Do Cochrane meta-analyses show more significant between-subgroup differences than chance would give?

Version 1.0, 10 December 2026. Status: registered before any outcome statistic of this study was computed.

Author(s): to be listed at submission.

## 1. Question

In Cochrane meta-analyses that split their studies into subgroups, how often does the test for differences between subgroups reach p < 0.05, compared with how often it would reach p < 0.05 if the same studies were assigned to the same-sized subgroups at random?

## 2. Why this question

Subgroup analyses are widely suspected of producing more significant differences than the data warrant. A comparison with the same test applied to the same studies under random subgroup labels gives a corpus-level benchmark that does not depend on the nominal 5% level (which need not hold with few studies and an estimated between-study variance). A null result is as informative as an excess: it would show that subgroup tests are not over-significant at the scale of the Cochrane corpus.

## 3. Data

- A collection of Cochrane review data tables (595 files, 591 distinct review ids) downloaded from the Cochrane Library and used with Cochrane's permission. No study-level data are published in this repository or in the resulting paper; only counts, summary statistics and review-level identifiers.
- Analysis units come from a corrected analysis table, `true_analyses_fault_flags.csv` (21,288 analyses; 2,248,047 bytes), SHA-256 `81b9d9d2c3076fbb4d09120d0e2f2e7303458bb4638e26aa6792656e72984a14`. It was produced by a loader that groups rows by comparison and analysis number and judges the data type from the values (loader fix, commit `18a3559`).
- Prior access, stated in full: the same corpus was used earlier in this project for a loader-fault correction, a study of a variance floor in Hartung-Knapp intervals and a study of prediction intervals. These looked at the number of subgroups per analysis, not at any test for differences between subgroups. A search of the project's code and notes (three folders) found no such test computed before this registration. No outcome statistic of this study has been computed.

## 4. Eligible analyses

An analysis is eligible if all of the following hold, judged from the data table only (not from any subgroup-difference result):

1. It has two or more subgroups.
2. At least two subgroups each contain at least two studies.
3. Its effect is a ratio-scale effect (odds ratio, risk ratio, hazard ratio) or a mean difference, with a usable estimate and standard error for every included study. Standardised mean differences are included only if the table gives them directly.
4. No study label appears in more than one subgroup of the analysis (this excludes participant-level splits).
5. Where a review has several versions in the corpus, only the latest version is used.

The number of eligible analyses and reviews will be reported, with the number excluded by each rule. Studies with a missing estimate or standard error are dropped from the analysis, and an analysis left without two subgroups of two studies is ineligible.

## 5. Test

For each eligible analysis, the test for differences between subgroups is the Wald test (z-test) of the subgroup moderator in a random-effects meta-regression, fitted by REML with one common between-study variance across subgroups (R package metafor, `rma` with the subgroup as a categorical moderator, omnibus test `QM`). Binary data are analysed as log odds ratios or log risk ratios as in the corrected analysis table; where a table gives only the pooled effect, its stored estimate and standard error are used. Zero cells receive 0.5 only if at least one cell in that study is zero.

A fit that fails to converge is dropped from the observed count and counted as a failure.

## 6. Primary estimand

R = O / E, where

- O = proportion of eligible analyses whose observed test has p < 0.05;
- E = mean, over the same analyses, of the proportion of 1,000 random relabellings of that analysis with p < 0.05. A relabelling reassigns the studies of the analysis to subgroups at random, keeping the number of studies in each subgroup. The random seed is 20261211, fixed before any run.

An analysis in which fewer than 90% of its 1,000 relabelled fits converge is dropped from both O and E, and the number of such analyses is reported.

Uncertainty: 95% percentile confidence interval from a cluster bootstrap with the review as the cluster, 2,000 resamples.

## 7. Decision rules (fixed now)

- **Excess** if the lower bound of the confidence interval for R is above 1.10.
- **No excess** if the whole interval lies within 0.90 to 1.10.
- **Inconclusive** otherwise.

All three outcomes will be reported with equal prominence.

## 8. Secondary and sensitivity analyses

Secondary: O minus E (percentage points); R stratified by data type (binary, continuous, generic inverse variance), by number of subgroups (2, 3 or more) and by total number of studies (under 10, 10 or more).

Sensitivity: (a) the fixed-effect Q-between test, which is the test Cochrane's own software reports; (b) p < 0.01 as the threshold; (c) analyses with four or more studies; (d) one analysis per review, chosen by the smallest analysis number; (e) excluding reviews with more than 20 eligible analyses.

Anything not listed here is exploratory and will be labelled as such.

## 9. Negative control

The (estimate, standard error) pairs are reassigned among studies at random within the same data type across analyses, keeping each analysis's subgroup structure. R is expected to be near 1. If the interval for the control excludes 0.90 to 1.10, the test, not the corpus, is the explanation, and the result is not interpreted.

## 10. Human check (at most 3 hours)

A clinician or methodologist, who does not see the computed result for the analysis, compares the subgroup-difference test reported on the Cochrane Library forest plot with our fixed-effect Q-between test for 40 eligible analyses, drawn at random with seed 20261212 stratified by data type (14 binary, 14 continuous, 12 generic inverse variance). Agreement is reported. Disagreements are listed and cause an investigation before the main result is reported.

## 11. Interpretation limits

Excess significance may reflect protocol-driven, biologically motivated subgroup choices rather than data-driven searching. The paper will make no claim about individual reviews or authors. A random relabelling keeps subgroup sizes but not covariate structure, so the benchmark answers "more than random labels", not "more than a correctly specified null effect modifier".

## 12. Reporting and deviations

The result will be reported whatever its direction. Every deviation from this protocol will be listed with its date and reason in a deviations log and in the paper. Software versions (R, metafor) will be recorded when the analysis is run.

## 13. Timestamp

This file was committed to a public repository before any analysis was run; the commit time is the registration time.
