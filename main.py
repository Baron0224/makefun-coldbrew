"""Entry program for The 3-Minute Barista Cold Brew Concentrate Formula.

Writes one cold brew concentrate recipe to /output/entry.txt.
The recipe gives exact coffee and water weights with the brew
ratio, a beginner-friendly grind cue, steep time, dilution
ratio, and a bitterness-removing secret, in ordered steps.
"""

import os

RECIPE = (
    "Secret: sift 80g coffee, coarse like sea salt; toss bitter fines. "
    "Add 800g water (1:10) in jar. Steep 16h at room temp. Strain via "
    "paper, never squeeze. Dilute 1:1 with water."
)


def main():
    try:
        out_dir = "/output"
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(RECIPE)
        os.chmod(out_dir, 0o755)
    except OSError:
        out_path = os.path.join(os.getcwd(), "entry.txt")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(RECIPE)
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
