"""Queries the public UniProt REST API (https://rest.uniprot.org)."""
import requests
import streamlit as st

URL = "https://rest.uniprot.org/uniprotkb/{accession}.json"
TAXID_TO_SPECIES = {9606: "Humano", 10090: "Ratón", 9913: "Vaca"}


def parse_entry(data: dict) -> dict:
    """Extracts what the model needs from a UniProt JSON entry."""
    entry_type = data.get("entryType", "").lower()
    description = data.get("proteinDescription", {})
    name = (description.get("recommendedName", {}).get("fullName", {}).get("value")
            or next((n.get("fullName", {}).get("value")
                     for n in description.get("submissionNames", [])), None)
            or "sin nombre")
    return {
        "accession": data.get("primaryAccession"),
        "name": name,
        "organism": data.get("organism", {}).get("scientificName", "desconocido"),
        "species": TAXID_TO_SPECIES.get(data.get("organism", {}).get("taxonId")),
        "sequence": data.get("sequence", {}).get("value", ""),
        "reviewed": "unreviewed" not in entry_type and "reviewed" in entry_type,
        "has_repeats": any(f.get("type") == "Repeat" for f in data.get("features", [])),
    }


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def fetch_entry(accession: str) -> dict:
    """Returns the parsed entry or raises ValueError with a user-facing message."""
    accession = accession.strip().upper()
    if not accession:
        raise ValueError("Escribe un código de UniProt, por ejemplo P69905.")
    try:
        response = requests.get(URL.format(accession=accession), timeout=20)
    except requests.RequestException:
        raise ValueError("No fue posible conectarse con UniProt. Intenta de nuevo en un momento, o usa la pestaña de secuencia.")
    if response.status_code in (400, 404):
        raise ValueError(f"No encontré el código {accession} en UniProt. Revisa que esté bien escrito (por ejemplo P69905).")
    if response.status_code != 200:
        raise ValueError(f"UniProt respondió con un error ({response.status_code}). Intenta más tarde.")
    entry = parse_entry(response.json())
    if entry["species"] is None:
        raise ValueError(f"{accession} es una proteína de {entry['organism']}. "
                         "La app solo sirve para proteínas de humano, ratón y vaca.")
    return entry
