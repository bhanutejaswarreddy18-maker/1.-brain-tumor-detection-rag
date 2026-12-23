# General MRI and safety notes

## MRI sequences
T1-weighted images show anatomy well, and T1 after gadolinium contrast highlights areas where the blood-brain barrier is disrupted. T2-weighted and FLAIR images are sensitive to fluid, oedema and many tumours. Radiologists compare several sequences and many slices; a single 2D slice carries limited information.

## Limits of automated analysis
This system compares one MRI slice with a library of labelled example slices and summarises what the closest matches suggest. It is an educational research prototype and not a medical device. It cannot replace review by a radiologist, tissue diagnosis, or clinical judgement, and its predictions can be wrong, especially for images that differ from the reference data in scanner, sequence, orientation or quality.

## Interpreting uncertainty
When the closest reference scans belong to different classes, the system flags the result as uncertain. Uncertain results should be treated as a prompt for expert review rather than as a finding.
