"""Étape 3 — Découpage (chunking) (stub).

Entry point planned: `python scripts/chunk_embed.py` (name of the course example);
the three strategies follow the course sheet "Les stratégies de découpage"
(strategies.py in the example).

Three strategies to compare, sizes in CHARACTERS (300 / 500 / 800, see config.yaml):
    1. taille_fixe  : a cut every N characters, with overlap (chevauchement)
    2. paragraphes  : whole paragraphs grouped up to about N characters
    3. titres       : one passage per section, the title kept as metadata;
                      sections that are too long are re-cut with taille_fixe
A passage never crosses a page/section boundary (otherwise the citation is wrong).

Title kept with the passage (course sheet advice):
    text_to_embed = f"{titre} : {texte}"         # the title helps the search
    metadata      = {"source": ..., "titre": ...} # and is used to cite the source

Evaluation (same 10 questions for every run):
    - hit@K : share of questions whose expected passage (file + page/section) is
      in the K first results (script boucle_k.py in the course example);
    - manual reading of 5 random passages: does each one have a complete meaning?

TODO (Étape 3):
    - [ ] implement the 3 strategies behind one function
    - [ ] comparison table strategy x size -> hit@K, number and length of passages
"""


def chunk_document(doc: dict, strategy: str, size: int, overlap: int) -> list[dict]:
    """Cut one cleaned document (data/clean/*.json) into passages (TODO Étape 3)."""
    raise NotImplementedError("Étape 3")
