"""Document manifest: `packs/<pack>/documents/index.yaml`, written by docgen and read by document ingest.

Each entry is one revision of one document. `file` is the text that is chunked and embedded (Markdown); other
files (drawings, CSV data) are `attachments`. Paths are relative to the documents folder.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field

from shared.schema.nodes import DocStatus


class _S(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DocEntry(_S):
    id: str = Field(description="doc:[<plant>:]<number>@<revision>")
    doc_type: str
    title: str
    revision: str
    doc_date: date
    author: str
    status: DocStatus = DocStatus.CURRENT
    file: str
    attachments: list[str] = Field(default_factory=list)
    describes: list[str] = Field(description="Node ids of the assets the document covers")
    supersedes: str | None = None


class SparePartsFile(_S):
    plant: str
    file: str = Field(description="CSV: part_id, name, equipment_class, fits (';'-separated node ids), stock, "
                                  "lead_time_days, unit_cost")


class DocumentIndex(_S):
    pack: str
    documents: list[DocEntry] = Field(default_factory=list)
    spare_parts: list[SparePartsFile] = Field(default_factory=list)


def load_index(documents_dir: Path) -> DocumentIndex:
    return DocumentIndex(**yaml.safe_load((Path(documents_dir) / "index.yaml").read_text()))


def write_index(documents_dir: Path, index: DocumentIndex) -> None:
    data = index.model_dump(mode="json", exclude_defaults=False)
    (Path(documents_dir) / "index.yaml").write_text(
        "# Written by `python -m docgen index`. Read by knowledge.ingest.documents.\n"
        + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=120))
