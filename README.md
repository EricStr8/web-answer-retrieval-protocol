# Web Answer Retrieval Protocol (WARP)

Status: Proposed and experimental publishing protocol

**Founder and original proposer: Eric Strate**

**Canonical specification and original live test bed: [EricStrate.com](https://ericstrate.com/warp/)**

## WARP 7.1

WARP 7.1 adds an optional [Markdown representation](https://ericstrate.com/warp.md). The HTML page remains canonical. Retain the approved answer, material conditions, all evidence links and the parent of each follow-up. Shared answers can be referenced once. Public contact routes do not authorize action.

## Architecture

WARP organizes publisher-authored answers for selective retrieval using three encoded layers:

**A = canonical publisher answer → F = optional publisher-modeled fan-out retrieval intent → E = visible, uniquely addressable evidence.**

The external **USER QUESTION** is a conceptual input to retrieval. It is not enumerated in the WARP JSON map because many surface phrasings may resolve to the same Answer Object.

A page may contain multiple A objects. Each A can declare a broad `queryIntent`. F nodes are publisher-authored retrieval hypotheses representing genuinely different information needs, not a claim to reproduce the private fan-out queries, ranking logic, or reasoning process of Google, ChatGPT, or another system. E nodes are visible DOM elements that materially support an A or F answer.

The design goal is **minimum sufficient context**: a compatible system could retrieve only the A/F/E units needed for a question instead of processing unrelated page content. Token, latency, cost, and energy savings are hypotheses to be measured by consuming systems, not guaranteed outcomes.

## Optional contact route (C)

WARP Core remains **A → F → E**. The experimental, optional **C (Contact)** extension allows a commercially relevant Answer Object to reference a public, visible contact route. Its `contactRef` maps to a visible contact object and an optional protocol-specific `contacts` collection; existing Schema.org `ContactPoint` may mirror the destination. C is not required for core conformance and does not guarantee AI display or automated contact. See [CONTACT-EXTENSION.md](CONTACT-EXTENSION.md) and the [canonical specification](https://ericstrate.com/warp/#warp-contact-extension).

## Implementing WARP

- Give each Answer Object a stable fragment such as `#a1` and keep its concise answer in ordinary visible HTML.
- Associate each A with visible support and, when useful, a broad `queryIntent`.
- Add F nodes only for semantically distinct retrieval needs. Do not manufacture keyword or wording variants.
- Give every F a stable child ID such as `#a1-f1`, a visible focused answer, and at least one E reference.
- Give each E a stable ID such as `#a1-f1-e1`. Every referenced E must resolve to exactly one visible DOM element.
- E may live outside the F answer. This allows the F answer to remain concise while evidence stays independently retrievable.
- Use valid Schema.org JSON-LD for standard semantics. The reference profile mirrors A objects with `ItemList → ListItem → DefinedTerm` and visible F nodes with `Question → acceptedAnswer → Answer`.
- Use a separate `application/json` WARP map for protocol-specific A → F → E relationships. Do not invent Schema.org properties for `fanOut` or other WARP-only concepts.
- Keep `spec` and `page` distinct in the WARP map: `spec` identifies the canonical WARP specification, while `page` identifies the canonical URL of the implementation being described.
- Validate HTML, WARP JSON, and JSON-LD together. WARP recognizes Core, Semantic, and Interactive conformance profiles.

WARP 7.0 makes visual identifiers and panels optional. Readers must be able to find the answer and verify its evidence in ordinary HTML. Preserve stable fragments across redesigns. A Markdown representation should link to the same passages and carry the same conditions as the page. See the [interactive demonstration](https://ericstrate.com/warp/).

See [SPECIFICATION.md](SPECIFICATION.md), [SCHEMA.md](SCHEMA.md), and the [working example](EXAMPLES/basic.html). When adapting the example, replace its `example.com` URL and author information with your own.

## Founder, canonical source, and history

Eric Strate is WARP's founder and original proposer. EricStrate.com is the original live test bed; its [WARP page](https://ericstrate.com/warp/) is the permanent canonical specification. This repository supplies implementation guidance, examples, source-control history, and structural validation.

The [changelog](CHANGELOG.md) preserves the numbered WACP development history while the public protocol is now simply WARP.

## Schema.org experimentation

WARP uses established Schema.org vocabulary where it accurately describes visible content. WARP does not require a proprietary Schema.org type or property.

The separate WARP map carries protocol-specific relationships. That separation is intentional: valid standard semantics stay standard, while WARP can evolve independently as an experimental publishing protocol.

WARP is independent and is not an official Schema.org or W3C standard. It is not endorsed by search engines or AI providers. WARP does not guarantee ranking, citations, adoption, cost savings, token savings, energy savings, or trust.

## Citation and license

Please credit Eric Strate and link to the canonical specification when discussing WARP. [CITATION.cff](CITATION.cff) supplies machine-readable attribution. Source and documentation retain the [MIT license](LICENSE); requested scholarly credit does not add restrictions to that license.

## Checks

Run:

```bash
python3 tests/validate_repository.py
python3 tests/validate_contact.py
python3 -m unittest discover -s tests -v
```

The repository validator checks the reference example's A/F/E identifiers, evidence references, canonical/page relationship, WARP map, JSON-LD parity, and selected negative controls. It does not certify factual truth, semantic diversity beyond machine-checkable duplication, platform recognition, ranking impact, or retrieval-performance claims.

The [optional Contact reference example](EXAMPLES/contact.html) shows two answers sharing one visible email route. Its separate offline check verifies the answer and contact identifiers, link destination, WARP map and publisher's Schema.org `ContactPoint`. The regression suite exercises valid routes and rejects broken or conflicting references.
