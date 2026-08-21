# Project Neuter — Pass 14 Derived-Ledger Field Coverage

## Scope

This is a deterministic **coverage inventory**, not an analytical finding about quota semantics. It inventories every flattened field present in the two derived Pass 1 accounting ledgers and cross-references field-token use in active scripts. Lexical reference proves a tool touches a named field; it does not prove semantic adequacy.

## Result

| lane | derived ledger events | flattened field paths | fields with no active-tool lexical reference |
|---|---:|---:|---:|
| desktop | 58,161 | 27 | 0 |
| laptop | 69,489 | 27 | 0 |

## Remaining internal analysis surfaces

The inventory separates actual remaining field-level questions from presentation work. Fields with no lexical reference are candidates for scripted measurement; they are not automatically relevant to quota semantics. Before any final analytical visual layer, inspect `lexical_analysis_gaps.csv` and choose only fields that can discriminate an unresolved question.

## Files

- `ledger_field_inventory.csv` — completeness/null/type inventory plus tool touchpoints.
- `tool_field_cross_reference.csv` — active script × ledger-field lexical cross-reference.
- `lexical_analysis_gaps.csv` — unreferenced field candidates, not accusations of omission.
