"""Link resolution: no dangling destinations, no orphan pages."""
from pypdf import PdfReader


def check_registry(reg):
    return not reg.dangling, (f"{reg.total_links} internal links, 0 dangling"
                              if not reg.dangling
                              else f"{len(reg.dangling)} dangling: {reg.dangling[:8]}")


def check_orphans(reg, hops=2, root="index"):
    o = reg.orphans(root, hops)
    return not o, (f"every page reachable from Index in <= {hops} hops"
                   if not o else f"{len(o)} unreachable: {o[:8]}")


def check_pdf_links(path):
    """Walk the written PDF and resolve every /Link annotation's destination."""
    r = PdfReader(path)
    names = _named_dests(r)
    pages = {}
    for i, pg in enumerate(r.pages):
        pages[pg.indirect_reference.idnum if pg.indirect_reference else id(pg)] = i + 1

    total, broken = 0, []
    for i, pg in enumerate(r.pages):
        for a in pg.get("/Annots") or []:
            a = a.get_object()
            if a.get("/Subtype") != "/Link":
                continue
            total += 1
            dest = a.get("/Dest")
            if dest is None:
                act = a.get("/A")
                if act is not None:
                    act = act.get_object()
                    dest = act.get("/D")
            if dest is None:
                broken.append((i + 1, "no destination"))
                continue
            if isinstance(dest, (str, bytes)):
                key = dest.decode() if isinstance(dest, bytes) else str(dest)
                if key not in names:
                    broken.append((i + 1, f"unknown name {key!r}"))
                    continue
                dest = names[key]
            arr = dest.get_object() if hasattr(dest, "get_object") else dest
            if isinstance(arr, dict):
                arr = arr.get("/D")
                arr = arr.get_object() if hasattr(arr, "get_object") else arr
            if not arr:
                broken.append((i + 1, "empty destination"))
                continue
            tgt = arr[0]
            num = getattr(tgt, "idnum", None)
            if num is None or num not in pages:
                broken.append((i + 1, "destination is not a page in this file"))
    return not broken, (f"{total} links resolve to real pages"
                        if not broken else f"{len(broken)} broken of {total}: {broken[:5]}")


def _named_dests(reader):
    out = {}
    try:
        root = reader.trailer["/Root"]
        names = root.get("/Names")
        if names:
            dests = names.get_object().get("/Dests")
            if dests:
                _walk_name_tree(dests.get_object(), out)
        legacy = root.get("/Dests")
        if legacy:
            for k, v in legacy.get_object().items():
                out[str(k)] = v
    except Exception:
        pass
    return out


def _walk_name_tree(node, out):
    if "/Names" in node:
        arr = node["/Names"]
        for i in range(0, len(arr), 2):
            key = arr[i]
            out[key.decode() if isinstance(key, bytes) else str(key)] = arr[i + 1]
    for kid in node.get("/Kids", []) or []:
        _walk_name_tree(kid.get_object(), out)
