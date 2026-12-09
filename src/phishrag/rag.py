"""Étape 5 — Recherche sémantique et RAG local.

Pipeline (course sheet, Étape 5):
    question -> vector (same model and "query: " prefix as the index) -> Chroma, cosine, Top-K
    -> prompt (numbered passages [1]..[K]) -> local LLM (Ollama) -> answer + sources.

The sources returned to the user always come from the passage METADATA (file, page or section),
never from the text written by the LLM: the LLM only writes numbers [1]..[K], and the code links
each number to its passage. A number outside 1..K is reported (`citations_invalides`).

Prompt rules (asked by the course and by the author):
    - answer only from the context (sentence of the course sheet, kept word for word);
    - if the answer is not in the context, say exactly « Je ne sais pas. »;
    - cite the passages with [1]..[K];
    - answer in French, even when the passage is in English (RFC);
    - low temperature (config.yaml, llm.temperature) and a fixed seed: reproducible answers.
    - v2 (18/11): EVERY sentence ends with [n], and one short example shows the expected form.

Widened context (improvement round, 18/11): search still uses the small passages of 300 characters
(precise vectors), but the LLM reads each passage with its neighbour before and after on the same
page / section (about 900 characters at most): lists and sentences cut by the 300-character window
become complete again. The sources (file + page) do not change.

LLM server: Ollama by default. Its native API (/api/chat) is used because it returns the number of
tokens and the durations: tokens per second (criterion "vitesse" of the course sheet) is then exact.
LM Studio (alternative) is called through its OpenAI-compatible API (/v1/chat/completions); the
speed is then measured with the wall-clock time.

Reformulation of the question (extra step before Étape 8, 25/11, OFF by default): before the search,
the same LLM (gemma4:e4b, no new model) splits the question into JSON {"recherche", "consigne"}:
"recherche" = what to look for (spelling corrected, same language, nothing added), used for the search
AND as the question read by the final LLM; "consigne" = the requested form (list, table, short...),
given ONLY to the final LLM, with the reminder that the rules ([n], refusal) do not change.
Any failure (invalid JSON, empty field, text longer than the question, time limit) -> the original
question is used, as if the switch were off.
"""
from __future__ import annotations

import json
import re
import time
import unicodedata
from dataclasses import asdict, dataclass
from functools import reduce

from phishrag.config import get_config, llm_settings

# --------------------------------------------------------------------------- #
# Prompt
# --------------------------------------------------------------------------- #
_INTRO = (
    "Tu es PhishRAG, un assistant qui répond à des questions sur l'hameçonnage et la sécurité de la messagerie.\n"
    "À partir uniquement du contexte fourni ci-dessous, réponds précisément à la question. "
    "Si la réponse n'y est pas, indique que tu ne sais pas : écris seulement « Je ne sais pas. »\n"
    "Règles :\n"
    "- N'utilise aucune connaissance extérieure au contexte. N'invente aucun chiffre, nom, date ou lien.\n"
)
# v1 (first comparison of Étape 5, 15/11): kept to reproduce the reference configuration.
SYSTEM_PROMPT_V1 = _INTRO + (
    "- Après chaque information, cite le numéro du passage entre crochets, par exemple [1] ou [2][4].\n"
    "- Réponds en français, même si le passage est en anglais.\n"
    "- Réponds en 2 à 5 phrases courtes."
)
# v2 (improvement round, 18/11): llama3.2:3b forgot [n] in 7 answers out of 22 with v1.
# The rule is stricter (EVERY sentence) and one short example shows the expected form: small
# models copy a form better than they follow an abstract rule. The example is on purpose about
# another subject (a library): its facts cannot be mistaken for facts of the corpus, and a number
# copied from it would be caught by evaluation.numbers_outside_context.
SYSTEM_PROMPT_V2 = _INTRO + (
    "- Chaque phrase qui donne une information doit finir par le numéro du passage d'où elle vient, "
    "entre crochets, par exemple [1] ou [2][4]. Une phrase sans numéro est interdite.\n"
    "- Réponds en français, même si le passage est en anglais.\n"
    "- Réponds en 2 à 5 phrases courtes.\n"
    "\n"
    "Exemple de la forme attendue (sujet sans rapport, ne réutilise jamais son contenu) :\n"
    "Contexte :\n"
    "[1] (exemple.pdf, page 2) La médiathèque ouvre du mardi au samedi.\n"
    "[2] (exemple.pdf, page 5) Le prêt de livres est gratuit pour les enfants.\n"
    "Question : Quand la médiathèque ouvre-t-elle et le prêt est-il payant pour les enfants ?\n"
    "Réponse : La médiathèque ouvre du mardi au samedi [1]. Le prêt de livres est gratuit pour les enfants [2]."
)
PROMPTS = {"v1": SYSTEM_PROMPT_V1, "v2": SYSTEM_PROMPT_V2}
SYSTEM_PROMPT = SYSTEM_PROMPT_V2   # prompt used by POST /ask (choice of the improvement round)
REFUSAL = "Je ne sais pas."


def format_context(hits: list) -> str:
    """Numbered passages: "[1] (fichier, page 2 — titre)\\ntexte". The LLM cites these numbers.

    When the context is widened (expand_context), the LLM reads `contexte` (passage + neighbours);
    the file and the page are the same, so the citation stays exact.
    """
    blocks = []
    for i, h in enumerate(hits, 1):
        where = f"{h.source}, {h.localisation}" + (f" — {h.titre}" if h.titre else "")
        text = (getattr(h, "contexte", "") or h.texte).strip()
        blocks.append(f"[{i}] ({where})\n{text}")
    return "\n\n".join(blocks)


# Added after the question only when the reformulation found a request of form. Why so explicit:
# a request such as "fais un tableau" could otherwise be read as "answer anyway"; the block says that
# only the FORM changes, and repeats the two rules that matter most (citations, refusal).
CONSIGNE_BLOCK = (
    "Consigne de présentation demandée par l'utilisateur : {consigne}\n"
    "Cette consigne change seulement la forme de la réponse (liste, tableau, longueur) ; elle remplace la règle "
    "« 2 à 5 phrases courtes ». Les autres règles ne changent pas : utilise uniquement le contexte, mets le numéro "
    "du passage [n] après chaque information (aussi dans chaque élément d'une liste ou case d'un tableau), réponds "
    "en français, et si la réponse n'est pas dans le contexte, écris seulement « Je ne sais pas. »"
)


def build_messages(question: str, hits: list, system_prompt: str | None = None, consigne: str = "") -> list[dict]:
    """System prompt + user message (context, question, and the request of form if there is one).

    Without consigne the messages are exactly those of Étape 5 (switch off = same answers).
    """
    user = f"Contexte :\n\n{format_context(hits)}\n\nQuestion : {question.strip()}\n\n"
    if consigne:
        user += CONSIGNE_BLOCK.format(consigne=consigne.strip()) + "\n\n"
    user += "Réponse :"
    return [{"role": "system", "content": system_prompt or SYSTEM_PROMPT}, {"role": "user", "content": user}]


# --------------------------------------------------------------------------- #
# Reformulation of the question (OFF by default; config.yaml, section reformulation)
# --------------------------------------------------------------------------- #
# The examples are on purpose about another subject (a library), like the example of prompt v2:
# their words cannot leak into a search on the corpus, and they do not copy a validation question.
REFORMULATION_PROMPT = (
    "Tu prépares la question d'un utilisateur avant une recherche dans des documents. "
    "Tu ne réponds JAMAIS à la question.\n"
    "Écris seulement un objet JSON avec deux champs :\n"
    "- \"recherche\" : ce qu'il faut chercher dans les documents. Corrige les fautes d'orthographe et les "
    "abréviations du langage oral. Garde la langue de la question (une question en anglais reste en anglais). "
    "Garde tous les mots importants : noms, sigles, numéros, dates. N'ajoute aucune idée, aucun mot-clé, aucune "
    "réponse. Retire seulement la demande de forme, les salutations, les remerciements et le récit personnel. "
    "Ne transforme pas la question en liste de mots-clés : si elle est déjà correcte et sans demande de forme, "
    "recopie-la mot pour mot.\n"
    "- \"consigne\" : la demande de forme de la réponse (liste, tableau, réponse courte, nombre de phrases ou de "
    "points…), en une phrase courte en français. Écris \"\" s'il n'y a aucune demande de forme.\n"
    "\n"
    "Exemples (sujet sans rapport) :\n"
    "Question : stp donne moi en tableau les horraires de la mediatheque le samedi\n"
    "{\"recherche\": \"horaires de la médiathèque le samedi\", \"consigne\": \"répondre sous forme de tableau\"}\n"
    "Question : Combien coûte l'abonnement annuel à la médiathèque ?\n"
    "{\"recherche\": \"Combien coûte l'abonnement annuel à la médiathèque ?\", \"consigne\": \"\"}\n"
    "Question : how long can i borow a dvd ? one sentence please\n"
    "{\"recherche\": \"how long can I borrow a DVD?\", \"consigne\": \"répondre en une phrase\"}"
)
# JSON schema given to Ollama ("format"): the server can then only write an object with these two
# text fields (structured output). The answer is still checked by parse_reformulation.
REFORMULATION_SCHEMA = {
    "type": "object",
    "properties": {"recherche": {"type": "string"}, "consigne": {"type": "string"}},
    "required": ["recherche", "consigne"],
}


def reformulation_messages(question: str) -> list[dict]:
    return [{"role": "system", "content": REFORMULATION_PROMPT},
            {"role": "user", "content": f"Question : {question.strip()}"}]


def parse_reformulation(text: str, question: str, max_consigne: int = 200,
                        max_extra: int = 20) -> tuple[str, str, str | None]:
    """Read the JSON written by the LLM -> (recherche, consigne, None), or (question, "", reason) on failure.

    Failures that fall back to the original question:
        - not JSON, not an object, "recherche" missing or not a text;
        - "recherche" empty (fewer than 3 characters);
        - "recherche" longer than the question + max_extra characters: the LLM probably ADDED
          something (an idea, an answer), which is forbidden. Corrections of spelling stay short.
    A consigne longer than max_consigne characters is cut (it goes into the final prompt).
    """
    raw = text.strip()
    if raw.startswith("```"):   # some models wrap the JSON in a code block
        raw = raw.strip("`").removeprefix("json").strip()
    try:
        data = json.loads(raw)
    except ValueError:
        return question, "", "réponse non JSON"
    if not isinstance(data, dict) or not isinstance(data.get("recherche"), str):
        return question, "", "champ « recherche » absent"
    consigne = data.get("consigne") or ""
    if not isinstance(consigne, str):
        return question, "", "champ « consigne » invalide"
    recherche, consigne = " ".join(data["recherche"].split()), " ".join(consigne.split())
    if len(recherche) < 3:
        return question, "", "recherche vide"
    if len(recherche) > len(question.strip()) + max_extra:
        return question, "", "recherche plus longue que la question (ajout possible)"
    if len(consigne) > max_consigne:
        consigne = consigne[:max_consigne].rsplit(" ", 1)[0] + "…"
    return recherche, consigne, None


@dataclass
class Reformulation:
    question_origine: str
    recherche: str          # text used for the search and given to the final LLM
    consigne: str           # request of form, given only to the final LLM ("" = none)
    utilisee: bool          # False = fallback: the original question was used
    repli: str | None       # reason of the fallback (None when the reformulation is used)
    duree_s: float
    modele: str
    reponse_brute: str = ""  # text written by the LLM (to understand a fallback)

    def to_dict(self) -> dict:
        return asdict(self)


# --------------------------------------------------------------------------- #
# Widened context: the passage found + its neighbours (same page / section)
# --------------------------------------------------------------------------- #
def join_overlapping(a: str, b: str, min_overlap: int = 10) -> str:
    """Join two consecutive passages without writing their overlap twice.

    With "taille fixe 300 / chevauchement 60", the end of passage n (about 60 characters) is
    also the start of passage n+1: the longest end of `a` that is a start of `b` is removed once.
    """
    a, b = a.rstrip(), b.lstrip()
    for k in range(min(len(a), len(b)), min_overlap - 1, -1):
        if a.endswith(b[:k]):
            return a + b[k:]
    return f"{a} {b}"


def widen(before: str | None, text: str, after: str | None, max_chars: int) -> str:
    """The passage with its neighbours, at most about `max_chars` characters.

    The passage found is always kept whole. If the neighbours are too long, the budget is
    shared: the end of the previous passage and the start of the next one are kept, cut at a
    space, with "…" to show the cut.
    """
    text = text.strip()
    whole = text
    if before:
        whole = join_overlapping(before, whole)
    if after:
        whole = join_overlapping(whole, after)
    if len(whole) <= max_chars:
        return whole
    head = whole[: whole.find(text)] if text in whole else ""
    tail = whole[whole.find(text) + len(text):] if text in whole else ""
    budget = max(0, max_chars - len(text))
    keep_head = min(len(head), budget // 2 + max(0, budget // 2 - len(tail)))
    keep_tail = min(len(tail), budget - keep_head)
    if keep_head < len(head):
        cut = head[len(head) - keep_head:]
        head = "…" + cut[cut.find(" ") + 1:] if " " in cut else ""
    if keep_tail < len(tail):
        cut = tail[:keep_tail]
        tail = cut[: cut.rfind(" ")] + "…" if " " in cut else ""
    return head + text + tail


def expand_context(store, hits: list, window: int = 1, max_chars: int = 900) -> list:
    """Fill hit.contexte with the passage and its `window` neighbours before and after.

    Search stays on the small passages (precise vectors); only the LLM reads more text. A
    neighbour is used only if it is on the SAME page / section (otherwise the citation "file +
    page" of [n] would be wrong). The sources shown to the user do not change.
    """
    neighbours = store.neighbours(hits, window)
    chain = lambda parts: reduce(join_overlapping, parts) if parts else None
    for h in hits:
        before, after = neighbours.get(h.id, ([], []))
        h.contexte = widen(chain(before), h.texte, chain(after), max_chars)
    return hits


# --------------------------------------------------------------------------- #
# Reading the answer
# --------------------------------------------------------------------------- #
CITATION = re.compile(r"\[(\d+(?:\s*[,;]\s*\d+)*)\]")


def normalize(text: str) -> str:
    """Lower case, no accents, one kind of quote, no spaces inside numbers: for simple comparisons."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).casefold()
    text = re.sub(r"[«»“”\"’‘`]", "'", text)
    text = re.sub(r"'\s*(\w{1,3})\s*'", lambda m: f"'{m[1]}'", text)  # « t » -> 't' (French quotes have inner spaces)
    text = re.sub(r"(?<=\d)[\s  ](?=\d{3}\b)", "", text)   # "300 000" -> "300000"
    text = re.sub(r"(\d)\s*h(?:\s*(\d{2}))?\b", lambda m: f"{m[1]}h{m[2] or ''}", text)  # "9 h 30" -> "9h30"
    text = re.sub(r"\s*%", "%", text)
    return re.sub(r"\s+", " ", text).strip()


def cited_numbers(text: str) -> list[int]:
    """Numbers cited by the LLM: [1], [2][4], [1, 3] -> in order of first appearance, no repeat."""
    out: list[int] = []
    for group in CITATION.findall(text):
        for n in re.split(r"\s*[,;]\s*", group):
            if int(n) not in out:
                out.append(int(n))
    return out


def is_refusal(text: str) -> bool:
    """Did the LLM say it does not know? (exact formula asked by the prompt, accents and case ignored)"""
    return "je ne sais pas" in normalize(text)


# --------------------------------------------------------------------------- #
# LLM client
# --------------------------------------------------------------------------- #
class LLMUnavailableError(RuntimeError):
    """The local LLM server does not answer (Ollama not started, model not downloaded...)."""


@dataclass
class LLMAnswer:
    text: str
    model: str
    prompt_tokens: int | None
    answer_tokens: int | None
    prompt_s: float | None      # time to read the prompt
    answer_s: float | None      # time to write the answer
    load_s: float | None        # time to load the model in memory (0 when it is already loaded)
    total_s: float

    @property
    def tokens_per_s(self) -> float | None:
        """Writing speed (criterion "vitesse" of the course sheet)."""
        if self.answer_tokens and self.answer_s:
            return round(self.answer_tokens / self.answer_s, 2)
        return None

    @property
    def prompt_tokens_per_s(self) -> float | None:
        if self.prompt_tokens and self.prompt_s:
            return round(self.prompt_tokens / self.prompt_s, 1)
        return None


class LLMClient:
    """Calls the active local LLM server of config.yaml (llm.active, or PHISHRAG_LLM)."""

    def __init__(self, settings: dict | None = None, model: str | None = None):
        self.settings = dict(settings or llm_settings())
        if model:
            self.settings["model"] = model
        self.model = self.settings["model"]
        self.provider = self.settings["provider"]
        self.timeout = self.settings.get("timeout_s", 600)

    def _options(self) -> dict:
        s = self.settings
        options = {"temperature": s["temperature"], "seed": s.get("seed", 42), "num_predict": s["max_tokens"],
                   "num_ctx": s.get("num_ctx", 4096)}
        if s.get("num_thread"):   # CPU threads of Ollama (config llm.num_thread); unset = Ollama's own choice
            options["num_thread"] = s["num_thread"]
        return options

    def warm_up(self) -> float:
        """Load the model in Ollama's memory now, so that the first question does not wait (~10 s on CPU).

        An empty prompt only loads the model. The same runner options as the questions are sent
        (num_ctx, num_thread): with other values, Ollama would load the model a second time.
        Returns the time taken, in seconds. LM Studio: nothing to do (the model is loaded in its window).
        """
        if self.provider != "ollama":
            return 0.0
        import httpx

        start = time.perf_counter()
        root = self.settings["base_url"].rstrip("/").removesuffix("/v1")
        payload = {"model": self.model, "prompt": "", "options": self._options()}
        if self.settings.get("keep_alive") is not None:
            payload["keep_alive"] = self.settings["keep_alive"]
        try:
            httpx.post(f"{root}/api/generate", json=payload, timeout=self.timeout).raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMUnavailableError(f"préchauffage impossible ({root}) : {exc}") from exc
        return time.perf_counter() - start

    def chat(self, messages: list[dict], *, schema: dict | None = None, options: dict | None = None,
             timeout: float | None = None) -> LLMAnswer:
        """One answer of the LLM.

        schema: JSON schema of the answer (Ollama "format", structured output) — used by the reformulation.
        options: values that replace those of config.yaml for this call (e.g. temperature 0).
        timeout: time limit of this call in seconds (default: llm.timeout_s).
        """
        import httpx

        start = time.perf_counter()
        timeout = timeout or self.timeout
        try:
            if self.provider == "ollama":
                return self._ollama(httpx, messages, start, schema, options or {}, timeout)
            return self._openai_compatible(httpx, messages, start, schema, options or {}, timeout)
        except httpx.ConnectError as exc:
            server = "Ollama (ollama serve)" if self.provider == "ollama" else "LM Studio"
            raise LLMUnavailableError(
                f"serveur LLM injoignable ({self.settings['base_url']}) : lancer {server}") from exc
        except httpx.TimeoutException as exc:  # otherwise FastAPI answers a bare "500 Internal Server Error"
            raise LLMUnavailableError(f"le LLM n'a pas répondu en {timeout:g} s") from exc
        except httpx.HTTPStatusError as exc:
            raise LLMUnavailableError(f"erreur du serveur LLM : {exc.response.text[:300]}") from exc

    def _ollama(self, httpx, messages, start, schema=None, options=None, timeout=None) -> LLMAnswer:
        # Native API: base_url is the OpenAI-compatible one (".../v1"); the native one is at the root.
        root = self.settings["base_url"].rstrip("/").removesuffix("/v1")
        payload = {"model": self.model, "messages": messages, "stream": False,
                   "options": {**self._options(), **(options or {})}}
        if schema:
            payload["format"] = schema
        # keep_alive (config llm.keep_alive, e.g. "1h"): Ollama keeps the model in memory that long after
        # the last question (default 5 min); otherwise the next question first reloads it (~10 s on CPU).
        if self.settings.get("keep_alive") is not None:
            payload["keep_alive"] = self.settings["keep_alive"]
        timeout = timeout or self.timeout
        # qwen3.5 and gemma4 "think" (write a long hidden reasoning) before answering: on CPU this
        # costs minutes per question. think=false turns it off; for a model that cannot think
        # (llama3.2, mistral) Ollama may refuse the field, so the request is sent again without it.
        if self.settings.get("think") is not None:
            payload["think"] = self.settings["think"]
        r = httpx.post(f"{root}/api/chat", timeout=timeout, json=payload)
        if r.status_code == 400 and "think" in payload and "think" in r.text:
            payload.pop("think")
            r = httpx.post(f"{root}/api/chat", timeout=timeout, json=payload)
        r.raise_for_status()
        d = r.json()
        sec = lambda key: d[key] / 1e9 if d.get(key) is not None else None  # Ollama gives nanoseconds
        return LLMAnswer(d["message"]["content"].strip(), self.model, d.get("prompt_eval_count"), d.get("eval_count"),
                         sec("prompt_eval_duration"), sec("eval_duration"), sec("load_duration"),
                         time.perf_counter() - start)

    def _openai_compatible(self, httpx, messages, start, schema=None, options=None, timeout=None) -> LLMAnswer:
        s, o = self.settings, options or {}
        body = {"model": self.model, "messages": messages, "temperature": o.get("temperature", s["temperature"]),
                "max_tokens": o.get("num_predict", s["max_tokens"]), "seed": o.get("seed", s.get("seed", 42))}
        if schema:  # LM Studio: structured output with the same JSON schema
            body["response_format"] = {"type": "json_schema", "json_schema": {"name": "reponse", "schema": schema}}
        r = httpx.post(s["base_url"].rstrip("/") + "/chat/completions", timeout=timeout or self.timeout,
                       headers={"Authorization": f"Bearer {s.get('api_key', '')}"}, json=body)
        r.raise_for_status()
        d = r.json()
        usage = d.get("usage") or {}
        total = time.perf_counter() - start
        return LLMAnswer(d["choices"][0]["message"]["content"].strip(), self.model, usage.get("prompt_tokens"),
                         usage.get("completion_tokens"), None, total, None, total)

    def memory_gb(self) -> float | None:
        """Memory used by the loaded model (Ollama /api/ps), criterion "taille" of the course sheet."""
        if self.provider != "ollama":
            return None
        import httpx

        root = self.settings["base_url"].rstrip("/").removesuffix("/v1")
        for m in httpx.get(f"{root}/api/ps", timeout=10).json().get("models", []):
            if m["name"] == self.model or m["name"] == f"{self.model}:latest":
                return round(m["size"] / 1e9, 2)
        return None


# --------------------------------------------------------------------------- #
# The RAG pipeline
# --------------------------------------------------------------------------- #
class RAGPipeline:
    """Search (VectorStore + query embedder) then generation (LLMClient), with the sources."""

    def __init__(self, store, embedder, llm: LLMClient, k: int | None = None, widen: bool | None = None,
                 system_prompt: str | None = None, reformulator: LLMClient | None = None):
        cfg = get_config()["retrieval"]
        self.store, self.embedder, self.llm = store, embedder, llm
        self.k = k or cfg["top_k"]
        self.widen = cfg.get("contexte_elargi", False) if widen is None else widen
        self.window = cfg.get("voisins", 1)
        self.max_chars = cfg.get("contexte_max_caracteres", 900)
        self.system_prompt = system_prompt or SYSTEM_PROMPT
        # The reformulation uses the SAME LLM by default (docs/CHOIX.md: no second model in memory).
        # Another client can be given only to measure a small model (scripts/compare_reformulation.py).
        self.reformulator = reformulator or llm
        self.reformulation_cfg = get_config().get("reformulation", {})

    def reformulate(self, question: str) -> Reformulation:
        """Split the question into {recherche, consigne}; on any failure, keep the original question."""
        cfg = self.reformulation_cfg
        options = {"temperature": cfg.get("temperature", 0), "seed": cfg.get("seed", 42),
                   "num_predict": cfg.get("max_tokens", 200)}
        start = time.perf_counter()
        model = getattr(self.reformulator, "model", "?")
        try:
            out = self.reformulator.chat(reformulation_messages(question), schema=REFORMULATION_SCHEMA,
                                         options=options, timeout=cfg.get("delai_s", 60))
        except LLMUnavailableError as exc:  # time limit, server error: the question goes on unchanged
            return Reformulation(question, question, "", False, f"LLM : {exc}",
                                 round(time.perf_counter() - start, 2), model)
        recherche, consigne, reason = parse_reformulation(out.text, question, cfg.get("consigne_max_caracteres", 200),
                                                          cfg.get("ajout_max_caracteres", 20))
        return Reformulation(question, recherche, consigne, reason is None, reason,
                             round(time.perf_counter() - start, 2), model, out.text)

    def retrieve(self, question: str, k: int | None = None) -> list:
        vector = self.embedder.embed_queries([question])[0]
        hits = self.store.search(vector, k or self.k, self.embedder.model_name)
        if self.widen:
            expand_context(self.store, hits, self.window, self.max_chars)
        return hits

    def answer(self, question: str, k: int | None = None, reformulate: bool = False) -> dict:
        """Search + answer. reformulate=True: search with the rewritten question, consigne to the final LLM."""
        start = time.perf_counter()
        ref = self.reformulate(question) if reformulate else None
        asked = ref.recherche if ref else question
        consigne = ref.consigne if ref else ""
        search_start = time.perf_counter()
        hits = self.retrieve(asked, k)
        search_ms = (time.perf_counter() - search_start) * 1000
        llm = self.llm.chat(build_messages(asked, hits, self.system_prompt, consigne))
        cited = cited_numbers(llm.text)
        valid = [n for n in cited if 1 <= n <= len(hits)]
        refusal = is_refusal(llm.text)
        sources = []
        for i, h in enumerate(hits, 1):
            sources.append({"numero": i, "citee": i in valid, **h.to_dict()})
        return {
            "question": question, "reponse": llm.text, "refus": refusal,
            "citations": valid, "citations_invalides": [n for n in cited if n not in valid],
            "sans_citation": not refusal and not valid,
            "sources": sources, "contexte_elargi": self.widen,
            "reformulation": ref.to_dict() if ref else None,
            "modele_llm": llm.model, "modele_embedding": self.embedder.model_name,
            "tokens_prompt": llm.prompt_tokens, "tokens_reponse": llm.answer_tokens,
            "tokens_par_s": llm.tokens_per_s, "tokens_prompt_par_s": llm.prompt_tokens_per_s,
            "duree_recherche_ms": round(search_ms, 1), "duree_llm_s": round(llm.total_s, 2),
            "duree_chargement_s": round(llm.load_s, 2) if llm.load_s is not None else None,
            "duree_totale_s": round(time.perf_counter() - start, 2),
        }
