#!/usr/bin/env python3
"""Reproduce and independently check the exact recurrence-code results.

Python 3.9+; standard library only. Run from any working directory:

    python3 src/verify.py          # verify the committed data and certificates
    python3 src/verify.py --full   # rerun all 10,271,911 seeds in a temporary
                                  # directory, compare committed bytes, verify

The C++ census uses packed binary words. This verifier constructs explicit
tuples and computes each coordinate by a dot product over F_2. It independently
checks every seed for both layouts at m=2..31, every reported optimal witness
in the 200-modulus census, both complete m=17 certificates, the even-modulus
formulas, and exact odd-modulus lifting examples. It does not independently
re-enumerate the large-modulus *histograms* in Python.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from collections import Counter
from itertools import product
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def recurrence(modulus: int, a: int, b: int, length: int = 20) -> tuple[int, ...]:
    require(modulus >= 2 and 0 <= a < modulus and 0 <= b < modulus, "Invalid recurrence input")
    values = [a, b]
    while len(values) < length:
        values.append((values[-2] - values[-1] ** 2) % modulus)
    return tuple(values)


def analyze(modulus: int, a: int, b: int, layout: str = "row") -> dict:
    """All codewords, formed as explicit tuples rather than packed words."""
    sequence = recurrence(modulus, a, b)
    bits = tuple(x % 2 for x in sequence)
    require(layout in ("row", "column"), "Unknown layout")
    matrix = tuple(tuple(bits[5 * i + j if layout == "row" else 4 * j + i]
                         for j in range(5)) for i in range(4))
    words = []
    for number in range(16):
        message = tuple((number // (2 ** i)) % 2 for i in range(4))
        parity = tuple(sum(message[i] * matrix[i][j] for i in range(4)) % 2
                       for j in range(5))
        words.append(message + parity)
    weights = [sum(word) for word in words]
    return {"modulus": modulus, "seed": [a, b], "layout": layout,
            "sequence": sequence, "parity_matrix": matrix,
            "codewords": words, "weights_by_message": weights,
            "weight_distribution": dict(sorted(Counter(weights).items())),
            "distance": min(weights[1:])}


def prime(n: int) -> bool:
    return n >= 2 and all(n % divisor != 0 for divisor in range(2, int(n ** 0.5) + 1))


def modulus_list(kind: str) -> list[int]:
    result = []
    n = 11 if kind == "prime" else 4
    while len(result) < 100:
        if prime(n) == (kind == "prime"):
            result.append(n)
        n += 1
    return result


def read_census(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as stream:
        return [{key: value if key in ("kind", "layout") else int(value)
                 for key, value in row.items()} for row in csv.DictReader(stream)]


def check_row_structure(row: dict) -> None:
    m = row["modulus"]
    counts = [row[f"d{d}"] for d in range(1, 5)]
    require(all(count >= 0 for count in counts), f"Negative histogram at m={m}")
    require(sum(counts) == row["seed_count"] == m * m, f"Wrong seed count at m={m}")
    require(row["max_distance"] == max(d for d in range(1, 5) if row[f"d{d}"]),
            f"Wrong maximum at m={m}")
    require(0 <= row["best_a"] < m and 0 <= row["best_b"] < m, "Invalid witness seed")
    if row["d4"] == 0:
        require(row["first_d4_a"] == row["first_d4_b"] == -1, "Spurious d=4 witness")
    else:
        require((row["first_d4_a"], row["first_d4_b"]) == (row["best_a"], row["best_b"]),
                "First distance-four witness must be first best witness")


def verify_small(rows: list[dict]) -> tuple[dict, int]:
    expected_order = [(layout, m) for layout in ("row", "column") for m in range(2, 32)]
    require([(r["layout"], r["modulus"]) for r in rows] == expected_order,
            "Small census domain or row ordering changed")
    results = {}
    examined = 0
    for row in rows:
        check_row_structure(row)
        m, layout = row["modulus"], row["layout"]
        histogram = Counter()
        first_by_distance = {}
        for a, b in product(range(m), repeat=2):
            distance = analyze(m, a, b, layout)["distance"]
            histogram[distance] += 1
            first_by_distance.setdefault(distance, (a, b))
            examined += 1
        require(histogram == Counter({d: row[f"d{d}"] for d in range(1, 5) if row[f"d{d}"]}),
                f"Independent histogram disagreement: m={m}, layout={layout}")
        require(first_by_distance[max(histogram)] == (row["best_a"], row["best_b"]),
                f"Independent witness ordering disagreement: m={m}, layout={layout}")
        results[(layout, m)] = row
    return results, examined


def verify_m17_certificates(directory: Path) -> int:
    checked = 0
    for layout in ("row", "column"):
        with (directory / f"m17_{layout}_certificate.csv").open(newline="", encoding="utf-8") as stream:
            rows = [{key: int(value) for key, value in row.items()} for row in csv.DictReader(stream)]
        require([(r["a"], r["b"]) for r in rows] == list(product(range(17), repeat=2)),
                f"Incomplete modulus-17 {layout} certificate")
        for row in rows:
            result = analyze(17, row["a"], row["b"], layout)
            u = row["message"]
            require(1 <= u < 16, "A zero or invalid message cannot certify an upper bound")
            word = result["codewords"][u]
            require(sum(word) == row["weight"] == result["distance"] <= 3,
                    "Invalid modulus-17 bound certificate")
            require(sum(bit * (2 ** i) for i, bit in enumerate(word)) == row["word"],
                    "Encoded certificate word differs from explicit tuple")
            checked += 1
    return checked


def verify_even_cases() -> list[dict]:
    expected = {
        (0, 0): {0: 1, 1: 4, 2: 6, 3: 4, 4: 1},
        (0, 1): {0: 1, 2: 1, 3: 2, 4: 3, 5: 4, 6: 3, 7: 2},
        (1, 0): {0: 1, 2: 1, 3: 2, 4: 3, 5: 4, 6: 3, 7: 2},
        (1, 1): {0: 1, 2: 1, 3: 2, 4: 2, 5: 6, 6: 3, 8: 1},
    }
    cases = []
    for layout in ("row", "column"):
        for a, b in product(range(2), repeat=2):
            result = analyze(2, a, b, layout)
            require(result["weight_distribution"] == expected[(a, b)], "Wrong even weight enumerator")
            require(result["parity_matrix"][0] == result["parity_matrix"][3], "Repeated-row lemma failed")
            require(result["distance"] == (1 if a == b == 0 else 2), "Wrong even distance")
            cases.append(result)
    return cases


def verify_lifting() -> list[dict]:
    cases = []
    for layout, q, a, b in (("row", 11, 5, 0), ("column", 15, 2, 13)):
        base = analyze(q, a, b, layout)
        require(base["distance"] == 4, "Base odd-modulus witness failed")
        for r in (0, 1, 2, 10, 100, 10000, 10 ** 20):
            k = 2 * q * r + 1
            result = analyze(q * k, a * k, b * k, layout)
            require(result["sequence"] == tuple(k * x for x in base["sequence"]), "Exact orbit lifting failed")
            require(result["parity_matrix"] == base["parity_matrix"], "Lifting changed parity")
            require(result["weights_by_message"] == base["weights_by_message"], "Lifting changed the code")
            cases.append({"layout": layout, "q": q, "r": r, "k": k,
                          "modulus": q * k, "seed": [a * k, b * k], "distance": 4})
    return cases


def verify_arbitrary_permutation_warning() -> dict:
    permutation = [2, 3, 5, 1, 4, 6, 8, 7, 9, 10, 11, 12, 13, 16, 14, 19, 15, 17, 18, 20]
    require(sorted(permutation) == list(range(1, 21)), "The rearrangement is not a permutation")
    bits = recurrence(2, 0, 1)
    rearranged = [bits[index - 1] for index in permutation]
    matrix = [rearranged[5 * i:5 * i + 5] for i in range(4)]
    weights = []
    for u in product(range(2), repeat=4):
        weights.append(sum(u) + sum(sum(u[i] * matrix[i][j] for i in range(4)) % 2
                                    for j in range(5)))
    require(min(weights[1:]) == 4, "The scope counterexample failed")
    return {"modulus": 2, "seed": [0, 1], "permutation_one_based": permutation,
            "parity_matrix": matrix, "distance": 4,
            "weight_distribution": dict(sorted(Counter(weights).items()))}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(directory: Path) -> None:
    manifest = directory / "SHA256SUMS"
    if not manifest.exists():
        return
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        require(Path(name).name == name, "Manifest path must be a local data filename")
        require(sha256(directory / name) == digest, f"SHA-256 mismatch: {name}")


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def compare_existing_bytes(path: Path, expected: bytes) -> None:
    """Fail on missing or changed evidence; never replace the existing file."""
    require(path.is_file(), f"Missing committed data file: {path}")
    require(path.read_bytes() == expected, f"Recomputed data differ from committed bytes: {path.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Recompute census in a temporary directory and compare existing data byte for byte before verification")
    parser.add_argument("--data", type=Path, default=ROOT / "data", help="Data directory (default: repository data/)")
    args = parser.parse_args()
    directory = args.data.resolve()
    if args.full:
        expected_census_files = {
            "full_census.csv", "small_census.csv", "scan_summary.json",
            "m17_row_certificate.csv", "m17_column_certificate.csv",
        }
        require(directory.is_dir(), f"--full requires an existing committed data directory: {directory}")
        for name in sorted(expected_census_files | {"SHA256SUMS"}):
            require((directory / name).is_file(), f"Missing committed data file: {directory / name}")
        verify_manifest(directory)
        with tempfile.TemporaryDirectory(prefix="parity-recurrence-") as temporary:
            executable = Path(temporary) / "scan"
            generated = Path(temporary) / "generated"
            subprocess.run([os.environ.get("CXX", "g++"), "-O2", "-std=c++17", "-Wall", "-Wextra", "-Wpedantic",
                            str(ROOT / "src" / "scan.cpp"), "-o", str(executable)], check=True)
            subprocess.run([str(executable), "--full", "--out", str(generated)], check=True)
            require({path.name for path in generated.iterdir() if path.is_file()} == expected_census_files,
                    "The scanner generated an unexpected set of census files")
            for name in sorted(expected_census_files):
                compare_existing_bytes(directory / name, (generated / name).read_bytes())
        print("Recomputed five census files match the committed bytes; existing data were not replaced.")
    else:
        verify_manifest(directory)

    small, small_seed_count = verify_small(read_census(directory / "small_census.csv"))
    certificate_count = verify_m17_certificates(directory)
    even_cases = verify_even_cases()
    lifting = verify_lifting()
    rearrangement = verify_arbitrary_permutation_warning()
    full = read_census(directory / "full_census.csv")
    expected_domain = [(kind, index + 1, m) for kind in ("prime", "composite")
                       for index, m in enumerate(modulus_list(kind))]
    require([(r["kind"], r["index"], r["modulus"]) for r in full] == expected_domain,
            "The full-census modulus domain differs from the stated 100+100 selection")

    witnesses = []
    for row in full:
        check_row_structure(row)
        m = row["modulus"]
        require(row["layout"] == "row", "Full census must use row-major layout")
        witness = analyze(m, row["best_a"], row["best_b"])
        require(witness["distance"] == row["max_distance"], f"Reported optimal witness failed at m={m}")
        if m % 2 == 0:
            require([row[f"d{d}"] for d in range(1, 5)] == [(m // 2) ** 2, 3 * (m // 2) ** 2, 0, 0],
                    f"Even-modulus theorem disagrees at m={m}")
        elif row["max_distance"] < 4:
            require(("row", m) in small and small[("row", m)]["max_distance"] == row["max_distance"],
                    f"Odd exceptional upper bound lacks independent exhaustive proof at m={m}")
        # Every other optimum is four, whose upper bound follows from Griesmer:
        # g_2(4,5)=5+3+2+1=11 > 9. No empirical assumption is used here.
        witness["kind"] = row["kind"]
        witness["index"] = row["index"]
        witnesses.append(witness)

    prime_rows = [r for r in full if r["kind"] == "prime"]
    composite_rows = [r for r in full if r["kind"] == "composite"]
    summary = {
        "schema_version": 1, "layout": "row", "seed_inclusion": True,
        "prime_start": prime_rows[0]["modulus"], "prime_end": prime_rows[-1]["modulus"],
        "prime_count": 100, "prime_distance_four": sum(r["max_distance"] == 4 for r in prime_rows),
        "composite_start": composite_rows[0]["modulus"], "composite_end": composite_rows[-1]["modulus"],
        "composite_count": 100, "composite_distance_four": sum(r["max_distance"] == 4 for r in composite_rows),
        "total_ordered_seeds": sum(r["seed_count"] for r in full),
    }
    require(json.loads((directory / "scan_summary.json").read_text(encoding="utf-8")) == summary,
            "C++ summary differs from independently aggregated CSV")
    require(summary["prime_distance_four"] == 99 and summary["composite_distance_four"] == 32,
            "The reported experiment did not reproduce")

    report = {
        "status": "PASS",
        "small_modulus_range": [2, 31], "small_layouts": ["row", "column"],
        "small_ordered_seed_layout_cases_independently_checked": small_seed_count,
        "modulus_17_certificate_rows_independently_checked": certificate_count,
        "full_census_optimal_witnesses_independently_checked": len(witnesses),
        "all_200_reported_maxima_independently_certified": True,
        "maximum_certification": "d=4 witness + Griesmer upper bound; exact even-modulus theorem; independent complete enumeration of all remaining odd exceptions",
        "full_census_histogram_check": "C++ exhaustive enumeration; independent Python enumeration for m=2..31 and exact formula for every even modulus",
        "large_odd_modulus_histograms_independently_reenumerated_in_python": False,
        "even_weight_enumerator_cases_checked": len(even_cases),
        "exact_lifting_examples_checked": len(lifting),
        "arbitrary_permutation_counterexample_checked": True,
        "prime_failures": [r["modulus"] for r in prime_rows if r["max_distance"] < 4],
        "odd_composite_failures": [r["modulus"] for r in composite_rows if r["modulus"] % 2 and r["max_distance"] < 4],
        "summary": summary,
    }
    derived_files = {
        "optimal_witnesses.json": witnesses,
        "even_cases.json": even_cases,
        "lifting_examples.json": lifting,
        "layout_counterexample.json": rearrangement,
        "verification_report.json": report,
    }
    for name, value in derived_files.items():
        if args.full:
            expected = (json.dumps(value, indent=2, ensure_ascii=True) + "\n").encode("utf-8")
            compare_existing_bytes(directory / name, expected)
        else:
            write_json(directory / name, value)
    names = sorted(path.name for path in directory.iterdir() if path.is_file() and path.name != "SHA256SUMS")
    manifest_text = "".join(f"{sha256(directory / name)}  {name}\n" for name in names)
    if args.full:
        compare_existing_bytes(directory / "SHA256SUMS", manifest_text.encode("utf-8"))
    else:
        (directory / "SHA256SUMS").write_text(manifest_text, encoding="utf-8")
    verify_manifest(directory)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
