"""Checks on the design files: tokens, components and the bare shell. No owner page is touched."""
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = os.path.join(ROOT, "static", "css")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


@pytest.fixture()
def client(app_module):
    return app_module.app.test_client()


def test_css_files_are_served(client):
    for name in ("tokens.css", "components.css"):
        response = client.get(f"/static/css/{name}")
        assert response.status_code == 200
        assert response.mimetype == "text/css"


def test_hex_colors_appear_only_in_tokens():
    hex_color = re.compile(r"#[0-9a-fA-F]{3,8}\b")
    assert hex_color.search(strip_comments(read("static", "css", "tokens.css")))
    assert not hex_color.search(strip_comments(read("static", "css", "components.css")))


def test_default_fonts_only():
    tokens = read("static", "css", "tokens.css")
    assert "Literata" not in strip_comments(tokens)
    assert "Source Sans" not in strip_comments(tokens)
    for name in ("tokens.css", "components.css"):
        css = read("static", "css", name)
        assert "@font-face" not in css
    assert not os.path.exists(os.path.join(ROOT, "static", "fonts"))


def test_every_component_variable_resolves():
    tokens = read("static", "css", "tokens.css")
    defined = set(re.findall(r"(--[\w-]+)\s*:", tokens))
    components = strip_comments(read("static", "css", "components.css"))
    # Component-local custom properties (set on a class, then read by it) count as defined.
    defined |= set(re.findall(r"(--[\w-]+)\s*:", components))
    used = set(re.findall(r"var\((--[\w-]+)", components))
    assert used - defined == set()


def test_flag_rule_exists_with_red_wavy_underline():
    css = strip_comments(read("static", "css", "components.css"))
    rule = re.search(r"(?m)^\.flag\s*\{([^}]*)\}", css)
    assert rule, "the base .flag rule is missing"
    body = rule.group(1)
    assert "color: var(--flag)" in body
    assert "text-decoration-style: wavy" in body


def test_flag_red_is_only_in_flag_rules():
    for name in ("components.css",):
        css = strip_comments(read("static", "css", name))
        for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            if re.search(r"var\(--flag(?!-bg|-ring)[\w-]*\)", body):
                assert ".flag" in selector, f"--flag used outside a .flag rule: {selector.strip()}"


def test_only_the_two_breakpoint_literals_in_media_queries():
    for name in ("tokens.css", "components.css"):
        css = strip_comments(read("static", "css", name))
        for query in re.findall(r"@media\s*([^{]+)\{", css):
            literals = re.findall(r"\(\s*(?:min|max)-width\s*:\s*([^)]+)\)", query)
            assert "max-width" not in query, query
            for value in literals:
                assert value.strip() in ("48rem", "72rem"), query


def test_no_other_site_urls_and_no_fixed_position():
    for name in ("tokens.css", "components.css"):
        css = read("static", "css", name)
        assert not re.search(r"https?://", css)
        assert "position: fixed" not in css and "position:fixed" not in css


def test_shell_renders_bare(app_module):
    app = app_module.app
    with app.test_request_context("/"):
        from flask import render_template_string

        html = render_template_string(
            '{% extends "shell.html" %}{% block title %}Test{% endblock %}'
            "{% block main %}<p>Hello</p>{% endblock %}"
        )
    assert "<nav" not in html
    assert "<footer" not in html
    assert "bootstrap" not in html.lower()
    assert 'name="robots" content="noindex"' in html
    assert "interactive-widget=resizes-content" in html
    assert 'class="skip-link"' in html and 'id="main"' in html
    assert "/static/css/tokens.css" in html and "/static/css/components.css" in html
    assert not re.search(r"(?:src|href)=\"https?://", html)


def test_component_sheet_loads_the_shipped_css():
    sheet = read("docs", "component-sheet.html")
    assert "../static/css/tokens.css" in sheet
    assert "../static/css/components.css" in sheet
    assert "../static/confirm.js" in sheet
    assert not re.search(r"(?:src|href)=\"https?://", sheet)


def test_owner_templates_untouched():
    """The design-system module changes no owner page; layout.html still loads Bootstrap."""
    layout = read("templates", "layout.html")
    assert "bootstrap" in layout.lower()
    assert "css/tokens.css" not in layout


def test_standalone_sheet_links_have_a_touch_target():
    """Text links outside .nav carry .link-action so they meet --size-touch."""
    css = read("static", "css", "components.css")
    assert re.search(r"\.link-action\s*\{[^}]*min-height:\s*var\(--size-touch\)", css)
    sheet = read("docs", "component-sheet.html")
    for text in ("All letters", "Open page larger"):
        for m in re.finditer(r"<a ([^>]*)>" + text + "</a>", sheet):
            assert "link-action" in m.group(1)
