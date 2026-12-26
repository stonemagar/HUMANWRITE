# Literal validator

The optional local Python checker takes a JSON contract and a UTF-8 output file. It performs exact, case-sensitive substring checks and optional word-count or whole-text equality checks.

| Field | Type | Meaning |
| --- | --- | --- |
| required_literals | array of strings | Each must occur at least once |
| forbidden_literals | array of strings | None may occur |
| min_words | non-negative integer | Inclusive lower bound |
| max_words | non-negative integer | Inclusive upper bound |
| exact_text | string | Full text including whitespace and newline sequence must match |

At least one actual check is required. Unknown properties and malformed values are rejected. Exit codes: 0 checks passed; 1 constraint failed; 2 invalid arguments, input or contract. JSON output includes each check and the counting convention. Word count is a whitespace split, not a word processor's counting rule.

The example is deliberately synthetic. To check an unchanged control, put the exact original string in `exact_text`. For quotations, identifiers, headings or units, use `required_literals`. For a required verification hold, explicitly declare the exact hold marker as a required literal.

A literal match cannot prove that the database and order-service recovery durations were not swapped, that a cited source supports the claim, or that any required disclosure is accurate. Follow HUMANWRITE's claim-level register and contextual semantic review. No scores or stylistic thresholds for AI authorship are produced.
