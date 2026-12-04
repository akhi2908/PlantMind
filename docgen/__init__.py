"""Static document generation (manuals, SOPs, P&IDs, business data) for a plant pack.

Generic code: every process-specific setting, prompt and number comes from `packs/<pack>/docgen/`. Output goes to
`packs/<pack>/documents/` and is committed, so LLM-written documents are paid for once. Docgen never reads answer
keys, scenario files or analytics output.

    python -m docgen --help
"""
