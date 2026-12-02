# Audit of a random sample of certificates that match the label

The audit in `AUDIT.md` covers every three-family certificate that misses the benchmark label. This file covers the other side: the 524 three-family certificates of the four problem sets whose value matches the label. A random sample of 100 of them was checked against the problem text.

## Sample

The 524 certificates were stratified by set in proportion to the number of certificates: 40 from OptMATH-295, 28 from OptMATH-200, 20 from NANO-CO-150, and 12 from NANO-CO-95. Within each set, the certificates were sorted by problem id and shuffled with `random.Random(20261201)`; the first certificates of the shuffled list form the sample. The column `rank` of `label_matching_sample.csv` is the position in that list.

## Check

For each sampled certificate, the problem text and the program of family A were read side by side. The objective, every constraint, and every variable domain of the program were compared with the text. Sets and pairs that a program writes out, such as coverage lists, preference lists, and edge lists, were compared with the text. For small instances, the optimum was computed by hand (enumeration of pairs or triples, bounds from total weight, an explicit tour).

## Result

All 100 certified values are the optimal value of the problem that the text states. The sample contains no shared modeling error and no data error.

| Verdict | Certificates | Meaning |
|---|---:|---|
| `ok` | 96 | The program models the stated problem and the value is its optimum. |
| `ok_text_incomplete` | 2 | The text states part of the data by example and refers to the rest. The value is the optimum under the stated part and equals the label (`conf_167866`, `conf_98168`). |
| `ok_text_inconsistent` | 2 | The text lists a value for each ordered pair of sites and contains a worked example that counts each unordered pair once. The certificate and the label sum all listed values (`sample_163`, `conf_166882`). |

In two linear programs (`sample_259`, `conf_40128`), the text prints rounded coefficients. The certified value is the optimum of the printed coefficients and differs from the label in the fifth or sixth digit, inside the scoring tolerance.

With no error among 100 of the 524 certificates, at most 13 of the 524 are wrong at 95% confidence (hypergeometric bound).

## File

`label_matching_sample.csv` has one row per sampled certificate: `set`, `sample_id`, `rank`, `verdict`, and a one-line `note` on the problem type and the check made.
