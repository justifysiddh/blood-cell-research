# Preregistration: Synthetic Cell-Composition Ablation for Blood-Cell Detection



**Status:** Draft - pending verification and approval. Not frozen.



## 1. Research Question



When does synthetic cell-composition data improve blood-cell detection when only 25% of real training data is available?



## 2. Dataset and Provenance



- Dataset: BCCD (Blood Cell Count and Detection)

- Images: 364

- XML annotations: 364

- Bounding boxes: 4,888

- RBC: 4,155

- WBC: 372

- Platelets: 361

- Original split: Train 205, Validation 87, Test 72

- Repository: https://github.com/Shenggan/BCCD_Dataset

- Pinned commit: d272fb14cdff6e473fafeeeba32aba5f560e9e43

- SHA-256 manifest: dataset/sha256_manifest.csv



### Known Data Quality Issues



- Two invalid zero-area bounding boxes were found in BloodImage_00338.xml and BloodImage_00343.xml.

- A possible near-duplicate pair was found: BloodImage_00037 and BloodImage_00038 (pHash distance 4).

- The pair appears across training and validation membership.

- No original annotations or images have been modified.

- These issues must be documented and resolved or explicitly handled before the final experiment protocol is frozen.



## Annotation Audit V1 (15 December 2026)

An exhaustive annotation audit was performed across all 364 BCCD XML annotation files.

- Total images and XML files checked: 364 each.
- Total annotated bounding boxes: 4,888.
- Invalid zero-area boxes identified: 2.
- Missing images: 0.
- Out-of-bound boxes: 0.
- XML parse errors: 0.

The two invalid annotations were:

- BloodImage_00338.xml, object 13, RBC, validation split, coordinates (504, 337, 504, 337).
- BloodImage_00343.xml, object 4, RBC, training split, coordinates (181, 329, 181, 329).

Both locations were visually reviewed. No identifiable cell was visible at either marked coordinate. The decisions are documented in results/zero_area_box_decisions.txt.

The original XML annotations were not modified. Deletion is designated for the future audited annotation version, not applied to the original dataset.

Audit report: results/annotation_audit_v1.txt

Audit report SHA-256:
e93c4f284be9e58fe2eee180d250d8cdb74fc990b30adeeb33e1d0fc85c1ea1b

## Near-Duplicate Investigation (15 December 2026)

An exhaustive perceptual-hash comparison was performed across all 364 images, covering 66,066 image pairs.

One candidate pair was identified:

- BloodImage_00037.jpg (validation split)
- BloodImage_00038.jpg (training split)
- Perceptual hash distance: 4.

Further alignment investigation produced the following measurements:

- Homography investigation V1:
- Homography inliers: 12/15 (0.8000).
- Homography aligned SSIM: 0.7284.

Homography investigation V2:
- Homography inliers: 12/15 (0.8000).
- Homography aligned SSIM: 0.7363.
- Homography convex hull coverage: 0.0481.
- Affine inliers: 14/15 (0.9333).
- Affine valid overlap fraction: 0.9946.
- Normalized cross-correlation (NCC): 0.9482.
- Mean absolute error (MAE): 4.4386.
- Root mean square error (RMSE): 7.0671.
- Affine aligned SSIM: 0.8678.

The pair shows strong visual and affine-alignment similarity. However, the available evidence does not meet the suggested SSIM >= 0.9 or >= 50 inlier criteria. It is therefore classified as a suspected near-duplicate, not a confirmed duplicate.

The decision is pending supervisor review. No image has been excluded, and the original dataset splits remain unchanged.

The 25% subset generation remains on hold until the near-duplicate decision is finalized.

Reports:
- results/near_duplicate_investigation_v1.txt
- results/near_duplicate_investigation_v2.txt
- results/affine_similarity_report.txt
- results/near_duplicate_decision_log.txt

## 3. Hypotheses



- H1 - Density: Medium synthetic cell density may improve platelet AP at 25% real data, while High density may provide no additional benefit.

- H2 - Overlap: High overlap may reduce mAP50-95 more than mAP50.

- H3 - Degradation: Strong blur and illumination degradation may provide no benefit or reduce detection performance.

- H4 - Artefacts: The performance gain from hard-edge pasting may shrink when feathered blending is used.



## 4. Experimental Conditions



### Data availability



- Primary ablation: 25% real training data.

- Scaling comparison: 10% and 100% real training data.

- Real-only baseline: required at 25% and 100%.



### Synthetic generation



- Use training images only for crop extraction.

- Use real training images as synthetic backgrounds.

- Reject placements exceeding the defined overlap cap.

- Mixed condition: 1x real data plus 1x synthetic data.

- Synthetic-only condition: evaluated as a separate control.



### Density settings



- Low: +5 cells

- Medium: +12 cells

- High: +25 cells



### Overlap settings



- None: 0

- Low: 0.05-0.15

- High: 0.15-0.30

- Reject placements above 0.30.



### Degradation settings



- Blur sigma: 0, 0.8, 1.8

- Mild illumination: brightness and saturation variation of approximately +/-10%.

- Strong illumination: brightness +/-25%, saturation +/-15%.



### Blending settings



- Default: 3-pixel feathered blending.

- Artefact control: hard-edge pasting.



## 5. Model and Training Settings



- Model: YOLOv8n

- Image size: 640

- Epochs: 60

- Batch size: 16

- Early stopping patience: 15

- Random seeds: 0, 1, 2

- Identical hyperparameters across experimental conditions.



Exact software versions and final configuration files must be recorded before training.



## 6. Controls and Experiment Grid



Planned controls:



- Real-only baseline

- Mosaic augmentation

- Ultralytics Copy-Paste

- Hard-edge versus feathered blending

- Label-shuffle control

- Synthetic-only condition



Planned training budget:



- Main 25% ablation: 11 conditions x 3 seeds = 33 runs.

- Interaction and artefact controls: 5 conditions x 3 seeds = 15 runs.

- Synthetic-only: 1 condition x 3 seeds = 3 runs.

- Scaling experiments at 10% and 100%: 6 conditions x 3 seeds = 18 runs.

- Total planned training runs: 69.



The exact condition-to-configuration mapping must be finalized before the first experiment.



## 7. Evaluation



Primary endpoint:



- BCCD test mAP50, reported as mean +/- standard deviation across three seeds.



Secondary endpoints:



- mAP50-95

- Platelet AP

- Precision

- Recall



Report per-seed changes relative to the real-only baseline.



A gain smaller than the observed seed-to-seed variation will not be treated as convincing evidence of improvement.



## 8. Data Integrity and Leakage Prevention



- Synthetic crops must come exclusively from the training split.

- Validation and test images must never be used for synthetic generation.

- Test annotations must remain unchanged after baseline evaluation begins.

- Perform exact-hash and perceptual-hash checks.

- Perform metadata-based leakage checks.

- Investigate the known train-validation near-duplicate candidate before freezing the split.

- TXL-PBC, if used, will serve only as an out-of-distribution sanity check for the best two configurations, not as an independent primary test set.



## 9. Reproducibility



Record:



- Dataset repository and commit

- SHA-256 manifest

- Annotation version and audit report

- Data split definitions

- Generator configurations

- Training configurations

- Software and library versions

- Random seeds

- Per-run metrics and final results CSV



## 10. Freeze Conditions



This preregistration is not frozen yet.



Before the first training run, verify:



1. Annotation issues and completeness review.

2. Metadata-based leakage audit.

3. Near-duplicate handling and split policy.

4. Fixed 25%, 10%, and 100% subset definitions.

5. Exact experiment grid and configuration mapping.

6. Software versions and compute feasibility.



Once verified and approved, freeze the primary endpoint, hypotheses, experiment grid, and training settings before examining experimental results.

