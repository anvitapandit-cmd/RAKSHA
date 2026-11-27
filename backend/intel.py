"""Cross-report intelligence: clustering, corroboration, confidence, duplicates, dashboard stats.

All of it is rule-based and explainable. Nothing here verifies a report as true; it only
organises incoming reports so a human can decide what to check first.
"""
import math
import re

from . import db, nlp

CLUSTER_KM = 1.5
CLUSTER_WINDOW_S = 12 * 3600
INACTIVE = ("false_alarm", "resolved")


def haversine(lat1, lng1, lat2, lng2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _tokens(s: str) -> set:
    return set(re.findall(r"[\w\u0900-\u097f]+", (s or "").lower()))


def _jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def rescore() -> None:
    """Recompute clusters, corroboration bonus, priority score, confidence and duplicate flags."""
    rows = db.all()
    live = [r for r in rows if r["status"] not in INACTIVE]
    geo_rows = [r for r in live if (r["loc_conf"] or 0) >= 0.5 and r["lat"] is not None]

    parent = {r["id"]: r["id"] for r in rows}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, a in enumerate(geo_rows):
        for b in geo_rows[i + 1:]:
            if a["incident"] != b["incident"]:
                continue
            if abs((a["created_at"] or 0) - (b["created_at"] or 0)) > CLUSTER_WINDOW_S:
                continue
            if haversine(a["lat"], a["lng"], b["lat"], b["lng"]) <= CLUSTER_KM:
                parent[find(a["id"])] = find(b["id"])

    groups = {}
    for r in geo_rows:
        groups.setdefault(find(r["id"]), []).append(r)

    group_of = {}
    for members in groups.values():
        members.sort(key=lambda m: m["id"])
        for m in members:
            group_of[m["id"]] = members

    for r in rows:
        members = group_of.get(r["id"])
        if members and len(members) > 1:
            size = len(members)
            cid = members[0]["id"]
        else:
            size, cid = 1, r["id"]
        corr = size - 1
        bonus = min(15, 5 * corr)
        score = min(100, (r["base_score"] or 0) + bonus)

        conf = 0.2 + 0.3 * (r["loc_conf"] or 0)
        if r["people"]:
            conf += 0.1
        if r["incident"] != "other":
            conf += 0.1
        if r["source"] == "voice":
            conf += 0.05
        conf += min(0.25, 0.1 * corr)
        conf = round(min(0.95, conf), 2)

        dup = None
        if members:
            mine = _tokens(r["raw_text"])
            for other in members:
                if other["id"] >= r["id"]:
                    break
                if _jaccard(mine, _tokens(other["raw_text"])) >= 0.6:
                    dup = other["id"]
                    break

        db.update(r["id"], {
            "cluster_id": cid, "cluster_size": size, "score": score,
            "level": nlp.level_for(score), "confidence": conf, "duplicate_of": dup,
        })


def public(r: dict) -> dict:
    """Add display fields (labels and the full 'why this priority' explanation)."""
    r = dict(r)
    r["incident_label"] = nlp.LABELS.get(r["incident"], "Unclassified emergency")
    r["resource_names"] = [nlp.RES_NAMES.get(x, x) for x in r.get("resources", [])]
    why = list(r.get("reasons") or [])
    size = r.get("cluster_size") or 1
    if size > 1:
        bonus = min(15, 5 * (size - 1))
        why.append(f"+{bonus} Corroborated by {size - 1} other nearby report(s) of the same incident")
    if r.get("duplicate_of"):
        why.append(f"Possible duplicate of report #{r['duplicate_of']} (very similar wording)")
    r["why"] = why
    return r


def live_rows() -> list:
    return [r for r in db.all() if r["status"] not in INACTIVE]


def hotspots(rows=None) -> list:
    rows = rows if rows is not None else live_rows()
    groups = {}
    for r in rows:
        if (r.get("cluster_size") or 1) > 1:
            groups.setdefault(r["cluster_id"], []).append(r)
    out = []
    for cid, members in groups.items():
        top = max(members, key=lambda m: m["score"])
        out.append({
            "cluster_id": cid,
            "location": top["location_name"],
            "incident": top["incident"],
            "incident_label": nlp.LABELS[top["incident"]],
            "count": len(members),
            "max_score": top["score"],
            "lat": top["lat"],
            "lng": top["lng"],
            "ids": [m["id"] for m in members],
        })
    out.sort(key=lambda h: (-h["count"], -h["max_score"]))
    return out


def stats() -> dict:
    rows = live_rows()
    by_inc = {}
    res = {}
    for r in rows:
        by_inc[r["incident"]] = by_inc.get(r["incident"], 0) + 1
        for x in r["resources"]:
            res[x] = res.get(x, 0) + 1
    return {
        "total": len(db.all()),
        "active": len(rows),
        "critical": sum(1 for r in rows if r["level"] == "critical"),
        "high": sum(1 for r in rows if r["level"] == "high"),
        "unverified": sum(1 for r in rows if r["status"] == "new"),
        "verified": sum(1 for r in rows if r["status"] == "verified"),
        "incomplete": sum(1 for r in rows if r["missing"]),
        "people": sum((r["people"] or 0) for r in rows),
        "hotspots": hotspots(rows),
        "by_incident": [{"id": k, "label": nlp.LABELS[k], "count": v}
                        for k, v in sorted(by_inc.items(), key=lambda kv: -kv[1])],
        "resources": [{"id": k, "name": nlp.RES_NAMES[k], "count": v}
                      for k, v in sorted(res.items(), key=lambda kv: -kv[1])],
    }
