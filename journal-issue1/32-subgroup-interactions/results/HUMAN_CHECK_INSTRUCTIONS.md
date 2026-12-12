# Human check: instructions (about 3 hours at most)

Purpose: compare the subgroup-difference test shown in the Cochrane Library with a test we computed. You will not see our result.

For each of the 40 rows in `HUMAN_CHECK_SHEET.csv`:
1. Open the review by its DOI (column `review_doi`; `https://doi.org/<doi>`). The file name in `review` ends in `_pubN`: use that version of the review if the Library offers it; otherwise note the version you used in `notes`.
2. Find the analysis: comparison number `comparison_no`, outcome number `outcome_no` (the analysis is "Analysis <comparison_no>.<outcome_no>" in the data and analyses tables or forest plots).
3. On the forest plot, find the line "Test for subgroup differences" (a chi-square, its degrees of freedom and a p-value, and often an I-squared). Type what it shows into `cochrane_library_subgroup_test_p_or_text` (copy the p-value as printed, for example 0.03 or "< 0.00001"; if shown only as a chi-square and df, copy those). Add the subgroup I-squared if shown.
3b. In `notes`, also copy the method heading of the forest plot (for example "M-H, Random" or "IV, Fixed"). The Library computes the subgroup test under whichever model the analysis uses.
4. If the analysis has no such line, or you cannot find it, write Y in `could_not_find_analysis_Y_N` and describe in `notes`. Do not guess.
5. Do not try to calculate anything yourself and do not look at any study-level numbers beyond what is on the page.

Return the completed CSV. Agreement with our recomputation is assessed afterwards (fixed-effect test for fixed-effect analyses, random-effects subgroup-estimate test for random-effects analyses; see DEVIATIONS.md item 13); every disagreement is investigated before the main result is reported.
