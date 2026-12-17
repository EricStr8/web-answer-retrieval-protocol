"""Regression cases for the optional Contact reference. All destinations are fixtures."""
import json
import re
import unittest
from html import escape

from validate_contact import validate_reference
from validate_repository import ROOT, validate as validate_core_example


def edit_script(html, mime, edit):
    """Edit exactly one JSON block, even when the same value appears in all three layers."""
    pattern = rf'(<script type="{re.escape(mime)}"[^>]*>)(.*?)(</script>)'

    def replace(match):
        data = json.loads(match[2])
        edit(data)
        return match[1] + json.dumps(data, indent=2) + match[3]

    result, count = re.subn(pattern, replace, html, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected one {mime} fixture")
    return result


class ContactExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "EXAMPLES/contact.html").read_text(encoding="utf-8")

    def changed(self, original, replacement):
        self.assertIn(original, self.html, "Fixture mutation did not match")
        return self.html.replace(original, replacement, 1)

    def invalid(self, html, diagnostic):
        self.assertNotEqual(self.html, html, "Fixture mutation had no effect")
        with self.assertRaisesRegex(ValueError, diagnostic):
            validate_reference(html)

    def with_destination(self, channel, href, label, value):
        """Give all three representations the same candidate, including malformed candidates."""
        field = {"email": "email", "phone": "telephone", "web": "url"}[channel]
        html = self.changed('data-contact-channel="email"', f'data-contact-channel="{channel}"')
        html = html.replace('<a href="mailto:estimates@example.com">estimates@example.com</a>',
                            f'<a href="{escape(href)}">{escape(label)}</a>')

        def edit_warp(warp):
            contact = warp["contacts"][0]
            del contact["email"]
            contact.update(channel=channel, href=href)
            if channel == "email":
                contact["email"] = value

        def edit_schema(schema):
            point = schema["contactPoint"]
            del point["email"]
            point[field] = value

        return edit_script(edit_script(html, "application/json", edit_warp), "application/ld+json", edit_schema)

    def test_shared_contact_is_retrievable_from_both_answers(self):
        routes = validate_reference(self.html)
        self.assertEqual(routes, {"a1": "mailto:estimates@example.com", "a2": "mailto:estimates@example.com"})

    def test_core_example_still_passes_without_contacts(self):
        warp, _ = validate_core_example((ROOT / "EXAMPLES/basic.html").read_text(encoding="utf-8"))
        self.assertNotIn("contacts", warp)
        self.assertTrue(all("contactRef" not in a for a in warp["answers"]))

    def test_an_answer_on_the_contact_page_can_omit_contact(self):
        html = self.changed(' data-warp-contact-ref="#c1"', '')
        html = html.replace('data-warp-contact-for="a1 a2"', 'data-warp-contact-for="a2"')
        html = html.replace('<a href="#c1">Contact the bindery about a repair</a>', '')

        def edit(warp):
            del warp["answers"][0]["contactRef"]
            warp["contacts"][0]["forAnswers"] = ["a2"]

        routes = validate_reference(edit_script(html, "application/json", edit))
        self.assertEqual(routes, {"a2": "mailto:estimates@example.com"})

    def test_supported_destinations(self):
        email = "repairs+quote@example.com"
        web = "https://example.com/estimates/?service=binding"
        for channel, href, label, mirror in (
            ("email", "mailto:repairs%2Bquote@example.com?subject=Book%20repair", email, email),
            ("phone", "tel:+1-202-555-0146", "+1 (202) 555-0146", "+1 202-555-0146"),
            ("web", web, "Request an estimate", web),
        ):
            with self.subTest(channel=channel):
                self.assertEqual(validate_reference(self.with_destination(channel, href, label, mirror)),
                                 {"a1": href, "a2": href})

    def test_agreement_cannot_make_an_invalid_destination_valid(self):
        for channel, href, label in (
            ("email", "mailto:missing-at.example.com", "missing-at.example.com"),
            ("email", "mailto:bad..dots@example.com", "bad..dots@example.com"),
            ("email", "mailto:quotes@-invalid.example", "quotes@-invalid.example"),
            ("email", "mailto:estimates@example.com?bcc=extra@example.net", "estimates@example.com"),
            ("email", "javascript:void(0)", "estimates@example.com"),
            ("email", "tel:+12025550146", "estimates@example.com"),
            ("phone", "tel:unknown", "unknown"),
            ("phone", "tel:+12025550146", "+1 202 555 0199"),
            ("web", "/estimates", "Contact"),
            ("web", "http://example.com/estimates", "Contact"),
            ("web", "https://", "Contact"),
            ("web", "https://bad..example/estimates", "Contact"),
            ("web", "https://example.com:wrong/estimates", "Contact"),
        ):
            with self.subTest(href=href):
                mirror = href if channel == "web" else label
                self.invalid(self.with_destination(channel, href, label, mirror), "destination")

    def test_example_must_keep_both_optional_mirrors(self):
        for mime, diagnostic in (("application/json", "WARP map"), ("application/ld+json", "Schema.org mirror")):
            with self.subTest(mime=mime):
                self.invalid(self.changed(f'<script type="{mime}"', '<script type="text/plain"'), diagnostic)

    def test_referenced_contact_point_in_graph(self):
        def link_point(schema):
            org = dict(schema)
            context = org.pop("@context")
            point = org["contactPoint"]
            org["contactPoint"] = {"@id": point["@id"]}
            schema.clear()
            schema.update({"@context": context, "@graph": [org, point]})

        html = edit_script(self.html, "application/ld+json", link_point)
        self.assertEqual(validate_reference(html), validate_reference(self.html))
        self.invalid(edit_script(html, "application/ld+json", lambda s: s["@graph"][0].pop("contactPoint")),
                     "contactPoint")

    def test_destination_requires_a_visible_working_link(self):
        link = '<a href="mailto:estimates@example.com">estimates@example.com</a>'
        replacements = {
            "no link": "estimates@example.com",
            "missing href": "<a>estimates@example.com</a>",
            "hidden contact link": f"<span hidden>{link}</span>",
            "closed disclosure": f"<details><summary>Email</summary>{link}</details>",
            "template": f"<template>{link}</template>",
            "different visible email": link.replace(">estimates@", ">other@"),
        }
        for label, replacement in replacements.items():
            with self.subTest(case=label):
                self.invalid(self.changed(link, replacement), "visible|destination")

    def test_hidden_contact_object(self):
        for attr in ('hidden', 'aria-hidden="true"', 'style="display: none"'):
            with self.subTest(attr=attr):
                self.invalid(self.changed('<p id="c1"', f'<p {attr} id="c1"'), "visible")
        self.invalid(self.changed('<html lang="en">', '<html lang="en" hidden>'), "visible")

    def test_dom_ids_are_globally_unique(self):
        for duplicate in ("c1", "a2"):
            with self.subTest(duplicate=duplicate):
                self.invalid(self.changed("</main>", f'<span id="{duplicate}"></span></main>'), "Duplicate HTML id")
        self.invalid(self.changed('<p id="c1"', '<p id="other" id="c1"'), "Duplicate HTML attribute")
        self.invalid(self.changed('<a href="mailto:', '<a href="#other" href="mailto:'), "Duplicate HTML attribute")

    def test_html_reference_must_resolve_to_a_contact(self):
        for ref in ("#missing", "#a2", "c1", "https://example.org/#c1"):
            with self.subTest(ref=ref):
                html = self.changed('data-warp-contact-ref="#c1"', f'data-warp-contact-ref="{ref}"')
                html = edit_script(html, "application/json", lambda m: m["answers"][0].update(contactRef=ref))
                self.invalid(html, "contactRef")

    def test_map_and_html_references_must_agree(self):
        for edit in (
            lambda m: m["answers"][0].update(contactRef="#other"),
            lambda m: m["answers"][0].pop("contactRef"),
        ):
            with self.subTest(edit=edit):
                self.invalid(edit_script(self.html, "application/json", edit), "contactRef")
        self.invalid(self.changed('<a href="#c1">', '<a href="#a2">'), "visible contact link")

    def test_answer_and_contact_selectors_and_support(self):
        for collection, field, selector in (
            ("answers", "selector", "#a2"), ("answers", "supportSelector", "#support-a2"),
            ("contacts", "selector", "#a1"), ("contacts", "selector", "c1"),
        ):
            with self.subTest(collection=collection, field=field, selector=selector):
                html = edit_script(self.html, "application/json", lambda m: m[collection][0].update({field: selector}))
                self.invalid(html, "selector|supportSelector")

    def test_reverse_answer_links(self):
        for related in ([], ["a1"], ["a1", "a2", "a2"], ["a1", "missing"], ["a1", None]):
            with self.subTest(related=related):
                html = edit_script(self.html, "application/json", lambda m: m["contacts"][0].update(forAnswers=related))
                self.invalid(html, "forAnswers")
        html = self.changed('data-warp-contact-for="a1 a2"', 'data-warp-contact-for="a1"')
        html = edit_script(html, "application/json", lambda m: m["contacts"][0].update(forAnswers=["a1"]))
        self.invalid(html, "forAnswers")

    def test_rerouting_to_another_existing_contact_requires_a_matching_backlink(self):
        start = self.html.index('<p id="c1"')
        end = self.html.index("</p>", start) + len("</p>")
        first = self.html[start:end]
        second = first.replace('id="c1"', 'id="c2"').replace('for="a1 a2"', 'for="a2"')
        second = second.replace("estimates@example.com", "repairs@example.com")
        html = self.html.replace(first, first + second)
        html = html.replace('data-support-ref="#support-a2" data-warp-contact-ref="#c1"',
                            'data-support-ref="#support-a2" data-warp-contact-ref="#c2"')
        html = html.replace('<a href="#c1">Find the estimate', '<a href="#c2">Find the estimate')

        def add_contact(warp):
            warp["answers"][1]["contactRef"] = "#c2"
            warp["contacts"].append(dict(warp["contacts"][0], id="c2", selector="#c2", forAnswers=["a2"],
                                         email="repairs@example.com", href="mailto:repairs@example.com"))

        def add_point(schema):
            point = schema["contactPoint"]
            second_point = {**point, "@id": point["@id"].removesuffix("#c1") + "#c2", "email": "repairs@example.com"}
            schema["contactPoint"] = [point, second_point]

        html = edit_script(edit_script(html, "application/json", add_contact), "application/ld+json", add_point)
        self.assertEqual(validate_reference(html),
                         {"a1": "mailto:estimates@example.com", "a2": "mailto:repairs@example.com"})
        html = html.replace('data-warp-contact-ref="#c1"', 'data-warp-contact-ref="#c2"', 1)
        html = html.replace('<a href="#c1">', '<a href="#c2">', 1)
        html = edit_script(html, "application/json", lambda m: m["answers"][0].update(contactRef="#c2"))
        self.invalid(html, "forAnswers")

    def test_html_and_map_must_identify_the_same_objects(self):
        self.invalid(self.changed('data-warp="contact"', ''), "contacts")
        for collection in ("answers", "contacts"):
            for change in ("duplicate", "delete", "unknown"):
                def edit(warp):
                    rows = warp[collection]
                    if change == "duplicate":
                        rows.append(rows[0].copy())
                    elif change == "delete":
                        rows.pop()
                    else:
                        rows[0]["id"] = "unknown"
                with self.subTest(collection=collection, change=change):
                    self.invalid(edit_script(self.html, "application/json", edit), collection)

    def test_map_contact_facts_match_visible_html(self):
        for field, value in (("email", "other@example.com"), ("href", "mailto:other@example.com"),
                             ("channel", "phone"), ("purpose", "Wholesale orders"), ("contactType", "support")):
            with self.subTest(field=field):
                html = edit_script(self.html, "application/json", lambda m: m["contacts"][0].update({field: value}))
                self.invalid(html, field)

    def test_schema_contact_belongs_to_the_publisher_and_matches(self):
        for field, value in (("@id", "https://example.org/#c1"), ("@type", "Person"),
                             ("email", "other@example.com"), ("contactType", "support")):
            with self.subTest(field=field):
                html = edit_script(self.html, "application/ld+json", lambda s: s["contactPoint"].update({field: value}))
                self.invalid(html, "ContactPoint|contactPoint")
        html = edit_script(self.html, "application/ld+json", lambda s: s.update(name="Another bindery"))
        self.invalid(html, "publisher")

    def test_warp_only_keys_are_rejected_inside_json_ld(self):
        for key in ("contactRef", "contacts", "forAnswers"):
            with self.subTest(key=key):
                html = edit_script(self.html, "application/ld+json", lambda s: s["contactPoint"].update({key: "#c1"}))
                self.invalid(html, "WARP-only")


if __name__ == "__main__":
    unittest.main()
