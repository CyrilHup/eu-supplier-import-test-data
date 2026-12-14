"""Offline processor for the French supplier import exercise."""
import csv
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def read_rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def normalize(value):
    return value.strip().replace(" ", "")


def luhn(value):
    total = 0
    for index, character in enumerate(reversed(value)):
        digit = int(character)
        doubled = digit * 2 if index % 2 else digit
        total += doubled - 9 if doubled > 9 else doubled
    return total % 10 == 0


def assess(row, registry, accepted):
    siren = normalize(row["siren_raw"])
    siret = normalize(row["siret_raw"])
    vat = normalize(row["vat_raw"])
    if not siret:
        return "missing_siret", "", ""
    if not re.fullmatch(r"[0-9]{9}", siren):
        return "siren_format", "", ""
    if not re.fullmatch(r"[0-9]{14}", siret):
        return "siret_format", "", ""
    if not luhn(siren):
        return "siren_checksum", "", ""
    if not luhn(siret):
        return "siret_checksum", "", ""
    if not siret.startswith(siren):
        return "siren_siret_mismatch", "", ""

    match = registry.get(siret)
    if match is None:
        return "establishment_not_found", "not_found", "unchecked"
    status = match["establishment_status"]
    if not vat:
        vat_status = "missing"
    elif vat != match["vat_id"]:
        vat_status = "unchecked"
    else:
        vat_status = match["vat_status"]

    if status == "closed":
        return "establishment_closed", status, vat_status
    if vat_status == "unchecked":
        return "vat_mismatch", status, vat_status
    if vat_status != "valid":
        return "vat_" + vat_status, status, vat_status
    if siret in accepted:
        return "duplicate_establishment", status, vat_status
    accepted.add(siret)
    return "ready", status, vat_status


def main():
    registry = {row["siret"]: row for row in read_rows("mock-registry.csv")}
    accepted = set()
    actual = []
    for row in read_rows("supplier-import.csv"):
        reason, establishment_status, vat_status = assess(row, registry, accepted)
        actual.append({
            "row_id": row["row_id"],
            "disposition": "accept" if reason == "ready" else "review",
            "reason": reason,
            "normalized_siret": normalize(row["siret_raw"]),
            "establishment_status": establishment_status,
            "vat_status": vat_status,
        })

    expected = read_rows("expected.csv")
    if len(actual) != len(expected):
        raise SystemExit(f"Expected {len(expected)} rows, got {len(actual)}")
    for result, expected_row in zip(actual, expected):
        if result != expected_row:
            raise SystemExit(f"Expected {expected_row}, got {result}")
    print(f"{len(actual)} rows match. {len(accepted)} accept, {len(actual) - len(accepted)} review.")


if __name__ == "__main__":
    main()
