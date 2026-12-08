"""Event-driven records: work orders and shift logs written from what happened in the plant up to a given time.

Inputs are read only through the data layer, capped at `until`: cases and alerts from the graph (analytics output),
operator actions from the time-series read API. Never `key/`, scenarios or simulator internals.

    collect  -> Timeline   what happened up to `until`
    plan     -> records    deterministic: which work orders and shift logs, their times, outcomes and costs
    prompts  -> LLM jobs   one body per record (bodies are committed under documents/<PLANT>/records/raw/)
    write    -> graph      work order nodes, documents and searchable chunks (incremental: only what's new)

The same generator serves the batch run (until = the data's end) and, later, the live plant: run it again with a
later `until` and it adds only records for events after the last run, and closes work orders whose cases closed.

    python -m docgen.events plan     packs/<pack> [--until ISO]
    python -m docgen.events generate packs/<pack> [--until ISO]   # batch LLM bodies (docgen budget)
    python -m docgen.events collect                               # finish an interrupted batch
    python -m docgen.events write    packs/<pack> [--until ISO] [--rebuild]
"""
