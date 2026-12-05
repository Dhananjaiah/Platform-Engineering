# SAMPLE DATA: 30 fictional developers rate each friction area 1 (no pain) to 5 (severe).
# Seeded, so every student gets the identical file. Real surveys replace this file.
import csv, random
random.seed(2026)
areas = {  # area: (DevEx dimension, typical pain 1-5)
    "ci_wait":           ("feedback_loops", 3.9),
    "local_test_speed":  ("feedback_loops", 3.0),
    "code_review_wait":  ("feedback_loops", 3.4),
    "env_setup":         ("cognitive_load", 3.8),
    "finding_docs":      ("cognitive_load", 3.5),
    "unclear_ownership": ("cognitive_load", 3.1),
    "deploy_yaml":       ("cognitive_load", 4.2),
    "interruptions":     ("flow_state", 3.3),
    "meeting_load":      ("flow_state", 2.8),
    "oncall_toil":       ("flow_state", 3.6),
}
with open("survey.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["dev"] + list(areas))
    for i in range(1, 31):
        w.writerow([f"dev{i:02d}"] + [min(5, max(1, round(random.gauss(m, 1.0)))) for _, m in areas.values()])
with open("dimensions.csv", "w") as f:
    f.write("area,dimension\n" + "\n".join(f"{a},{d}" for a, (d, _) in areas.items()) + "\n")
