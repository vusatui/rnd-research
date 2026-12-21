"""DCQL (Digital Credentials Query Language, OpenID4VP 1.0 section 6): build, inspect and match queries."""
from .pid import CANON, DOCTYPE, NS, VCT


def pid_query(canonical: list[str], *, formats=("dc+sd-jwt", "mso_mdoc")) -> dict:
    """One PID credential query per format, and a credential_set saying 'either one will do'."""
    creds = []
    if "dc+sd-jwt" in formats:
        creds.append({"id": "pid_sd_jwt", "format": "dc+sd-jwt", "meta": {"vct_values": [VCT]},
                      "claims": [{"path": list(CANON[c][0])} for c in canonical]})
    if "mso_mdoc" in formats:
        creds.append({"id": "pid_mdoc", "format": "mso_mdoc", "meta": {"doctype_value": DOCTYPE},
                      "claims": [{"path": [NS, CANON[c][1]]} for c in canonical]})
    q = {"credentials": creds}
    if len(creds) > 1:
        q["credential_sets"] = [{"options": [[c["id"]] for c in creds], "required": True}]
    return q


def requested_canonical(query: dict) -> set[str]:
    """What the verifier is asking for, normalised across formats (used for over-asking checks)."""
    by_sd = {tuple(v[0]): k for k, v in CANON.items()}
    by_md = {v[1]: k for k, v in CANON.items()}
    out = set()
    for cq in query.get("credentials", []):
        for cl in cq.get("claims", []):
            path = tuple(cl["path"])
            name = by_sd.get(path) if cq["format"] == "dc+sd-jwt" else by_md.get(path[-1])
            out.add(name or "/".join(map(str, path)))
    return out


def _cred_matches(cq: dict, wc: dict):
    if cq["format"] != wc["format"]:
        return None
    meta = cq.get("meta", {})
    if wc["format"] == "dc+sd-jwt" and wc["vct"] not in meta.get("vct_values", []):
        return None
    if wc["format"] == "mso_mdoc" and wc["doctype"] != meta.get("doctype_value"):
        return None
    claims = cq.get("claims", [])
    sets = cq.get("claim_sets") or [[c.get("id", i) for i, c in enumerate(claims)]]
    by_id = {c.get("id", i): c for i, c in enumerate(claims)}
    for s in sets:
        paths = [tuple(by_id[i]["path"]) for i in s]
        ok = all(p in wc["paths"] and ("values" not in by_id[i] or wc["values"].get(p) in by_id[i]["values"])
                 for i, p in zip(s, paths))
        if ok:
            return paths
    return None


def match(query: dict, wallet: list[dict]) -> dict:
    """Return {credential_query_id: (wallet_credential, [claim paths])} or raise LookupError."""
    found = {}
    for cq in query["credentials"]:
        for wc in wallet:
            paths = _cred_matches(cq, wc)
            if paths is not None:
                found[cq["id"]] = (wc, paths)
                break
    sets = query.get("credential_sets") or [{"options": [[cq["id"] for cq in query["credentials"]]], "required": True}]
    chosen = {}
    for cs in sets:
        for option in cs["options"]:
            if all(i in found for i in option):
                chosen.update({i: found[i] for i in option})
                break
        else:
            if cs.get("required", True):
                raise LookupError("no credential in the wallet satisfies a required credential set")
    return chosen
