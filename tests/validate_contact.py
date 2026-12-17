"""Offline checks for EXAMPLES/contact.html and its two deliberately included mirrors."""
import json
import re
from html.parser import HTMLParser
from urllib.parse import parse_qsl, unquote, urlsplit
from xml.etree.ElementTree import TreeBuilder

from validate_repository import ROOT, SPEC_URL


DNS_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
MAIL_ATOM = r"[A-Za-z0-9!#$%&'*+/=?^_\x60{|}~-]+"
MAILBOX = re.compile(rf"{MAIL_ATOM}(?:\.{MAIL_ATOM})*@{DNS_LABEL}(?:\.{DNS_LABEL})+")


class ReferenceHTML(HTMLParser):
    """Feed ordinary HTML tags and decoded text to a tree builder for this static fixture."""

    void = set("area base br col embed hr img input link meta param source track wbr".split())

    def __init__(self):
        super().__init__()
        self.tree = TreeBuilder()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        require(len(attributes) == len(attrs), f"Duplicate HTML attribute on <{tag}>")
        self.tree.start(tag, attributes)
        if tag in self.void:
            self.tree.end(tag)

    def handle_endtag(self, tag):
        if tag not in self.void:
            self.tree.end(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data):
        self.tree.data(data)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs, label):
    indexed = {}
    for key, value in pairs:
        require(isinstance(key, str) and key and not any(c.isspace() for c in key), f"Invalid {label} id")
        require(key not in indexed, f"Duplicate {label} id {key!r}")
        indexed[key] = value
    return indexed


def only(items, label):
    items = list(items)
    require(len(items) == 1, f"Expected one {label}, found {len(items)}")
    return items[0]


def visible_text(node, texts):
    """Index source-visible elements and their text, including nested link labels."""
    if (node.tag in {"head", "template", "script", "style", "noscript"} or
            "hidden" in node.attrib or "inert" in node.attrib or node.get("aria-hidden", "").lower() == "true" or
            re.search(r"(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*(?:hidden|collapse))\b",
                      node.get("style", ""), re.I)):
        return ""
    collapsed = node.tag == "details" and "open" not in node.attrib
    summary = node.find("summary") if collapsed else None
    parts = ["" if collapsed else node.text or ""]
    for child in node:
        if not collapsed or child is summary:
            parts.append(visible_text(child, texts))
        if not collapsed:
            parts.append(child.tail or "")
    raw = "".join(parts)
    texts[node] = " ".join(raw.split())
    return raw


def comparable(field, value):
    if field == "telephone" and isinstance(value, str):
        return re.sub(r"[-.() ]", "", value)
    return value


def destination(channel, href, label):
    """Return the Schema.org field and value mirrored by this example's visible link."""
    require(href and label and not re.search(r"[\s\x00-\x1f\x7f]|%(?![0-9a-fA-F]{2})", href),
            "Invalid visible destination")
    try:
        url = urlsplit(href)
        # urllib validates the port only when the property is read.
        _ = url.port
    except ValueError as exc:
        raise ValueError(f"Invalid destination URL: {exc}") from exc
    address = unquote(url.path)
    if channel == "email":
        headers = {name.lower() for name, _ in parse_qsl(url.query, keep_blank_values=True)}
        require(url.scheme == "mailto" and not url.netloc and not url.fragment and
                not headers.intersection({"to", "cc", "bcc"}) and MAILBOX.fullmatch(address) and label == address,
                "Invalid or mismatched visible email destination")
        return "email", address
    if channel == "phone":
        number = comparable("telephone", address)
        require(url.scheme == "tel" and not url.netloc and not url.query and not url.fragment and
                re.fullmatch(r"\+[1-9][0-9]{1,14}", number) and comparable("telephone", label) == number,
                "Invalid or mismatched visible phone destination")
        return "telephone", number
    # urlsplit validates bracketed IPv6 literals. Check DNS labels for named hosts.
    host = url.hostname or ""
    require(channel == "web" and url.scheme == "https" and url.username is None and
            (":" in host or re.fullmatch(rf"{DNS_LABEL}(?:\.{DNS_LABEL})*\.?", host)),
            "Expected an absolute HTTPS destination with a valid host for the web channel")
    if label.lower().startswith(("https://", "http://")):
        require(label == href, "Mismatched visible web destination")
    return "url", href


def objects(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from objects(child)
    elif isinstance(value, list):
        for child in value:
            yield from objects(child)


def check_schema(root, page, ids, texts, expected):
    scripts = [json.loads(s.text or "") for s in root.iter("script") if s.get("type") == "application/ld+json"]
    require(scripts and all(isinstance(s, dict) and s.get("@context") == "https://schema.org" for s in scripts),
            "Missing Schema.org mirror")
    nodes = list(objects(scripts))
    warp_only = {"contactRef", "contacts", "forAnswers"}
    require(all(warp_only.isdisjoint(n) for n in nodes), "WARP-only property in JSON-LD")
    publisher = only((n for n in nodes if n.get("@type") == "Organization"), "publisher Organization")
    identity = publisher.get("@id", "")
    label = ids.get(identity.removeprefix(page + "#"))
    require(identity.startswith(page + "#") and label in texts and publisher.get("name") == texts[label],
            "Schema.org publisher identity must match the visible publisher")
    linked = publisher.get("contactPoint", [])
    if isinstance(linked, dict):
        linked = [linked]
    require(isinstance(linked, list) and all(isinstance(n, dict) for n in linked), "Invalid publisher contactPoint")
    refs = unique(((n.get("@id"), n) for n in linked), "publisher contactPoint")
    points = unique(((n.get("@id"), n) for n in nodes if n.get("@type") == "ContactPoint"), "ContactPoint")
    require(refs.keys() == expected.keys() == points.keys(),
            "Publisher contactPoint references must match visible contacts")
    for ref, fields in expected.items():
        require(refs[ref].get("@type", "ContactPoint") == "ContactPoint", f"Invalid contactPoint type for {ref}")
        for key, value in fields.items():
            defined = comparable(key, points[ref].get(key))
            linked_value = comparable(key, refs[ref].get(key, value))
            require(defined == value == linked_value, f"ContactPoint {ref} {key} mismatch")


def validate_reference(html):
    parser = ReferenceHTML()
    parser.feed(html)
    parser.close()
    root = parser.tree.close()
    ids = unique(((n.get("id"), n) for n in root.iter() if "id" in n.attrib), "HTML")
    texts = {}
    visible_text(root, texts)
    page = only((n.get("href") for n in root.iter("link") if n.get("rel") == "canonical"), "canonical URL")
    script = ids.get("warp-map")
    require(script is not None and script.tag == "script" and script.get("type") == "application/json",
            "Missing WARP map")
    warp = json.loads(script.text or "")
    require(page and warp.get("page") == page and warp.get("spec") == SPEC_URL and warp.get("protocol") == "WARP",
            "WARP map must identify the canonical page and specification")

    def mirrored(kind):
        key = kind + "s"
        dom = unique(((n.get("id"), n) for n in root.iter() if n.get("data-warp") == kind), key)
        rows = warp.get(key)
        require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows), f"Invalid WARP map {key}")
        mapped = unique(((r.get("id"), r) for r in rows), key)
        require(dom and dom.keys() == mapped.keys(), f"HTML and WARP map {key} must identify the same objects")
        for ident, node in dom.items():
            require(node in texts and texts[node], f"{ident} must be visible")
            require(mapped[ident].get("selector") == "#" + ident, f"{ident} selector mismatch")
        return dom, mapped

    answers, answer_map = mirrored("answer")
    contacts, contact_map = mirrored("contact")
    routes = {}
    for aid, answer in answers.items():
        entry = answer_map[aid]
        require(answer.get("data-answer-id") == aid, f"{aid} answer id mismatch")
        support_ref = answer.get("data-support-ref", "")
        support = ids.get(support_ref.removeprefix("#"))
        require(support_ref.startswith("#") and entry.get("supportSelector") == support_ref
                and support in texts and texts[support] and support.get("data-warp-support") == "true"
                and support.get("data-supports-answer") == aid,
                f"{aid} supportSelector must resolve to its visible support")
        has_ref = "data-warp-contact-ref" in answer.attrib
        ref = answer.get("data-warp-contact-ref")
        require(has_ref == ("contactRef" in entry) and entry.get("contactRef") == ref,
                f"{aid} HTML/map contactRef mismatch")
        if has_ref:
            require(isinstance(ref, str) and ref.startswith("#") and ref[1:] in contacts,
                    f"{aid} contactRef must resolve to a contact")
            require(any(a in texts and texts[a] and a.get("href") == ref for a in answer.iter("a")),
                    f"{aid} visible contact link must match its contactRef")
            routes[aid] = ref[1:]
    require(routes, "The reference example must demonstrate a contactRef")

    expected = {}
    for cid, node in contacts.items():
        entry = contact_map[cid]
        related = node.get("data-warp-contact-for", "").split()
        mapped = entry.get("forAnswers")
        require(related and len(set(related)) == len(related) and set(related) <= answers.keys() and
                isinstance(mapped, list) and all(isinstance(aid, str) for aid in mapped) and
                sorted(mapped) == sorted(related), f"{cid} forAnswers mismatch")
        require(all(aid in related for aid, target in routes.items() if target == cid),
                f"{cid} forAnswers omits a referring answer")
        channel = node.get("data-contact-channel")
        kind = node.get("data-contact-type")
        require(channel and entry.get("channel") == channel, f"{cid} channel mismatch")
        require(kind and entry.get("contactType") == kind, f"{cid} contactType mismatch")
        purpose = entry.get("purpose")
        require(isinstance(purpose, str) and purpose.strip() and purpose in texts[node], f"{cid} purpose must be visible")
        link = only((a for a in node.iter("a") if a in texts and a.get("href")), f"visible destination link in {cid}")
        href = link.get("href")
        require(entry.get("href") == href, f"{cid} href mismatch")
        field, value = destination(channel, href, texts[link])
        if field == "email" or field in entry:
            require(comparable(field, entry.get(field)) == value, f"{cid} {field} mismatch")
        expected[page + "#" + cid] = {"contactType": kind, field: value}

    check_schema(root, page, ids, texts, expected)
    return {aid: contact_map[cid]["href"] for aid, cid in routes.items()}


if __name__ == "__main__":
    routes = validate_reference((ROOT / "EXAMPLES/contact.html").read_text(encoding="utf-8"))
    print(f"PASS: WARP Contact reference HTML, map and Schema.org mirror ({len(routes)} answer routes)")
