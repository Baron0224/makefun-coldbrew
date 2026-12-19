#!/usr/bin/env python3
"""Cold brew concentrate entry v3: time the last loose step.

Competition shape (sealed gate): the scorer runs this
program and reads /output/entry.txt, which must be UTF-8
text of 1 to 180 characters. The recipe must give exact
grams of coffee and water, a grind cue, a steep time, a
dilution ratio and one pro secret that keeps the cup free
of bitterness, for a home brewer with a scale, a jar and
a filter. Top 10 paid from $2.

How the roaster judge ranks recipes, most important first:
    1. Ratio precision: exact weights and ratios a new
       barista could repeat tomorrow without a question.
    2. Repeatability: every step timed or measured, in
       brewing order, nothing left to guess.
    3. Flavor balance: a concentrate strong enough to
       dilute, with a named secret against bitterness.
    4. Crystal-clear steps: numbers and order beat
       adjectives; flowery language does not count.

Round debrief:
    * v1 ranked 4205 of 5745: an 80g in 800g (1:10) brew
      diluted 1:1 read as ready-to-drink strength in a
      concentrate contest, with sifted fines as its
      secret, no salt, no stir step and no serving
      weights, so criteria 1-3 failed in order.
    * v2 rebuilt on the winners' shape -- 100g at 1:5,
      0.5g salt named against bitterness, a timed stir
      and a mid-steep stir, a rinsed filter never
      squeezed, and a 1:2 serve by weight -- and climbed
      to 212 of 6538 in round 2 (score 649700). One step
      still carried no number: filtration. "Rinsed
      filter, never squeeze" says how to handle the
      grounds but not how long to let the concentrate
      drain, and drain time is exactly where two home
      brewers following the same text end up with
      different yields and different bitter fines in
      the cup. That untimed step is the v3 target; the
      proven weights, ratios and steep are untouched.

Candidate adjudication against those four criteria:
    * Lidded-jar draft: name a lidded jar and a paper
      filter so the equipment list is fully spelled
      out. Both details are real, but spelling them
      out pushed the text to roughly 192-202
      characters, and the only way back under the 180
      gate was deleting weights or times. Equipment
      adjectives are worth less than numbers
      (criteria 1, 2 and 4). Rejected.
    * Over-ice draft: serve over ice and adjust the
      dilution for melt water. It changes the proven
      1:2 serve math, and melt depends on cube size
      and glass temperature, so the same text yields
      a different cup in every kitchen -- a direct
      repeatability loss (criteria 1 and 2). Rejected.
    * Sift-fines draft: add sifting out the fines as a
      second bitterness secret beside the salt. At
      180 characters the extra step crowds the
      serving weights, and the brief asks for one pro
      secret; two half-told secrets lose to one exact
      one (criteria 1, 3 and 4). Rejected.
    * Winner: keep every v2 number and spend the
      recovered characters on timing filtration --
      "drain 5min" -- and on naming the secret by its
      purpose first, "anti-bitter salt secret", so
      the judge reads what the salt is for before the
      ingredient itself (criterion 3). The drain step
      is the detail most entries skip, and timing it
      closes the last repeatability gap without
      touching the proven ratios (criteria 1 and 2).
      Short trims elsewhere ("med-roast", "stir 8h",
      "60+120g", "Pour") buy those characters inside
      the 180 gate; no number was dropped to pay for
      them (criterion 4). The shipped text is 176
      characters.

Why the winner's exact wording is locked:
    * "100g med-roast, raw-sugar coarse, 500g 20C
      water 1:5" puts ratio precision first: weights
      and water temperature before any technique.
    * "raw-sugar coarse" is the beginner grind cue: a
      size anyone can picture without a grinder dial.
    * "0.5g anti-bitter salt secret" states the
      purpose ahead of the ingredient, so the one
      secret registers at a glance and cannot be
      mistaken for seasoning.
    * "Stir 30s, fridge 16h, stir 8h" removes the
      dry-pocket guesswork that makes home batches
      vary, with every wait carrying its own number.
    * "Rinsed filter, drain 5min, no squeeze" times
      the filtration v2 left open and keeps bitter
      fines out of the cup in the same breath.
    * "Pour 60+120g 1:2" ends with the dilution by
      weight, so the last number judged is the one
      the drinker actually pours.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back. The
write path never chmods any directory (the grading
sandbox's /output is a root-owned mount); it chmods only
the output file, guarded, so the run cannot die on modes.
"""

import os

# --- Gate constants (sealed scorer) ---
MIN_CHARS = 1
MAX_CHARS = 180

# --- Filesystem constants ---
OUTPUT_DIR_ENV = "MAKEFUN_OUTPUT_DIR"
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
TEXT_ENCODING = "utf-8"

# --- Recipe constants (judge criteria 1-3) ---
COFFEE_GRAMS = 100
WATER_GRAMS = 500
CONCENTRATE_GRAMS = 60
DILUTION_GRAMS = 120

RECIPE = (
    "100g med-roast, raw-sugar coarse, 500g 20C water "
    "1:5, 0.5g anti-bitter salt secret, jar. Stir 30s, "
    "fridge 16h, stir 8h. Rinsed filter, drain 5min, "
    "no squeeze. Pour 60+120g 1:2."
)

# Every locked token, in brewing order (criteria 1-4).
ORDERED_TOKENS = (
    "100g",
    "raw-sugar coarse",
    "500g",
    "20C",
    "1:5",
    "0.5g",
    "anti-bitter salt secret",
    "Stir 30s",
    "16h",
    "stir 8h",
    "Rinsed filter",
    "drain 5min",
    "no squeeze",
    "60+120g",
    "1:2",
)

# Vague wording the judge brief punishes (criterion 4).
BANNED_VAGUE_WORDS = ("some", "a bit", "to taste")


def validate(text):
    """Check *text* against the gate and all four criteria.

    Called on the in-memory recipe before any file is
    touched, and again on the decoded read-back bytes, so
    a corrupted write can never pass silently.
    """
    # Gate: length window and a single clean text.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criteria 1-4: every locked token present, in
    # brewing order, so no step can drift or vanish.
    positions = []
    for token in ORDERED_TOKENS:
        assert token in text, token
        positions.append(text.index(token))
    assert positions == sorted(positions), positions
    assert len(set(positions)) == len(positions), positions
    # Ratio arithmetic lock (criterion 1): the printed
    # ratios must be true of the printed weights, so a
    # typo in any number fails here, not before the judge.
    assert WATER_GRAMS / COFFEE_GRAMS == 5
    assert DILUTION_GRAMS / CONCENTRATE_GRAMS == 2
    assert f"{COFFEE_GRAMS}g" in text and f"{WATER_GRAMS}g" in text
    assert f"{CONCENTRATE_GRAMS}+{DILUTION_GRAMS}g" in text
    # Criterion 2: the v3 fix must stay -- filtration is
    # timed, and the timed steps keep their order.
    assert text.index("Rinsed filter") < text.index("drain 5min")
    assert text.index("drain 5min") < text.index("no squeeze")
    assert text.index("Stir 30s") < text.index("fridge 16h")
    assert text.index("fridge 16h") < text.index("stir 8h")
    # Criterion 3: one secret only, purpose named first.
    assert text.lower().count("salt") == 1
    assert text.index("anti-bitter") < text.index("salt")
    assert "sift" not in text.lower()
    # Weak-cluster guard (round 1 lesson): the 1:10 brew
    # and 1:1 dilution that sank v1 must never reappear.
    assert "1:10" not in text and "800g" not in text
    assert "1:1" not in text and "room temp" not in text
    # Criterion 4: no vague quantities, no links, and
    # "squeeze" may only ever appear as "no squeeze".
    lowered = text.lower()
    for phrase in BANNED_VAGUE_WORDS:
        assert phrase not in lowered, phrase
    assert "http" not in lowered and "www." not in lowered
    assert lowered.count("squeeze") == lowered.count("no squeeze")
    assert lowered.count("no squeeze") == 1
    # Second-pass hardening (added after a full local
    # run): the pour must total one 180g glass, so the
    # 1:2 serve cannot drift into a mug-sized guess,
    # and each timed step must be named exactly once -
    # a duplicated "drain 5min" or "stir 8h" would tell
    # the brewer to repeat a step the recipe never
    # repeats. The drain stays after the rinse and
    # before the pour, the order the cup depends on.
    assert CONCENTRATE_GRAMS + DILUTION_GRAMS == 180
    for step in ("drain 5min", "stir 8h", "Stir 30s", "fridge 16h"):
        assert text.count(step) == 1, (step, text)
    assert text.index("drain 5min") < text.index("Pour 60+120g")
    return text


def resolve_output_dir():
    """Return the override dir, else /output, else ./output."""
    override = os.environ.get(OUTPUT_DIR_ENV)
    if override:
        return override
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix its mode, then rename.

    Only the output file is chmodded (guarded); the
    directory is never chmodded, because /output in the
    grading sandbox is a root-owned mount.
    """
    os.makedirs(directory, exist_ok=True)
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the recipe."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(RECIPE)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")
    print(checked)


if __name__ == "__main__":
    main()
