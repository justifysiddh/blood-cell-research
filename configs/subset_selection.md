

\# 25% Training Subset Selection Strategy



\## Status

Proposed - pending supervisor review.

Not frozen.



\## Dataset

BCCD



Original training images: 205

Target subset size: 51 (approximately 25%)



\## Original class distribution



| Class | Images containing class | Annotated objects |

|---|---:|---:|

| RBC | 197 | 2382 |

| WBC | 204 | 214 |

| Platelets | 117 | 209 |



\## Proposed methodology



1\. Select approximately 51 images only from

&#x20;  the original training split.

2\. Investigate image-level iterative stratification

&#x20;  to preserve class representation.

3\. Use a fixed random seed for reproducibility.

4\. Record actual object counts for every class

&#x20;  in the selected subset.

5\. Keep validation and test splits unchanged.

6\. Do not modify original dataset files.



\## Approximate image-level targets



RBC: 49 images

WBC: 51 images

Platelets: 29 images



These targets overlap because one image may

contain multiple cell classes.



\## Approximate object-level targets



RBC: 596

WBC: 54

Platelets: 52



These are proportional expectations, not

guaranteed selection results.



\## Pending decisions



\- Confirm selection methodology with supervisor.

\- Confirm random seed.

\- Decide whether image-level class balance

&#x20; or object-count balance is the primary criterion.

\- Review possible train-validation near-duplicate

&#x20; contamination before freezing the subset.



No final subset has been selected.



