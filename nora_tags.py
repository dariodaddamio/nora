"""Controlled tag vocabulary: resolve, assign with confidence, flag for review, propose and apply changes.

Stdlib only, so `python3 nora_tags.py` runs before `pip install -r requirements.txt`.
CLI: python nora_tags.py prompt | assign | check  (JSON on stdin/stdout).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent
FACET_ORDER = ("domain", "topic", "tool", "intent", "medium", "source")
DERIVED_FACETS = frozenset({"medium", "source"})


class VocabularyError(ValueError):
    pass


@dataclass(frozen=True)
class Term:
    id: str
    facet: str
    label: str
    aliases: tuple[str, ...] = ()
    parent: Optional[str] = None
    status: str = "active"
    replaced_by: Optional[str] = None
    hint: str = ""


@dataclass(frozen=True)
class Rules:
    accept_confidence: float = 0.6
    suggest_confidence: float = 0.35
    required_facets: tuple[str, ...] = ("domain", "topic")
    max_per_facet: Mapping[str, int] = field(default_factory=lambda: {"domain": 1, "topic": 4, "tool": 3, "intent": 1})
    term_min_notes: int = 3
    entity_min_notes: int = 2
    cluster_similarity: float = 0.55
    merge_similarity: float = 0.92


@dataclass(frozen=True)
class Vocabulary:
    version: int
    updated: str
    facets: Mapping[str, str]
    terms: Mapping[str, Term]
    stop: frozenset[str]
    rules: Rules
    index: Mapping[str, str]

    def active(self, facet: Optional[str] = None) -> list[Term]:
        return [t for t in self.terms.values() if t.status == "active" and (facet is None or t.facet == facet)]


@dataclass(frozen=True)
class TagResult:
    tags: list[str]
    confidence: dict[str, float]
    suggested: dict[str, float]
    unmatched: list[str]
    review: bool
    reasons: list[str]
    vocabulary_version: int

    def tagging_block(self) -> dict[str, Any]:
        return {
            "vocabulary_version": self.vocabulary_version,
            "confidence": self.confidence,
            "suggested": self.suggested,
            "unmatched": self.unmatched,
            "review": self.review,
            "reasons": self.reasons,
        }


def _singular(word: str) -> str:
    if len(word) <= 3 or word.endswith(("ss", "us", "is")):
        return word
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("ches", "shes", "xes", "sses")):
        return word[:-2]
    if word.endswith("s"):
        return word[:-1]
    return word


def slug(raw: str) -> str:
    value = str(raw or "").strip().lower().lstrip("#")
    value = re.sub(r"[\s_]+", "-", value)
    value = re.sub(r"[^a-z0-9.+/-]", "", value)
    value = re.sub(r"-{2,}", "-", value).strip("-./")
    return value


def term_key(raw: str) -> str:
    body = slug(raw).split("/")[-1]
    if not body:
        return ""
    parts = body.split("-")
    parts[-1] = _singular(parts[-1])
    return "".join(parts).replace(".", "")


def _split_prefix(raw: str) -> tuple[Optional[str], str]:
    value = slug(raw)
    if "/" in value:
        prefix, body = value.split("/", 1)
        return prefix, body
    return None, value


def vocabulary_path(env: Optional[Mapping[str, str]] = None) -> Path:
    """VOCABULARY_PATH, then vocabulary.json in the repo, then the shipped example."""
    environ = os.environ if env is None else env
    configured = (environ.get("VOCABULARY_PATH") or "").strip()
    if configured:
        path = Path(configured)
        if not path.is_absolute():
            path = REPO_ROOT / path
        if not path.is_file():
            raise VocabularyError(f"VOCABULARY_PATH does not exist: {path}")
        return path
    own =REPO_ROOT / "vocabulary.json"
    return own if own.is_file() else REPO_ROOT / "vocabulary.example.json"


def load_vocabulary(path: Optional[Path] = None, env: Optional[Mapping[str, str]] = None) -> Vocabulary:
    target = Path(path) if path is not None else vocabulary_path(env)
    return parse_vocabulary(json.loads(target.read_text(encoding="utf-8")))


def parse_vocabulary(data: Mapping[str, Any]) -> Vocabulary:
    try:
        version = int(data["version"])
    except (KeyError, TypeError, ValueError) as exc:
        raise VocabularyError("vocabulary needs an integer version") from exc
    facets = dict(data.get("facets") or {})
    for name in FACET_ORDER:
        if name not in facets:
            raise VocabularyError(f"vocabulary is missing facet {name!r}")
    raw_rules = dict(data.get("rules") or {})
    defaults = Rules()
    rules = Rules(
        accept_confidence=float(raw_rules.get("accept_confidence", defaults.accept_confidence)),
        suggest_confidence=float(raw_rules.get("suggest_confidence", defaults.suggest_confidence)),
        required_facets=tuple(raw_rules.get("required_facets", defaults.required_facets)),
        max_per_facet={**defaults.max_per_facet, **dict(raw_rules.get("max_per_facet") or {})},
        term_min_notes=int(raw_rules.get("term_min_notes", defaults.term_min_notes)),
        entity_min_notes=int(raw_rules.get("entity_min_notes", defaults.entity_min_notes)),
        cluster_similarity=float(raw_rules.get("cluster_similarity", defaults.cluster_similarity)),
        merge_similarity=float(raw_rules.get("merge_similarity", defaults.merge_similarity)),
    )
    terms: dict[str, Term] = {}
    for facet, rows in dict(data.get("terms") or {}).items():
        if facet not in facets:
            raise VocabularyError(f"terms use unknown facet {facet!r}")
        for row in rows:
            body = slug(row["id"])
            if not body or "/" in body:
                raise VocabularyError(f"bad term id {row.get('id')!r} in facet {facet}")
            tid = f"{facet}/{body}"
            if tid in terms:
                raise VocabularyError(f"duplicate term {tid}")
            parent = row.get("parent")
            terms[tid] = Term(
                id=tid,
                facet=facet,
                label=str(row.get("label") or body),
                aliases=tuple(str(a) for a in row.get("aliases", [])),
                parent=f"domain/{slug(parent)}" if parent else None,
                status=str(row.get("status", "active")),
                replaced_by=row.get("replaced_by"),
                hint=str(row.get("hint", "")),
            )
    for term in terms.values():
        if term.facet == "topic" and term.status == "active":
            if not term.parent or term.parent not in terms:
                raise VocabularyError(f"{term.id} needs a parent domain that exists")
        if term.status == "retired":
            if not term.replaced_by or term.replaced_by not in terms:
                raise VocabularyError(f"{term.id} is retired without a replaced_by term")
        elif term.status != "active":
            raise VocabularyError(f"{term.id} has unknown status {term.status!r}")
    index: dict[str, str] = {}
    for term in terms.values():
        if term.facet in DERIVED_FACETS:
            continue
        target = term.id
        seen = 0
        while terms[target].status == "retired":
            target = str(terms[target].replaced_by)
            seen += 1
            if seen > len(terms):
                raise VocabularyError(f"replaced_by loop at {term.id}")
        for raw in (term.id.split("/", 1)[1], term.label, *term.aliases):
            key = term_key(raw)
            if not key:
                continue
            if key in index and index[key] != target:
                raise VocabularyError(f"{raw!r} resolves to both {index[key]} and {target}")
            index[key] = target
    stop = frozenset(term_key(s) for s in data.get("stop", []) if term_key(s))
    clash = sorted(stop & set(index))
    if clash:
        raise VocabularyError(f"stop words also resolve to terms: {clash}")
    return Vocabulary(
        version=version,
        updated=str(data.get("updated", "")),
        facets=facets,
        terms=terms,
        stop=stop,
        rules=rules,
        index=index,
    )


def resolve(raw: str, vocab: Vocabulary) -> Optional[str]:
    key = term_key(_split_prefix(raw)[1])
    if not key or key in vocab.stop:
        return None
    return vocab.index.get(key)


def derive_medium_source(url: Optional[str], intake_type: Optional[str] = None) -> list[str]:
    kind = (intake_type or "").strip().lower()
    if not url:
        medium = {"image": "image", "video": "video", "audio": "audio"}.get(kind, "text")
        return [f"medium/{medium}"]
    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    path = parsed.path.lower()
    if host.endswith("instagram.com"):
        medium = "reel" if ("/reel" in path or kind in {"instagram", "video"}) else "post"
        source = "instagram"
    elif host in {"x.com", "twitter.com", "mobile.twitter.com"}:
        medium, source = "post", "x"
    elif host in {"youtube.com", "youtu.be"}:
        medium, source = "video", "youtube"
    elif host.endswith("tiktok.com"):
        medium, source = "video", "tiktok"
    elif host == "github.com":
        medium, source = "repo", "github"
    elif host.endswith("linkedin.com"):
        medium, source = "post", "linkedin"
    else:
        medium = {"image": "image", "video": "video"}.get(kind, "article")
        source = "web"
    return [f"medium/{medium}", f"source/{source}"]


def _proposal(item: Any) -> tuple[str, Optional[float]]:
    if isinstance(item, Mapping):
        raw = str(item.get("tag") or item.get("name") or "")
        try:
            conf = float(item.get("confidence"))
        except (TypeError, ValueError):
            conf = None
        return raw, conf
    return str(item or ""), None


def assign_tags(
    proposals: Iterable[Any],
    vocab: Vocabulary,
    *,
    url: Optional[str] = None,
    intake_type: Optional[str] = None,
    default_confidence: float = 0.5,
) -> TagResult:
    rules = vocab.rules
    best: dict[str, float] = {}
    unmatched: list[str] = []
    for item in proposals or []:
        raw, conf = _proposal(item)
        if not raw.strip():
            continue
        conf = max(0.0, min(1.0, default_confidence if conf is None else conf))
        hit = resolve(raw, vocab)
        if hit is None:
            body = slug(_split_prefix(raw)[1])
            if body and term_key(body) not in vocab.stop and body not in unmatched:
                unmatched.append(body)
            continue
        best[hit] = max(best.get(hit, 0.0), conf)

    accepted: dict[str, float] = {}
    suggested: dict[str, float] = {}
    by_facet: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for tid, conf in best.items():
        by_facet[vocab.terms[tid].facet].append((tid, conf))
    for facet, rows in by_facet.items():
        rows.sort(key=lambda r: (-r[1], r[0]))
        cap = int(rules.max_per_facet.get(facet, 3))
        taken = 0
        for tid, conf in rows:
            if conf >= rules.accept_confidence and taken < cap:
                accepted[tid] = round(conf, 2)
                taken += 1
            elif conf >= rules.suggest_confidence:
                suggested[tid] = round(conf, 2)

    if not any(vocab.terms[t].facet == "domain" for t in accepted):
        parents = Counter()
        for tid, conf in accepted.items():
            parent = vocab.terms[tid].parent
            if parent:
                parents[parent] = max(parents[parent], conf)
        if parents:
            parent, conf = sorted(parents.items(), key=lambda r: (-r[1], r[0]))[0]
            accepted[parent] = conf
            suggested.pop(parent, None)

    for tid in derive_medium_source(url, intake_type):
        if tid in vocab.terms:
            accepted[tid] = 1.0

    reasons = []
    for facet in rules.required_facets:
        if not any(vocab.terms[t].facet == facet for t in accepted):
            low = any(vocab.terms[t].facet == facet for t in suggested)
            reasons.append(f"low-confidence-{facet}" if low else f"missing-{facet}")
    order = {f: i for i, f in enumerate(FACET_ORDER)}
    tags = sorted(accepted, key=lambda t: (order[vocab.terms[t].facet], -accepted[t], t))
    return TagResult(
        tags=tags,
        confidence={t: accepted[t] for t in tags},
        suggested=dict(sorted(suggested.items(), key=lambda r: (-r[1], r[0]))),
        unmatched=unmatched,
        review=bool(reasons),
        reasons=reasons,
        vocabulary_version=vocab.version,
    )


def match_text_terms(text: str, vocab: Vocabulary, *, confidence: float = 0.6) -> list[dict[str, Any]]:
    """Exact vocabulary hits in short text (titles), as proposals for assign_tags."""
    words = re.findall(r"[a-z0-9.+]+", (text or "").lower())
    found: dict[str, float] = {}
    for size in (3, 2, 1):
        for i in range(len(words) - size + 1):
            hit = resolve("-".join(words[i : i + size]), vocab)
            if hit:
                found.setdefault(hit, confidence)
    return [{"tag": t, "confidence": c} for t, c in found.items()]


def prompt_block(vocab: Vocabulary) -> str:
    lines = [
        f"Tag vocabulary v{vocab.version}. Use only these ids; never invent one.",
        'Return tags as [{"tag":"<facet>/<id>","confidence":0.0-1.0}]: exactly 1 domain, 1-4 topic, 0-3 tool, 1 intent.',
        "Confidence is how sure you are the note is mainly about that term. If nothing fits, return fewer tags with honest low confidence.",
    ]
    for facet in ("domain", "topic", "tool", "intent"):
        terms = vocab.active(facet)
        if not terms:
            continue
        if facet == "topic":
            groups: dict[str, list[str]] = defaultdict(list)
            for t in terms:
                groups[str(t.parent).split("/", 1)[1]].append(t.id.split("/", 1)[1])
            lines.append("topic: " + "; ".join(f"{d}: {', '.join(sorted(ids))}" for d, ids in sorted(groups.items())))
        elif facet == "intent":
            lines.append("intent: " + ", ".join(f"{t.id.split('/', 1)[1]} ({t.hint})" if t.hint else t.id.split("/", 1)[1] for t in terms))
        else:
            lines.append(f"{facet}: " + ", ".join(sorted(t.id.split("/", 1)[1] for t in terms)))
    return "\n".join(lines)


def _unit(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def cluster_notes(vectors: Mapping[str, list[float]], threshold: float) -> list[list[str]]:
    """Average-linkage agglomerative clustering on cosine similarity; stops below threshold."""
    ids = sorted(vectors)
    unit = {i: _unit(vectors[i]) for i in ids}
    clusters: dict[int, list[str]] = {n: [i] for n, i in enumerate(ids)}
    sim: dict[tuple[int, int], float] = {}
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            sim[(a, b)] = _dot(unit[ids[a]], unit[ids[b]])
    while len(clusters) > 1:
        pair, score = max(sim.items(), key=lambda kv: kv[1], default=(None, -1.0))
        if pair is None or score < threshold:
            break
        a, b = pair
        size_a, size_b = len(clusters[a]), len(clusters[b])
        clusters[a] = clusters[a] + clusters.pop(b)
        for c in list(clusters):
            if c in (a, b):
                continue
            sa = sim.pop((min(a, c), max(a, c)))
            sb = sim.pop((min(b, c), max(b, c)))
            sim[(min(a, c), max(a, c))] = (sa * size_a + sb * size_b) / (size_a + size_b)
        sim.pop((a, b), None)
    return sorted((sorted(m) for m in clusters.values()), key=lambda m: (-len(m), m))


def cluster_into(vectors: Mapping[str, list[float]], count: int) -> list[list[str]]:
    """Average-linkage clustering that stops at `count` groups.

    The closest remaining pair is merged until only `count` groups are left, including a
    negative pair, so the remainder is not left as more groups than the owner asked to name.
    """
    if count < 1 or len(vectors) <= count:
        return cluster_notes(vectors, threshold=2.0)
    ids = sorted(vectors)
    unit = {i: _unit(vectors[i]) for i in ids}
    clusters: dict[int, list[str]] = {n: [i] for n, i in enumerate(ids)}
    sim: dict[tuple[int, int], float] = {}
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            sim[(a, b)] = _dot(unit[ids[a]], unit[ids[b]])
    while len(clusters) > count:
        pair, _score = max(sim.items(), key=lambda kv: kv[1], default=(None, -1.0))
        if pair is None:
            break
        a, b = pair
        size_a, size_b = len(clusters[a]), len(clusters[b])
        clusters[a] = clusters[a] + clusters.pop(b)
        for c in list(clusters):
            if c in (a, b):
                continue
            sa = sim.pop((min(a, c), max(a, c)))
            sb = sim.pop((min(b, c), max(b, c)))
            sim[(min(a, c), max(a, c))] = (sa * size_a + sb * size_b) / (size_a + size_b)
        sim.pop((a, b), None)
    return sorted((sorted(m) for m in clusters.values()), key=lambda m: (-len(m), m))


def topic_centroids(
    notes: list[Mapping[str, Any]],
    vectors: Mapping[str, list[float]],
) -> dict[str, list[float]]:
    """One unit vector per topic tag, from notes that already carry that tag."""
    grouped: dict[str, list[list[float]]] = defaultdict(list)
    for note in notes:
        nid = str(note["id"])
        if nid not in vectors:
            continue
        for tag in note.get("tags", []):
            if str(tag).startswith("topic/"):
                grouped[str(tag)].append(_unit(vectors[nid]))
    centroids = {}
    for tag, vecs in grouped.items():
        if not vecs:
            continue
        centroids[tag] = _unit([sum(col) / len(vecs) for col in zip(*vecs)])
    return centroids


def nearest_topic(
    vector: list[float],
    centroids: Mapping[str, list[float]],
    threshold: float = 0.5,
) -> Optional[tuple[str, float]]:
    """The closest topic at or above `threshold`. None when every topic is farther."""
    if not centroids:
        return None
    unit = _unit(vector)
    tag, score = max(((tag, _dot(unit, centroids[tag])) for tag in centroids), key=lambda row: row[1])
    if score < threshold:
        return None
    return tag, score


def propose_vocabulary(
    notes: list[Mapping[str, Any]],
    vocab: Vocabulary,
    vectors: Optional[Mapping[str, list[float]]] = None,
) -> list[dict[str, Any]]:
    """Owner-approval proposals. Each note: id, tags, unmatched, entities [{name, kind}]."""
    rules = vocab.rules
    proposals: list[dict[str, Any]] = []
    raw_notes: dict[str, set[str]] = defaultdict(set)
    tool_notes: dict[str, set[str]] = defaultdict(set)
    term_notes: dict[str, set[str]] = defaultdict(set)
    for note in notes:
        nid = str(note["id"])
        for raw in note.get("unmatched", []):
            key = term_key(raw)
            if key and key not in vocab.stop:
                raw_notes[slug(raw)].add(nid)
        for ent in note.get("entities", []) or []:
            name = ent.get("name") if isinstance(ent, Mapping) else ent
            kind = (ent.get("kind") if isinstance(ent, Mapping) else "") or ""
            if name and kind in {"tool", "brand"} and resolve(str(name), vocab) is None:
                tool_notes[slug(name)].add(nid)
        for tag in note.get("tags", []):
            term_notes[tag].add(nid)

    domains_by_note = {
        str(n["id"]): [t for t in n.get("tags", []) if str(t).startswith("domain/")] for n in notes
    }

    def parent_of(ids: Iterable[str]) -> Optional[str]:
        counts = Counter(d for i in ids for d in domains_by_note.get(i, ()))
        if not counts:
            return None
        return sorted(counts.items(), key=lambda r: (-r[1], r[0]))[0][0].split("/", 1)[1]

    grouped: dict[str, set[str]] = defaultdict(set)
    labels: dict[str, Counter] = defaultdict(Counter)
    for raw, ids in raw_notes.items():
        grouped[term_key(raw)] |= ids
        labels[term_key(raw)][raw] += len(ids)
    for key, ids in sorted(grouped.items()):
        if len(ids) >= rules.term_min_notes:
            proposals.append({
                "action": "add",
                "facet": "topic",
                "term": labels[key].most_common(1)[0][0],
                "aliases": sorted(set(labels[key]) - {labels[key].most_common(1)[0][0]}),
                "parent": parent_of(ids),
                "evidence": sorted(ids),
            })
    for name, ids in sorted(tool_notes.items()):
        if len(ids) >= rules.entity_min_notes and not any(p["term"] == name for p in proposals):
            proposals.append({"action": "add", "facet": "tool", "term": name, "aliases": [], "evidence": sorted(ids)})

    for term in vocab.active():
        if term.facet not in {"topic", "tool"}:
            continue
        if not term_notes.get(term.id):
            proposals.append({"action": "retire", "facet": term.facet, "term": term.id, "evidence": []})

    if vectors:
        known = {nid: vectors[nid] for nid in (str(n["id"]) for n in notes) if nid in vectors}
        centroids = {}
        for tid, ids in term_notes.items():
            if tid in vocab.terms and vocab.terms[tid].facet in {"topic", "tool"}:
                vecs = [_unit(known[i]) for i in ids if i in known]
                if len(vecs) >= 2:
                    centroids[tid] = _unit([sum(col) / len(vecs) for col in zip(*vecs)])
        names = sorted(centroids)
        for i, a in enumerate(names):
            for b in names[i + 1 :]:
                score = _dot(centroids[a], centroids[b])
                if score >= rules.merge_similarity:
                    keep, drop = sorted((a, b), key=lambda t: (-len(term_notes[t]), t))
                    proposals.append({
                        "action": "merge",
                        "facet": vocab.terms[keep].facet,
                        "term": keep,
                        "merge": drop,
                        "similarity": round(score, 3),
                        "evidence": sorted(term_notes[drop]),
                    })
        tags_by_note = {str(n["id"]): set(n.get("tags", [])) for n in notes}
        unmatched_by_note = {str(n["id"]): [slug(u) for u in n.get("unmatched", [])] for n in notes}
        for members in cluster_notes(known, rules.cluster_similarity):
            if len(members) < rules.term_min_notes:
                continue
            topic_counts = Counter(t for m in members for t in tags_by_note.get(m, ()) if t.startswith("topic/"))
            if topic_counts and topic_counts.most_common(1)[0][1] * 2 >= len(members):
                continue
            words = Counter(u for m in members for u in set(unmatched_by_note.get(m, [])))
            shared = [w for w, n in words.most_common() if n >= 2][:5]
            proposals.append({
                "action": "add-cluster",
                "facet": "topic",
                "term": shared[0] if shared else None,
                "label_candidates": shared,
                "parent": parent_of(members),
                "evidence": members,
            })
    for proposal in proposals:
        proposal["id"] = proposal_id(proposal)
    return proposals


def proposal_id(proposal: Mapping[str, Any]) -> str:
    """Stable across runs, so a rejected proposal is not posted again."""
    action = str(proposal.get("action"))
    if action == "add-cluster":
        key = "|".join(sorted(str(e) for e in proposal.get("evidence", []))[:3])
    else:
        key = f"{proposal.get('facet')}|{slug(str(proposal.get('term') or ''))}|{proposal.get('merge') or ''}"
    return "prop_" + hashlib.sha1(f"{action}|{key}".encode("utf-8")).hexdigest()[:10]


def apply_proposal(data: Mapping[str, Any], proposal: Mapping[str, Any], *, approved_by: str = "", today: str = "") -> dict[str, Any]:
    """Return the vocabulary file content with one approved proposal applied and the version raised.

    Nothing is dropped: a merged term stays as a retired row that resolves to its replacement, and a
    retired unused term moves to `history`.
    """
    out = json.loads(json.dumps(data))
    terms = out.setdefault("terms", {})
    action = str(proposal.get("action"))
    change: dict[str, Any] = {"action": action}

    def split(term_id: str) -> tuple[str, str]:
        facet, _, body = str(term_id).partition("/")
        if not body:
            raise VocabularyError(f"proposal term needs a facet: {term_id!r}")
        return facet, body

    def row(term_id: str) -> dict[str, Any]:
        facet, body = split(term_id)
        for item in terms.get(facet, []):
            if slug(item["id"]) == body:
                return item
        raise VocabularyError(f"proposal names a term that is not in the vocabulary: {term_id}")

    if action in {"add", "add-cluster"}:
        facet = str(proposal.get("facet") or "topic")
        body = slug(str(proposal.get("term") or ""))
        if not body or "/" in body:
            raise VocabularyError("an added term needs a name")
        new: dict[str, Any] = {"id": body}
        if facet == "topic":
            parent = slug(str(proposal.get("parent") or ""))
            if not parent:
                raise VocabularyError(f"topic/{body} needs a parent domain")
            new["parent"] = parent
        aliases = [a for a in proposal.get("aliases", []) if slug(a) and slug(a) != body]
        if aliases:
            new["aliases"] = aliases
        terms.setdefault(facet, []).append(new)
        change.update({"term": f"{facet}/{body}"})
    elif action == "merge":
        keep, drop = str(proposal.get("term")), str(proposal.get("merge"))
        row(keep)
        dropped = row(drop)
        dropped["status"] = "retired"
        dropped["replaced_by"] = keep
        change.update({"term": keep, "merged": drop})
    elif action == "retire":
        term_id = str(proposal.get("term"))
        facet, body = split(term_id)
        gone = row(term_id)
        terms[facet] = [item for item in terms[facet] if item is not gone]
        change.update({"term": term_id, "removed": gone})
    else:
        raise VocabularyError(f"unknown proposal action {action!r}")

    out["version"] = int(out.get("version", 0)) + 1
    if today:
        out["updated"] = today
    change.update({"version": out["version"], "date": today, "approved_by": approved_by, "proposal": proposal.get("id")})
    out.setdefault("history", []).append(change)
    parse_vocabulary(out)
    return out


def _main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in {"prompt", "assign", "check"}:
        print("usage: python nora_tags.py prompt|assign|check", file=sys.stderr)
        return 2
    vocab = load_vocabulary()
    if argv[1] == "check":
        print(json.dumps({"version": vocab.version, "terms": len(vocab.active())}))
        return 0
    if argv[1] == "prompt":
        print(prompt_block(vocab))
        return 0
    payload = json.loads(sys.stdin.read() or "{}")
    proposals = list(payload.get("proposals") or [])
    if payload.get("title"):
        proposals += match_text_terms(str(payload["title"]), vocab, confidence=float(payload.get("title_confidence", 0.6)))
    result = assign_tags(proposals, vocab, url=payload.get("url"), intake_type=payload.get("intake_type"))
    print(json.dumps({"tags": result.tags, "tagging": result.tagging_block()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
