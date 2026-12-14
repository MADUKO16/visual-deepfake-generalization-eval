"""Periksa rancangan tanpa membuka data penelitian, bobot, atau hasil pengujian."""
import csv
import json
import sys
from collections import Counter
from math import isclose
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PANEL = ["A1", "A2"]
SEEN = {"SimSwap", "InSwapper", "UniFace", "MobileFaceSwap", "BlendFace"}
UNSEEN = {"GHOST", "HifiFace"}
GROUPS = {
    "FS_seen": (5, 200, "baseline"),
    "FS_unseen": (2, 200, "primary"),
    "FR_unseen": (7, 200, "supplementary"),
    "TF_unseen": (7, 300, "supplementary"),
}


def require(valid, message):
    if not valid:
        raise ValueError(message)


def check_mapping(root, config):
    """Periksa kesesuaian kandidat, cadangan, dan target sebelum seleksi."""
    cards = json.loads((root / "configs/model_cards.json").read_text("utf-8"))["cards"]
    require(config["detectors"] == PANEL and config["reserve_only"] == ["B1"],
            "Panel utama harus A1 dan A2. B1 merupakan cadangan terpisah.")
    expected = {
        "A1": ("Xception", "candidate", "FSAll_ff", "train_on_fs/xception.pth"),
        "A2": ("CLIP", "candidate", "FSAll_ff", "train_on_fs/clip.pth"),
        "B1": ("Xception", "reserve_only", "simswap_ff", "train_on_fs_matrix/simswap_ff.pth"),
    }
    require(set(cards) == set(expected), "Daftar kartu model berubah.")
    for key, (name, role, training, path) in expected.items():
        card = cards[key]
        require((card["architecture"], card["role"], card["training_protocol"],
                 card["documented_path"]) == (name, role, training, "df40_weights/" + path),
                f"{key}: arsitektur, peran, pelatihan, atau jalur tidak cocok.")
        require(card["status"] == "unverified" and card["sha256"] is None
                and card["threshold"] is None, f"{key}: kartu publik harus tetap berupa rencana.")

    mapping = {key: {} for key in cards}
    with (root / "configs/method_map.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key, method = row["checkpoint_id"], row["method"]
            group = row["proposed_group"]
            require(key in mapping and method and method not in mapping[key],
                    f"Pasangan tidak dikenal atau ganda: {key}/{method}")
            if method == "Celeb-DF":
                require(group == "excluded" and row["verification"] == "excluded"
                        and row["target_fake_per_quality"] == "0", "Metode induk harus dikecualikan.")
            else:
                require(group in GROUPS and row["verification"] == "pending"
                        and row["category"] == group.split("_")[0]
                        and int(row["target_fake_per_quality"]) == GROUPS[group][1],
                        f"{key}/{method}: kelompok, status, atau target keliru.")
            mapping[key][method] = (group, row["folder"])
    require(mapping["A1"] == mapping["A2"], "Daftar metode kedua calon detektor berbeda.")
    ref = mapping["A1"]
    require(Counter(group for group, _ in ref.values()) ==
            Counter({k: v[0] for k, v in GROUPS.items()} | {"excluded": 1}),
            "Pemetaan harus mencakup 21 metode uji dan 1 metode induk.")
    for label, names in (("FS_seen", SEEN), ("FS_unseen", UNSEEN)):
        require({m for m, (g, _) in ref.items() if g == label} == names, f"Periksa {label}.")
    require(mapping["B1"].keys() == ref.keys(), "Daftar metode cadangan tidak lengkap.")
    for method, (group, folder) in ref.items():
        proposed = "FS_unseen" if group == "FS_seen" and method != "SimSwap" else group
        require(mapping["B1"][method] == (proposed, folder), f"B1: periksa {method}.")


def check_design(cfg):
    data, ev = cfg["data"], cfg["evaluation"]
    require(cfg["stage"] == "planning" and cfg["seed"] == 42, "Periksa tahap atau nilai awal.")
    require(data["primary"] == "Celeb-DF++" and data["excluded_method"] == "Celeb-DF"
            and data["unknown_exposure"] == "exclude" and data["unresolved_overlap"] == "defer"
            and data["split_percent"] == {"train": 0, "validation": 0, "test": 100},
            "Partisi atau kriteria data utama tidak sesuai.")
    ext = data["external"]
    require(ext["name"] == "Deepfake-Eval-2024" and ext["enabled"] is False
            and ext["include_in_rq"] is False and ext["use"] == "external_evaluation_only",
            "Data eksternal harus terpisah dan dinonaktifkan pada tahap perencanaan.")
    actual = {k: (v["methods"], v["fake_per_method"], v["role"]) for k, v in cfg["groups"].items()}
    require(actual == GROUPS and cfg["qualities"] == ["original", "c35", "c45"],
            "Periksa kelompok atau tingkat kualitas.")
    fake = sum(n * count for n, count, _ in actual.values())
    require(data["fake"] == fake == 4900 and data["shared_real"] == 178
            and data["total_per_quality"] == fake + 178, "Hitung video asli satu kali per kualitas.")
    require(ev["retrain"] is False and ev["frame_count"] == 32 and ev["minimum_valid_frames"] == 16
            and ev["frame_indices"] == "sample_once_per_video"
            and ev["comparison_set"] == "intersection_across_detectors_and_qualities"
            and ev["video_score"] == "mean_fake_probability_on_valid_frames"
            and ev["f1"] == {"positive_label": "fake", "primary_weighting": "equal_class_total",
                            "also_report": "observed_prevalence"}
            and ev["shared_real_per_quality"] is True and ev["aggregation"] == "equal_weight_per_method",
            "Periksa pengukuran video atau agregasi metode.")
    encoding = cfg["encoding"]
    require(encoding["codec"] == "H.264" and encoding["source_for_each_variant"] == "original"
            and encoding["identical_settings_for_both_classes"] is True,
            "Kedua kelas memerlukan pengodean setara dari video dasar.")
    threshold = ev["threshold"]
    require(threshold["target_calibration"] is False and threshold["fixed_per_checkpoint"] is True
            and threshold["if_unavailable"] == "auc_only"
            and threshold["order"] == ["official", "independent_source_validation"],
            "Ambang tidak boleh ditetapkan dari data uji.")


def check_questions(cfg):
    rq, stat = cfg["comparisons"], cfg["inference"]
    require(rq["groups"] == ["FS_seen", "FS_unseen"] and rq["subtraction"] == "seen_minus_unseen"
            and rq["RQ1"]["quality"] == "original" and rq["RQ1"]["primary"] == "delta_auc"
            and rq["RQ1"]["secondary_if_available"] == "delta_f1"
            and rq["RQ2"]["statistic"] == "delta_auc(c45) - delta_auc(original)"
            and rq["RQ2"]["intermediate"] == "c35", "Periksa kontras RQ1 dan RQ2.")
    for key, symbol in (("RQ1", "delta_auc(original)"), ("RQ2", "gamma")):
        require(rq[key]["h0"] == f"{symbol} <= 0" and rq[key]["h1"] == f"{symbol} > 0",
                f"{key}: arah hipotesis tidak sesuai.")
    rank = rq["RQ3"]
    require(rank["mode"] == "descriptive_only" and rank["quality"] == "original"
            and rank["ties"] == "average" and rank["minimum_comparable_detectors"] == 2
            and rank["order"] == "descending" and rank["statistic"] == "rank_seen - rank_unseen",
            "RQ3 hanya membandingkan peringkat secara deskriptif.")
    require(stat["questions"] == ["RQ1", "RQ2"] and stat["bootstrap_repetitions"] == 10000
            and stat["unit"] == "independent_source_or_subject_cluster"
            and stat["replacement"] is True and stat["reject_if"] == "lower_bound_gt_zero"
            and stat["if_clusters_unavailable"] == "descriptive_only"
            and stat["correction"] == "bonferroni" and stat["family_alpha"] == 0.05
            and stat["estimation_ci"] == 0.95, "Periksa rancangan inferensi RQ1 dan RQ2.")
    tests = len(stat["questions"]) * len(PANEL)
    alpha = stat["family_alpha"] / tests
    require(stat["planned_tests"] == tests and isclose(stat["per_test_alpha"], alpha)
            and isclose(stat["lower_one_sided_confidence"], 1 - alpha),
            "Koreksi untuk empat uji tidak konsisten.")


def check_templates(root):
    schemas = {
        "videos": "dataset release_id video_id source_id source_subject_id target_subject_id "
                  "cluster_id split visual_label method quality sha256 frame_indices",
        "verification": "checkpoint_id method training_record tuning_record version sha256 "
                        "access_checked overlap_checked exposure decision",
        "scores": "run_id dataset video_id quality checkpoint_id valid_frames fake_probability",
        "exclusions": "run_id dataset video_id quality checkpoint_id stage reason_code",
    }
    for name, columns in schemas.items():
        path = root / f"manifests/{name}.template.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))
        require(rows == [columns.split()],
                f"{path.name}: templat publik hanya boleh berisi nama kolom.")
    run = json.loads((root / "manifests/run.template.json").read_text("utf-8"))
    require(run["run_id"] is None and run["random_seed"] == 42 and run["access_checked"] is False,
            "Periksa templat lingkungan.")


def main():
    cfg = yaml.safe_load((ROOT / "configs/experiment_config.yaml").read_text("utf-8"))
    check_design(cfg)
    check_mapping(ROOT, cfg)
    check_questions(cfg)
    check_templates(ROOT)
    print("Rancangan konsisten: 66 pasangan, 21 metode utama, 12 kondisi per detektor.")
    print("Target 5.078 video per kualitas. Data, bobot, izin dan kinerja belum diperiksa.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError, csv.Error, yaml.YAMLError) as error:
        sys.exit(f"Pemeriksaan gagal: {error}")
