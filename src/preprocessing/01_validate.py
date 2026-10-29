"""
01 - Validate codes and types.

Checks the raw file against the BRFSS 2015 codebook:
  * right file (SHA256), right shape, the 21 documented predictors plus the target
  * no missing cells, whole numbers only
  * every column inside its documented range
  * no BRFSS "don't know / refused" codes (7, 9, 77, 99, ...) left where they are not legal values

Decision: the only change needed is casting the float columns to int64 (see common.load_clean).
"""

import sys

from common import (ALL_21, BINARY, COUNT, NUMERIC, ORDINAL, TARGET, Report, load_clean,
                    load_raw)

SPECIAL_CODES = [7, 8, 9, 77, 88, 99, 777, 999]

out = Report("01_validate")
df = load_raw()
out(f"File: sha256 ok, shape {df.shape}")

problems = []

# Columns
predictors = [c for c in df.columns if c != TARGET]
documented = set(BINARY) | set(ORDINAL) | set(COUNT) | set(NUMERIC)
out(f"Target present: {TARGET in df.columns}")
out(f"Predictors: {len(predictors)}, all documented: {set(predictors) == documented}")
if predictors != ALL_21 or set(predictors) != documented:
    problems.append("column set differs from the codebook")

# Types, missing values, whole numbers
out(f"\nDtypes on load: {df.dtypes.value_counts().to_dict()}")
missing = int(df.isna().sum().sum())
non_whole = int(((df % 1) != 0).sum().sum())
out(f"Missing cells: {missing}")
out(f"Non-whole numbers: {non_whole}")
problems += ["missing cells"] if missing else []
problems += ["non-whole numbers"] if non_whole else []

# Ranges
out("\nColumn            allowed   observed  levels  ok")
ranges = {TARGET: (0, 2), **{c: (0, 1) for c in BINARY}, **ORDINAL, **COUNT}
for c in [TARGET] + ALL_21:
    lo, hi = ranges.get(c, (None, None))
    mn, mx = df[c].min(), df[c].max()
    ok = lo is None or (mn >= lo and mx <= hi)
    allowed = f"{lo}-{hi}" if lo is not None else "numeric"
    out(f"{c:20s} {allowed:>8s} {f'{mn:g}-{mx:g}':>10s} {df[c].nunique():6d}  {ok}")
    problems += [] if ok else [f"{c} outside {lo}-{hi}"]

# Leftover non-response codes (only counted where the code is not a legal value)
leftover = 0
for c, (lo, hi) in ranges.items():
    leftover += int(df[c].isin([v for v in SPECIAL_CODES if v < lo or v > hi]).sum())
out(f"\nBRFSS non-response codes left: {leftover}")
problems += ["non-response codes present"] if leftover else []

# Result
out(f"\nProblems: {problems or 'none'}")
if problems:
    out.save()
    sys.exit("Validation failed - fix before running the next scripts.")

clean = load_clean()
out(f"Cleaning step: cast all columns to int64 -> {clean.dtypes.unique().tolist()}")
out("Nothing dropped, capped, scaled or encoded.")
out.save()
