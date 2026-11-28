# Synthesis Prompt: Ship-Spares Procurement Document Corpus

This document corpus was synthesized to test tool-assisted RAG over structured CSV catalogues and technical PDFs.
The generation model followed these constraints:
1. Tabular CSV with realistic marine engine part numbers (`INJ-9042`, `CYL-8820`, `BUSH-104`), suppliers, lead times, and unit prices.
2. Supplier terms with exact volume discount tiers (5% for 10-49, 15% for 50+), 12-month refurbished warranty, DAP Incoterms.
3. Emergency SOP with clear monetary approval thresholds (<$10k Superintendent, $10k-$50k Fleet Manager, >$50k Fleet Director) and a 20% expedite surcharge.
4. Deliberately exclude hull structural welding and crew payroll to test groundability and refusal fidelity.
