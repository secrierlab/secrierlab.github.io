"""Rebuild _data/papers.json from Europe PMC. Settings: _data/papers_settings.yml"""
import difflib
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = ROOT / "_data" / "papers_settings.yml"
OUTPUT = ROOT / "_data" / "papers.json"
API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"


def search(query):
    found, cursor = [], "*"
    while True:
        params = urllib.parse.urlencode(
            {"query": query, "format": "json", "resultType": "core", "pageSize": 100, "cursorMark": cursor}
        )
        for attempt in range(4):
            try:
                with urllib.request.urlopen(f"{API}?{params}", timeout=60) as reply:
                    page = json.load(reply)
                break
            except (OSError, ValueError):
                if attempt == 3:
                    raise
                time.sleep(5 * 2**attempt)
        rows = page.get("resultList", {}).get("result", [])
        found += rows
        following = page.get("nextCursorMark")
        if not rows or not following or following == cursor:
            return found
        cursor = following


def clean_title(text):
    """Keep italics, sub- and superscripts; drop every other tag."""
    text = re.sub(r"\s+", " ", html.unescape(text or "")).strip()
    parts = re.split(r"(</?(?:i|sub|sup)>)", text)
    text = "".join(p if i % 2 else html.escape(re.sub(r"<[^>]*>", "", p), quote=False) for i, p in enumerate(parts))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:-1] if text.endswith(".") else text


def plain(text):
    text = re.sub(r"[^a-z0-9 ]", "", re.sub(r"<[^>]*>", "", html.unescape(text or "")).lower())
    return " ".join(text.split())


def people(row):
    names = []
    for a in row.get("authorList", {}).get("author", []):
        name = a.get("fullName")
        if name and name not in names[-1:] and not re.search(r"consortium|on behalf", name, re.I):
            names.append(name)
    return names


def lab_names():
    """Author names of everyone in _people (their `pubs_as` line)."""
    names = set()
    for path in (ROOT / "_people").glob("*.md"):
        try:
            front = yaml.safe_load(path.read_text(encoding="utf-8").split("---")[1]) or {}
        except (IndexError, yaml.YAMLError):
            print(f"::warning::{path.name} has a formatting problem at the top; skipped")
            continue
        names |= {n.strip() for n in str(front.get("pubs_as") or "").split(",") if n.strip()}
    return names


def surnames(row):
    return {name.rsplit(" ", 1)[0] for name in people(row)}


def published_ids(row):
    links = row.get("commentCorrectionList", {}).get("commentCorrection", [])
    return [c.get("id") for c in links if c.get("type") == "Preprint of"]


def is_correction(row):
    kinds = {k.lower() for k in row.get("pubTypeList", {}).get("pubType", [])}
    return bool(kinds & {"published erratum", "correction"}) or re.match(
        r"(author correction|correction|corrigendum|erratum)\b", row.get("title", ""), re.I
    )


def published_version(preprint, papers):
    """The journal paper that this preprint became, if it can be told."""
    linked = published_ids(preprint)
    for paper in papers:
        if paper["id"] in linked:
            return paper
    if linked:
        return linked[0]
    authors = surnames(preprint)
    for paper in papers:
        alike = difflib.SequenceMatcher(None, plain(preprint["title"]), plain(paper["title"])).ratio()
        shared = len(authors & surnames(paper)) / max(1, len(authors))
        if alike >= 0.75 and shared >= 0.7:
            return paper
    return None


def short_authors(names, lab):
    if len(names) <= 7:
        shown = names
    else:
        keep = {0, 1, 2, len(names) - 1} | {i for i, n in enumerate(names) if n in lab}
        shown, last = [], -1
        for i in sorted(keep):
            if i - last > 1:
                shown.append("…")
            shown.append(names[i])
            last = i
    return ", ".join(
        f"<strong>{html.escape(n, quote=False)}</strong>" if n in lab else html.escape(n, quote=False) for n in shown
    )


def entry(row, me, lab, preprint_doi=None):
    names = people(row)
    is_preprint = row["source"] == "PPR"
    journal = row.get("journalInfo", {}).get("journal", {})
    venue = journal.get("isoabbreviation") or journal.get("title")
    if is_preprint:
        venue = row.get("bookOrReportDetails", {}).get("publisher") or venue or "Preprint"
    doi = row.get("doi")
    kinds = " ".join(row.get("pubTypeList", {}).get("pubType", [])).lower()
    if me not in names:
        part = "consortium"
    elif {names[0], names[-1]} & lab:
        part = "lead"
    else:
        part = "author"
    published = row.get("firstPublicationDate") or f"{row.get('pubYear')}-01-01"
    return {
        "id": row["id"],
        "title": clean_title(row["title"]),
        "authors": short_authors(names, lab),
        "author_list": names,
        "venue": venue,
        "date": published,
        "year": int(published[:4]),
        "url": row.get("link") or (f"https://doi.org/{doi}" if doi else f"https://europepmc.org/article/{row['source']}/{row['id']}"),
        "kind": "preprint" if is_preprint else "review" if "review" in kinds.split() else "article",
        "part": part,
        "preprint_url": f"https://doi.org/{preprint_doi}" if preprint_doi else None,
    }


def new_paper(n):
    """A paper from the `new` list in the settings, in the shape of a Europe PMC record."""
    return {
        "source": "NEW",
        "link": str(n["url"]).strip() if n.get("url") else None,
        "id": str(n["doi"]).strip(),
        "doi": str(n["doi"]).strip(),
        "title": n["title"],
        "authorList": {"author": [{"fullName": a.strip()} for a in str(n["authors"]).split(",") if a.strip()]},
        "journalInfo": {"journal": {"isoabbreviation": n["venue"]}},
        "firstPublicationDate": str(n["date"]),
    }


def main():
    settings = yaml.safe_load(SETTINGS.read_text(encoding="utf-8")) or {}
    me = settings["author"]
    lab = lab_names() | {me}
    hidden = {str(x).strip().lower() for x in settings.get("hide") or []}

    rows = {(r["source"], r["id"]): r for r in search(settings["query"])}
    if not rows:
        sys.exit("Europe PMC returned nothing; the current list is unchanged.")
    for extra in settings.get("add") or []:
        extra = str(extra).strip()
        field = "DOI" if extra.startswith("10.") else "EXT_ID"
        hits = search(f'{field}:"{extra}"')
        if not hits:
            print(f"::warning::Nothing found for {extra}")
        for r in hits[:1]:
            rows[(r["source"], r["id"])] = r

    known = {(r.get("doi") or "").lower() for r in rows.values()}
    for n in settings.get("new") or []:
        try:
            r = new_paper(n)
        except (KeyError, TypeError):
            print("::warning::A paper under `new` lacks its doi, title, authors, venue or date; skipped")
            continue
        if r["doi"].lower() not in known:
            rows[("NEW", r["id"])] = r

    rows = [r for r in rows.values() if r.get("title") and not is_correction(r)]
    papers = [r for r in rows if r["source"] != "PPR"]
    preprints = [r for r in rows if r["source"] == "PPR"]

    earlier, still_preprints, matched = {}, [], []
    for p in preprints:
        match = published_version(p, papers)
        if match is None:
            still_preprints.append(p)
            continue
        matched.append(p)
        if isinstance(match, dict) and p.get("doi") != match.get("doi"):
            earlier[match["id"]] = p.get("doi")
    # The same preprint can sit on two servers, with only one of them linked.
    done = {plain(p["title"]) for p in matched}
    still_preprints = [p for p in still_preprints if plain(p["title"]) not in done]

    listed = [
        entry(r, me, lab, earlier.get(r["id"]))
        for r in papers + still_preprints
        if not {r["id"].lower(), (r.get("doi") or "").lower()} & hidden
    ]
    listed.sort(key=lambda e: (e["date"], e["id"]), reverse=True)

    if OUTPUT.exists():
        before = json.loads(OUTPUT.read_text(encoding="utf-8"))["papers"]
        if len(listed) < 0.8 * len(before):
            sys.exit(f"Only {len(listed)} papers found, {len(before)} before. Keeping the current list.")
        for e in listed:
            if e["id"] not in {b["id"] for b in before}:
                print("new:", e["title"])

    result = {"checked": date.today().isoformat(), "papers": listed}
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(listed), "papers listed")


if __name__ == "__main__":
    main()
