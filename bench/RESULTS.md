# Seeded-error benchmark · 2026-12-23

Control run (correct): **passed, no false alarm**

Planted errors caught: **23 of 23**

| Planted error | Caught by | Result |
|---|---|---|
| dangling citation | `number (refuses to build the report)` | CAUGHT |
| fabricated quotation | `quotes-have-sources` | CAUGHT |
| number with no origin | `numbers-traceable` | CAUGHT |
| missing required section | `required-sections` | CAUGHT |
| length far outside the profile | `length` | CAUGHT |
| process leak in the text | `no-process-leaks` | CAUGHT |
| invalid LaTeX (unclosed brace) | `formulas` | CAUGHT |
| placeholder in a reference | `clean-bibliography` | CAUGHT |
| citation number without an entry | `bibliography` | CAUGHT |
| same work listed twice | `no-duplicate-entries` | CAUGHT |
| chatbot trace pasted into the text | `no-process-leaks` | CAUGHT |
| figure with no code, data or source behind it | `figures-traceable` | CAUGHT |
| data changed after the figure was made | `figures-traceable` | CAUGHT |
| language of origin missing from the sources | `source-languages` | CAUGHT |
| checker skipped at standard level | `checker-ran` | CAUGHT |
| invented DOI | `dois-exist` | CAUGHT |
| retracted paper cited as valid | `retractions` | CAUGHT |
| conflated metadata (title of another work) | `metadata-and-corrections` | CAUGHT |
| shadow library refused | `tool` | CAUGHT |
| private address refused (SSRF) | `tool` | CAUGHT |
| forged fence neutralised | `tool` | CAUGHT |
| DOI with parentheses kept whole | `tool` | CAUGHT |
| reprint counted as a separate voice | `tool` | CAUGHT |

Measures the mechanical layer only. It does not measure research quality, which depends on the model and on reading.
