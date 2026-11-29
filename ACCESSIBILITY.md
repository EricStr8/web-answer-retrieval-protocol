# Accessibility statement

**Project:** Web Answer Retrieval Protocol (WARP)  
**Maintainer:** Eric Strate, founder and original proposer  
**Last reviewed:** November 29, 2026  
**Status:** Proposed and experimental publishing protocol

## Commitment and scope

WARP aims to make published answers and their supporting evidence easier for people to find, navigate, read and verify, including people who use assistive technologies. Machine-readable retrieval should complement, not replace, accessible human-readable content.

This statement covers the repository documentation, reference HTML example and accessibility expectations for WARP implementations. It is guidance, not a new normative protocol requirement. Individual publishers remain responsible for the accessibility of their own implementations.

## Accessibility goals

WARP's A → F → E structure connects canonical publisher answers (A), optional publisher-modeled fan-out questions (F) and visible, uniquely addressable evidence (E). Its accessibility goals are to:

- Present meaningful answers, qualifications and evidence in ordinary HTML.
- Use semantic elements, meaningful headings, descriptive link text and a logical reading order.
- Keep answer and evidence fragments stable and navigable without relying on WARP-specific metadata.
- Make interactive disclosures operable with a keyboard, with visible focus and meaningful accessible names and expanded states.
- Provide adequate text contrast and avoid using color alone to communicate meaning or state.
- Support text enlargement, reflow, responsive layouts and comfortably sized interaction targets, including small visual answer markers.
- Keep machine-readable representations aligned with human-readable content. JSON and structured data are not substitutes for accessible content.
- Make any optional contact route visible, understandable and usable without an AI assistant.

The project encourages implementers to use [WCAG 2.2 Level AA](https://www.w3.org/TR/WCAG22/) as an accessibility target. WARP conformance alone does not establish WCAG conformance.

## Intended environments and assessment status

Repository documentation is intended to be readable in GitHub's Markdown interface and as plain text. The [reference example](EXAMPLES/basic.html) uses ordinary HTML, native `details` and `summary` elements for progressive disclosure, and fragment links to supporting evidence. A small JavaScript enhancement opens the relevant answer and fan-out panels for direct F fragments.

The example is intended for modern web browsers supporting these standard HTML elements, with keyboard navigation, touch input and assistive technologies. No browser or assistive-technology compatibility matrix has been established. Specific combinations of browser, screen reader, operating system and input device should be tested before claiming support.

The [repository validator](tests/validate_repository.py) checks structural relationships, selectors and semantic parity. Passing those checks does not demonstrate accessibility conformance. A comprehensive accessibility audit, including manual assistive-technology testing, has not been documented for this repository.

## Known limitations and workarounds

- The reference example uses compact answer markers such as `[a1]`. Their accessible names, target sizes, contrast and focus appearance need manual evaluation in the final presentation. Readers can also use the ordinary supporting sections and descriptive headings.
- Without JavaScript, native disclosure controls can still be opened manually, but the example's automatic opening of nested disclosures for direct F fragments may not operate. Open the parent answer and relevant question manually to reach the focused answer.
- Custom themes, CSS, scripts, consent interfaces and other implementation details can introduce accessibility barriers that the protocol cannot prevent.
- GitHub's own interface is maintained by GitHub. Repository content is also available as raw Markdown or HTML where that is more convenient.
- Screen-reader behavior, keyboard focus after fragment navigation, high-contrast modes, zoom and reflow have not been comprehensively verified.

## Contributor expectations

When proposing documentation or example changes:

- Preserve semantic structure, stable identifiers, visible evidence and important qualifications.
- Prefer native HTML controls and descriptive labels. Add text alternatives to meaningful images and diagrams.
- Avoid keyboard traps, hidden focus, inaccessible custom interactions and color-only indicators.
- Check keyboard operation, reading order, focus visibility, text contrast, zoom and reflow, and direct answer/evidence links when relevant.
- Test with assistive technologies where practical and document the environments tested, results and remaining limitations.
- Record accessibility regressions or unresolved issues honestly rather than claiming untested compliance.

For interaction-specific guidance, see the [implementation specification](SPECIFICATION.md). The existing WARP Interactive conformance profile requires tested interaction and accessibility behavior; this statement does not alter that profile.

## Reporting accessibility barriers

Please report accessibility issues through the [repository issue tracker](https://github.com/EricStr8/web-answer-retrieval-protocol/issues). Include the affected file or URL, the task you were trying to complete, what happened, expected behavior, and any relevant browser or assistive-technology details you are comfortable sharing. Do not include private or sensitive information.

If the issue tracker itself is a barrier, use the [maintainer's contact page](https://ericstrate.com/contact/) to report the issue or request an alternative way to access repository information.

Accessibility feedback and practical improvements are welcome. This statement should be updated as testing, examples and documented limitations evolve.

## References

- [WARP canonical specification](https://ericstrate.com/warp/)
- [Repository implementation specification](SPECIFICATION.md)
- [W3C Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)
- [W3C Web Accessibility Initiative](https://www.w3.org/WAI/)
