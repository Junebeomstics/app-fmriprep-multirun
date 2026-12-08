"""Rebuild a one-subject BIDS tree from brainlife inputs.

config.json holds `t1` (path) and `bold` (list of paths, one per func/task dataset).
Each path looks like ../<task_id>/<dataset_id>/bold.nii.gz; the dataset id is used to
find that run's entry in `_inputs`, whose `meta` carries the BIDS entities and the
original sidecar fields.

Usage: python3 make_bids.py config.json <bids_root>
"""
import json
import os
import sys

ENTITY_KEYS = {"subject", "session", "run", "task", "acq", "rec", "dir", "echo", "datatype_tags", "tags"}


def entries_by_dataset(config, input_id):
    return {e.get("dataset_id"): e for e in config.get("_inputs", []) if e.get("id") == input_id}


def link(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.symlink(os.path.abspath(src), dst)


def bids_name(meta, suffix):
    parts = [f"sub-{meta['subject']}"]
    if meta.get("session"):
        parts.append(f"ses-{meta['session']}")
    if suffix == "bold":
        parts.append(f"task-{meta['task']}")
        if meta.get("run"):
            parts.append(f"run-{meta['run']}")
    return "_".join(parts + [suffix])


def sidecar(meta):
    return {k: v for k, v in meta.items() if k not in ENTITY_KEYS and not k.startswith("_")}


def main(config_path, root):
    config = json.load(open(config_path))
    t1_meta = next(e for e in config["_inputs"] if e.get("id") == "t1w")["meta"]
    sub = str(t1_meta["subject"])
    bold_meta = entries_by_dataset(config, "fmri")

    os.makedirs(root)
    json.dump({"Name": "brainlife staged", "BIDSVersion": "1.8.0"}, open(f"{root}/dataset_description.json", "w"))
    with open(f"{root}/.subject", "w") as f:
        f.write(sub)

    anat = dict(t1_meta)
    anat["subject"] = sub
    base = f"{root}/sub-{sub}" + (f"/ses-{anat['session']}" if anat.get("session") else "")
    link(config["t1"], f"{base}/anat/{bids_name(anat, 'T1w')}.nii.gz")

    seen = set()
    for path in config["bold"]:
        ds_id = os.path.basename(os.path.dirname(path))
        meta = dict(bold_meta[ds_id]["meta"])
        meta["subject"] = sub
        name = bids_name(meta, "bold")
        if name in seen:
            raise SystemExit(f"duplicate BIDS name {name}")
        seen.add(name)
        fdir = f"{root}/sub-{sub}" + (f"/ses-{meta['session']}" if meta.get("session") else "") + "/func"
        link(path, f"{fdir}/{name}.nii.gz")
        json.dump(sidecar(meta), open(f"{fdir}/{name}.json", "w"), indent=1)
    print(f"sub-{sub}: 1 T1w, {len(seen)} BOLD runs staged")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
