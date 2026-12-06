"""Processes many proteins (pasted codes or a CSV), by sequence or by UniProt accession."""
import re

import pandas as pd

from utils.features import build_row, clean_sequence, to_dataframe, validate_sequence
from utils.uniprot import fetch_entry

MAX_ACCESSIONS = 300  # avoid overloading the public UniProt API
YES = {"si", "sí", "s", "yes", "1", "true"}
NO = {"no", "n", "0", "false"}
SPECIES_ALIASES = {"humano": "Humano", "human": "Humano", "raton": "Ratón", "ratón": "Ratón",
                   "mouse": "Ratón", "vaca": "Vaca", "cow": "Vaca"}


def parse_yes_no(value) -> bool:
    text = str(value).strip().lower()
    if text in YES:
        return True
    if text in NO:
        return False
    raise ValueError(f"no entendí '{value}': escribe si o no")


def parse_species(value) -> str:
    species = SPECIES_ALIASES.get(str(value).strip().lower())
    if species is None:
        raise ValueError(f"la especie '{value}' no está incluida (solo humano, ratón o vaca)")
    return species


def process(df: pd.DataFrame, progress=None):
    """Returns (info, X): one info row per input row, and features for the valid ones."""
    df = df.rename(columns=lambda c: c.strip().lower())
    if "secuencia" in df.columns:
        mode = "sequence"
    elif "accession" in df.columns:
        mode = "accession"
        if len(df) > MAX_ACCESSIONS:
            raise ValueError(f"Máximo {MAX_ACCESSIONS} códigos por archivo.")
    else:
        raise ValueError("No encontré la columna con las proteínas. El archivo necesita una columna llamada 'accession' "
                         "(con códigos de UniProt) o una llamada 'secuencia'. Mira «Cómo preparar el archivo».")

    info, rows = [], []
    for i, record in enumerate(df.to_dict("records")):
        if progress:
            progress((i + 1) / len(df))
        item = {"id": str(record.get("id") or record.get("accession") or f"fila {i + 1}")}
        try:
            if mode == "accession":
                entry = fetch_entry(str(record["accession"]))
                seq, species = entry["sequence"], entry["species"]
                reviewed, has_repeats = entry["reviewed"], entry["has_repeats"]
                item["nombre"] = entry["name"]
            else:
                seq = clean_sequence(record["secuencia"])
                species = parse_species(record.get("especie"))
                reviewed = parse_yes_no(record.get("revisada"))
                has_repeats = parse_yes_no(record.get("tiene_repeats"))
            problems = validate_sequence(seq)
            if problems:
                raise ValueError(" ".join(problems))
            row = build_row(seq, species, reviewed, has_repeats)
            rows.append(row)
            item.update(especie=species, revisada="sí" if reviewed else "no", longitud=len(seq),
                        desorden=row["frac_aa_desorden"], error=None)
        except (ValueError, KeyError) as error:
            item["error"] = str(error)
        info.append(item)

    return pd.DataFrame(info), (to_dataframe(rows) if rows else pd.DataFrame())


# Official UniProt accession format (https://www.uniprot.org/help/accession_numbers)
ACCESSION_RE = re.compile(r"^(?:[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9](?:[A-Z][A-Z0-9]{2}[0-9]){1,2})$")
# Copied along with the codes (column headers, row numbers): skipped without a warning
HEADER_WORDS = {"ACCESSION", "ENTRY", "ID", "CODIGO", "CÓDIGO", "UNIPROT", "CODE"}


def parse_accessions(text: str):
    """Splits pasted text into UniProt codes. Returns (codes without repeats, pieces that are not codes)."""
    pieces = [p.strip().upper() for p in re.split(r"[\s,;]+", text or "") if p.strip()]
    codes, ignored = [], []
    for piece in pieces:
        piece = piece.split("-")[0]  # isoform suffix, e.g. P69905-2
        if piece in HEADER_WORDS or piece.isdigit():
            continue
        if ACCESSION_RE.match(piece):
            if piece not in codes:
                codes.append(piece)
        else:
            ignored.append(piece)
    return codes, ignored
