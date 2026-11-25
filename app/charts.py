"""Étape 7 — The charts of the "Exploration" page (Altair). Each function: a table (pandas) -> one chart.

Rules followed (docs/CHOIX.md, Étape 7):
    - colours by role: language fr = blue, en = orange (validated for colour-blind readers); one colour when
      there is only one series; grey for what is not highlighted; one blue scale (light -> dark) for amounts;
    - bars rather than a pie: 4 or 11 values are easier to compare by length than by angle;
    - one axis per chart (two measures with different units -> two charts);
    - a tooltip on every mark; the page also shows each table ("Données du graphique").
Pure functions (no Streamlit): tested in tests/test_frontend.py.
"""
from __future__ import annotations

import altair as alt
import pandas as pd

BLUE, ORANGE = "#2a78d6", "#eb6834"      # categorical slots 1 and 2 (light mode)
GREY = "#c3c2b7"                          # marks that are not highlighted
INK2 = "#52514e"                          # secondary text / reference lines
SEQUENTIAL = ["#e8f1fd", "#86b6ef", "#2a78d6", "#104281"]   # one hue, light -> dark (amounts)
LANG = alt.Scale(domain=["fr", "en"], range=[BLUE, ORANGE])
LANG_LEGEND = alt.Legend(title="langue des passages", orient="top")
# Long names (documents, configurations) are written in full: Vega cuts them at 180 px and hides one
# label out of two when they are close (seen on the screenshots).
NAMES = alt.Axis(labelLimit=330, labelOverlap=False)


def passages_by_publisher(docs: pd.DataFrame) -> alt.Chart:
    """Passages per publisher, coloured by language: shows the weight of the English RFC."""
    agg = (docs.groupby(["editeur", "langue"], as_index=False)
           .agg(passages=("nb_passages", "sum"), documents=("source", "count")))
    return alt.Chart(agg).mark_bar(cornerRadiusEnd=4, height=14).encode(
        y=alt.Y("editeur:N", sort="-x", title=None, axis=NAMES),
        x=alt.X("passages:Q", title="nombre de passages"),
        color=alt.Color("langue:N", scale=LANG, legend=LANG_LEGEND),
        tooltip=[alt.Tooltip("editeur:N", title="éditeur"), "langue:N", "documents:Q", "passages:Q"],
    ).properties(height=alt.Step(20), title="Passages par éditeur")


def by_format(docs: pd.DataFrame) -> alt.HConcatChart:
    """Documents and passages per format: two charts, because the two numbers have different scales."""
    agg = docs.groupby("format", as_index=False).agg(documents=("source", "count"), passages=("nb_passages", "sum"))
    agg["format"] = agg["format"].str.upper()

    def bar(field: str, title: str) -> alt.Chart:
        return alt.Chart(agg).mark_bar(color=BLUE, cornerRadiusEnd=4, height=16).encode(
            y=alt.Y("format:N", sort="-x", title=None), x=alt.X(f"{field}:Q", title=title),
            tooltip=["format:N", "documents:Q", "passages:Q"],
        ).properties(width=230, height=alt.Step(24), title=title.capitalize())

    return alt.hconcat(bar("documents", "documents"), bar("passages", "passages"))


def length_histogram(passages: pd.DataFrame, target: int) -> alt.LayerChart:
    """Distribution of the passage sizes (course sheet), with the target size of the chunking."""
    bars = alt.Chart(passages).mark_bar(color=BLUE, cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
        x=alt.X("longueur:Q", bin=alt.Bin(step=20), title="longueur du passage (caractères)"),
        y=alt.Y("count():Q", title="nombre de passages"),
        tooltip=[alt.Tooltip("longueur:Q", bin=alt.Bin(step=20), title="longueur"),
                 alt.Tooltip("count():Q", title="passages")],
    )
    rule = alt.Chart(pd.DataFrame({"x": [target]})).mark_rule(color=INK2, strokeWidth=1.5).encode(x="x:Q")
    label = alt.Chart(pd.DataFrame({"x": [target], "t": [f"taille visée : {target}"]})).mark_text(
        align="right", dx=-6, dy=-6, color=INK2, baseline="top").encode(x="x:Q", y=alt.value(0), text="t:N")
    return (bars + rule + label).properties(height=260, title="Taille des passages indexés")


def keyword_totals(total: dict[str, int]) -> alt.Chart:
    df = pd.DataFrame({"mot_cle": list(total), "occurrences": list(total.values())})
    return alt.Chart(df).mark_bar(color=BLUE, cornerRadiusEnd=4, height=14).encode(
        y=alt.Y("mot_cle:N", sort="-x", title=None, axis=NAMES),
        x=alt.X("occurrences:Q", title="occurrences dans le corpus"),
        tooltip=[alt.Tooltip("mot_cle:N", title="mot-clé"), "occurrences:Q"],
    ).properties(height=alt.Step(20), title="Mots-clés du thème : total")


def keyword_heatmap(rows: pd.DataFrame, value: str = "pour_1000_mots") -> alt.Chart:
    """Documents x keywords ("thématiques par document"); per 1 000 words so that long RFC do not win alone."""
    title = "pour 1 000 mots" if value == "pour_1000_mots" else "occurrences"
    order = rows.drop_duplicates("document").sort_values(["editeur", "document"])["document"].tolist()
    return alt.Chart(rows).mark_rect(stroke="#fcfcfb", strokeWidth=1).encode(
        x=alt.X("mot_cle:N", title=None, sort=None, axis=alt.Axis(labelAngle=-40, labelOverlap=False, labelLimit=200)),
        y=alt.Y("document:N", title=None, sort=order, axis=NAMES),
        color=alt.Color(f"{value}:Q", title=title, scale=alt.Scale(range=SEQUENTIAL),
                        legend=alt.Legend(orient="top", gradientLength=220)),
        tooltip=["document:N", alt.Tooltip("editeur:N", title="éditeur"), alt.Tooltip("mot_cle:N", title="mot-clé"),
                 "occurrences:Q", alt.Tooltip("pour_1000_mots:Q", title="pour 1 000 mots")],
    ).properties(height=alt.Step(20), title=f"Mots-clés par document ({title})")


def projection(points: pd.DataFrame, highlight: str | None = None) -> alt.Chart:
    """Every passage as a point (PCA). Colour = language, or one document highlighted in blue."""
    if highlight:
        color = alt.condition(alt.datum.document == highlight, alt.value(BLUE), alt.value(GREY))
        order = alt.condition(alt.datum.document == highlight, alt.value(1), alt.value(0))
    else:
        color, order = alt.Color("langue:N", scale=LANG, legend=LANG_LEGEND), alt.value(0)
    return alt.Chart(points).mark_circle(size=16, opacity=0.7).encode(
        x=alt.X("x:Q", title="axe 1", axis=alt.Axis(labels=False, ticks=False)),
        y=alt.Y("y:Q", title="axe 2", axis=alt.Axis(labels=False, ticks=False)),
        color=color, order=order,
        tooltip=["document:N", alt.Tooltip("editeur:N", title="éditeur"), "localisation:N", "extrait:N"],
    ).properties(height=430, title="Les passages vus en 2 dimensions (ACP)").interactive()


def search_evaluation(rows: pd.DataFrame) -> alt.LayerChart:
    """Étape 3: hit@1 and hit@5 of each configuration (dumbbell: one line per configuration)."""
    order = rows.sort_values(["hit@5", "hit@1"], ascending=False)["configuration"].tolist()
    long = rows.melt(id_vars=["configuration", "retenue"], value_vars=["hit@1", "hit@5"], var_name="mesure",
                     value_name="score")
    y = alt.Y("configuration:N", sort=order, title=None, axis=NAMES)
    line = alt.Chart(rows).mark_rule(color=GREY, strokeWidth=2).encode(y=y, x="hit@1:Q", x2="hit@5:Q")
    dots = alt.Chart(long).mark_circle(size=90, opacity=1).encode(
        y=y, x=alt.X("score:Q", title="part des questions (21)", scale=alt.Scale(domain=[0, 1])),
        color=alt.Color("mesure:N", scale=alt.Scale(domain=["hit@1", "hit@5"], range=[ORANGE, BLUE]),
                        legend=alt.Legend(title=None, orient="top")),
        tooltip=["configuration:N", "mesure:N", alt.Tooltip("score:Q", format=".2f")])
    kept = alt.Chart(rows[rows["retenue"]]).mark_text(align="right", dx=-12, color=INK2, fontWeight="bold").encode(
        y=y, x="hit@1:Q", text=alt.value("retenue"))
    return (line + dots + kept).properties(height=alt.Step(20),
                                           title="Étape 3 : bon passage en 1re position (hit@1) et dans le top 5")


def llm_evaluation(rows: pd.DataFrame) -> alt.LayerChart:
    """Étape 5: quality (right answers with the right source) against time per question, both rounds."""
    rows = rows.assign(tour=rows["tour"].map({1: "1er tour", 2: "2e tour"}))
    base = alt.Chart(rows).encode(
        x=alt.X("duree_moyenne_s:Q", title="temps moyen par question (s)", scale=alt.Scale(zero=True)),
        y=alt.Y("justes_et_sourcees:Q", title="réponses justes et sourcées (sur 21)", scale=alt.Scale(domain=[0, 21])))
    dots = base.mark_point(size=110, filled=True, opacity=1).encode(
        color=alt.Color("tour:N", scale=alt.Scale(domain=["1er tour", "2e tour"], range=[BLUE, ORANGE]),
                        legend=alt.Legend(title=None, orient="top")),
        shape=alt.Shape("tour:N", scale=alt.Scale(range=["circle", "square"]), legend=None),
        tooltip=["combinaison:N", "justes_et_sourcees:Q", "justes:Q", "sans_citation:Q", "refus_q11:N",
                 alt.Tooltip("duree_moyenne_s:Q", title="secondes")])
    label = base.transform_filter(alt.datum.retenue).mark_text(align="left", dx=9, color=INK2, fontWeight="bold"
                                                               ).encode(text="llm:N")
    return (dots + label).properties(height=320, title="Étape 5 : qualité et vitesse des LLM")


def question_scores(sources: pd.DataFrame, with_citations: bool) -> alt.Chart:
    """Analytic mode for one question: similarity of each passage found, cited by the LLM or not.

    Dots and not bars: the scores are all between 0.8 and 0.9, a bar from 0 would hide the differences.
    """
    if with_citations:
        color = alt.Color("statut:N", scale=alt.Scale(domain=["cité [n]", "non cité"], range=[BLUE, GREY]),
                          legend=alt.Legend(title=None, orient="top"))
    else:
        color = alt.value(BLUE)
    return alt.Chart(sources).mark_circle(size=140, opacity=1).encode(
        y=alt.Y("passage:N", sort=None, title=None, axis=NAMES),
        x=alt.X("score:Q", title="similarité cosinus avec la question", scale=alt.Scale(zero=False, padding=12),
                axis=alt.Axis(tickCount=5, format=".3f")),
        color=color,
        tooltip=["passage:N", alt.Tooltip("score:Q", format=".3f"), "editeur:N", "extrait:N"],
    ).properties(height=alt.Step(30), title="Passages trouvés pour la question")
