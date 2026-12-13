\# Preregistration Review - Week 3



\## 1. Purpose



A review of the current preregistration and 25% subset selection strategy was performed to identify incomplete methodological decisions before model training.



\## 2. Current Subset Selection Plan



\- Original training images: 205

\- Target 25% subset: 51 images

\- Proposed method: Image-level iterative stratification

\- Fixed random seed: Pending confirmation

\- Validation images: 87

\- Test images: 72



No final subset has been selected yet.



\## 3. Methodological Issues Identified



\### A. Invalid Bounding Boxes



Two zero-area bounding boxes were identified:



\- BloodImage\_00338.xml

\- BloodImage\_00343.xml



A handling policy must be established before training.



\### B. Near-Duplicate Candidate



BloodImage\_00037 and BloodImage\_00038 have a perceptual hash distance of 4 and occur across validation and training splits.



This is a potential cross-split contamination concern. No original split has been modified.



\### C. Synthetic Cell Density



The proposed settings are:



\- Low: +5 cells

\- Medium: +12 cells

\- High: +25 cells



The unit of application must be explicitly defined as cells added per composite image.



\### D. Overlap Definition



The proposed overlap ranges are:



\- None: 0

\- Low: 0.05-0.15

\- High: 0.15-0.30



The exact mathematical overlap formula remains to be confirmed.



\### E. Evaluation Protocol



Validation data should be used for model selection and configuration decisions.



The test set should be reserved for final evaluation and should not influence model selection or hyperparameter tuning.



\### F. Experiment Grid



The current proposed budget is 69 training runs across three random seeds.



However, the exact mapping of each experimental condition to its configuration remains incomplete.



\## 4. Required Decisions Before Freezing



1\. Confirm the 25% subset selection strategy.

2\. Confirm the random seed.

3\. Decide how invalid bounding boxes will be handled.

4\. Decide how the near-duplicate pair will be handled.

5\. Define the synthetic cell density unit.

6\. Define the overlap formula.

7\. Finalize the experiment condition mapping.

8\. Verify compute feasibility and software versions.

9\. Complete the annotation review and leakage investigation.



\## 5. Current Status



The preregistration remains a draft.



No final subset has been selected.



No synthetic images have been generated.



No YOLO training has been performed.



No original dataset images, annotations or splits have been modified.



Supervisor approval is pending.



\*\*Conclusion:\*\* The review identified important methodological decisions that must be clarified before the experimental protocol can be frozen.

