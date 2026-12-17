# WARP history

Founder and original proposer: Eric Strate. Original live test bed and canonical specification: https://ericstrate.com/warp/

## WARP 7.1 — December 17, 2026

WARP 7.1 adds an optional [Markdown representation](https://ericstrate.com/warp.md). The HTML page remains canonical. Retain the approved answer, material conditions, all evidence links and the parent of each follow-up. Shared answers can be referenced once. Public contact routes do not authorize action.

## WARP 7.0 — December 17, 2026

Public version numbering resumes with this release. WARP 7.0 makes visual identifiers and panels optional. Readers must be able to find the answer and verify its evidence in ordinary HTML. Preserve stable fragments across redesigns. A Markdown representation should link to the same passages and carry the same conditions as the page.

## Reader-first specification and historical clarification — November 20, 2026

The canonical WARP page now presents a concise A → F → E walkthrough with optional C, readable technical subsections and expandable code and validation details. The HTML example now includes its visible support element. WACP 5.0 is credited for low-noise citation presentation; WACP 6.0 for the A → F → E model. The website's conformance text now agrees with the repository that broad `queryIntent` metadata is optional. The A/F/E identities, core relationships and unverified-adoption disclaimer remain unchanged.

## Optional Contact (C) extension — November 20, 2026

An experimental, non-breaking C (Contact) object optionally links a relevant Answer Object to a visible, direct public contact route and protocol map entry. The A → F → E core is unchanged. The canonical specification at https://ericstrate.com/warp/#warp-contact-extension and [CONTACT-EXTENSION.md](CONTACT-EXTENSION.md) document requirements and pilot tests on the pricing and WordPress AEO pages. No adoption or lead improvement is claimed.

## WARP naming transition — October 2026

The public protocol is now **WARP — Web Answer Retrieval Protocol**. Public-facing version numbers were retired; future revisions are recorded in this history rather than marketed as numbered protocol names. Earlier WACP revision names remain below as historical records.

The A → F → E architecture introduced in WACP 6.0 became the baseline WARP architecture. Existing repository history remains intact.

## WACP 6.0 — September 2026 (canonical website)

WACP 6.0 adds the A → F → E retrieval hierarchy:

- **A**: canonical publisher answer
- **F**: optional publisher-modeled fan-out retrieval intent
- **E**: visible, uniquely addressable evidence

The external USER QUESTION remains conceptual and is not a required field in the WACP map. Each A can declare a broad `queryIntent`. F nodes must represent distinct information needs rather than paraphrastic query variants. Each F has a focused visible answer and one or more E references.

Evidence identifiers use stable child fragments such as `#a1-f1-e1`. E nodes may live outside the F answer, allowing concise answers and independently retrievable supporting evidence.

Version 6.0 also separates standard Schema.org JSON-LD from the WACP protocol map, introduces distinct `spec` and `page` fields, formalizes three-way HTML ↔ WACP JSON ↔ JSON-LD consistency, and makes minimum sufficient context and selective retrieval explicit design goals.

The WACP 5.0 low-visual-noise citation presentation is retained. Nested F nodes are progressively disclosed inside A panels so additional machine-readable depth does not require additional default visual clutter.

Efficiency claims remain bounded: WACP does not claim current platform adoption or guaranteed token, latency, cost, or energy savings.

## WACP 5.0 — September 2026 (canonical website)

WACP 5.0 retains the 4.0 publisher-authored query graph and adds explicit Answer-to-Support mapping, validator-oriented conformance requirements, named Core/Semantic/Interactive profiles, and a recommended low-visual-noise citation presentation profile.

## WACP 4.0 — September 2026 (canonical website)

The canonical page adds document-level primary-query metadata and answer-level question/role metadata. Legitimate fan-out questions map to stable Answer Objects, visible support, and a matching semantic mirror.

## WACP 3.0 — August 2026 (canonical website)

The canonical history describes stable visible answers and ordinary supporting HTML paired with an ItemList / ListItem / DefinedTerm semantic layer.

## WACP 2.0.0 — July 24, 2026 (repository draft)

[Commit 6508c4b](https://github.com/EricStr8/answer-citation-protocol/commit/6508c4b201201cd4f24380c6c2769320289c9ba9) preserves the earlier 2.0 files, including experimental namespace and provenance work. Those experiments are historical material, not evidence of official Schema.org acceptance.

## Earlier public repository material — July 2026

The original repository commits preserve earlier answer-citation experiments. The canonical page displays July 5, 2026 as its publication date; repository history begins July 6. These are different records, not an invented tagged 1.0 release.
