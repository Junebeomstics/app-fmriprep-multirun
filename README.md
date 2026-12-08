# app-fmriprep-multirun

brainlife.io app: fMRIPrep 25.2.8 (`docker://nipreps/fmriprep:25.2.8`) on **all** BOLD runs of one
subject in a single call, with FreeSurfer recon-all, so every run shares one anatomical workflow.

Inputs: one `neuro/anat/t1w` and any number of `neuro/func/task` datasets of the same subject.
`make_bids.py` rebuilds a BIDS tree from the inputs' brainlife metadata (subject, session, task,
run, and the BOLD sidecar fields such as `RepetitionTime` and `SliceTiming`).

Output: `neuro/fmriprep` (`fmriprep/` = the fMRIPrep output directory).

Requires `singularity`, `jq`, and `FREESURFER_LICENSE` on the compute resource.
