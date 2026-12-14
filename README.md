# French supplier CSV import test data

An offline exercise for testing how an ERP import, spreadsheet or data pipeline handles supplier records for French establishments. The 16 input rows cover duplicate vendor records, a company with two distinct establishments, lost leading zeros, invalid lengths and checksums, identifiers that disagree, and VAT evidence that is missing or temporarily unavailable.

## Run the exercise

1. Load [supplier-import.csv](supplier-import.csv) as UTF-8. Import every column as text. Preserve the row key, leading zeros and empty fields. One name contains both a comma and accents.
2. Trim surrounding spaces and remove ASCII spaces inside identifier fields. Check that SIREN has nine ASCII digits and SIRET has 14, apply the exercise's generic Luhn check to each and compare the SIRET prefix with the supplied SIREN. Try a spreadsheet import with automatic type detection and check which identifiers change.
3. Join the normalized SIRET to [mock-registry.csv](mock-registry.csv) and retain mock registry status and VAT evidence as separate fields. In this import policy, a closed establishment, an unknown establishment, an unavailable VAT check or a negative VAT result needs review. Leave VAT evidence blank when the identifier is absent and review the row. A positive VAT response cannot override a closed site or an identifier mismatch.
4. Among otherwise acceptable rows, keep the first row for a SIRET and flag any later exact establishment record as a duplicate. Allow two active SIRETs under the same SIREN. Compare your results with [expected.csv](expected.csv). Run `python3 check_fixture.py` for the reference check, which uses only the Python standard library.

Try it as two passes. First assess the parser and deduplication using rows R01–R09. Then add evidence from the mock lookup and check rows R10–R16. As an extension, test idempotence by importing accepted rows twice into a scratch database with a unique key on normalized SIRET.

## Fields and labels

| File | Keys and fields |
|---|---|
| `supplier-import.csv` | `row_id` is the exercise key. `supplier_name` is untrusted display text. `siren_raw`, `siret_raw` and `vat_raw` are incoming text fields. |
| `mock-registry.csv` | `siret` is a mock exact-match key. `establishment_status` is `active` or `closed`. `vat_id` is the associated mock ID. `vat_status` is a stipulated exercise result for that ID. A SIRET with no mock row is `not_found`. |
| `expected.csv` | `disposition` is `accept` or `review`. `reason` is the first outcome under the ordered rules in the reference check. `normalized_siret` retains cleaned input even if it is malformed. The two evidence columns stay blank if validation stopped before the lookup stage. |

VAT statuses in the expected file are `valid`, `invalid`, `unavailable`, `unchecked` and `missing`. These describe the simulated evidence, regardless of the final disposition. A filled VAT field, a well-formed identifier, and a matched company prefix each answer a different question.

## Provenance and reuse

Pulse Extract created these names, identifier strings, mock responses and expected dispositions for this exercise. All facts about the fictitious suppliers are stipulated. No registry extracts, customer files, addresses, contact details, transactions or credentials were used. The identifiers are artificial test strings. Keep the exercise offline and point lookup integrations at a local mock. The reference rules cover this fixture, including generic Luhn, and omit special-case identifier rules and other production checks.

For real records, consult the [INSEE Sirene database guide](https://www.insee.fr/fr/information/3591226) for French entities and establishments and the [European Commission VIES lookup](https://ec.europa.eu/taxation_customs/vies/) for VAT evidence. Registry status and VAT evidence can change, so store the source and check timestamp when testing production records.

The CSVs and documentation are dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The reference checker is available under [0BSD](LICENSE).
