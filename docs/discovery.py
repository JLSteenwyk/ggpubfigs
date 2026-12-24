"""Page descriptions, canonical addresses, structured data, sitemap and llms.txt."""

import json
from pathlib import Path
from xml.etree import ElementTree as ET

NAME = "ggpubfigs"
BASE = "https://jlsteenwyk.com/ggpubfigs/"
REPO = "https://github.com/JLSteenwyk/ggpubfigs"
IMAGE = "_static/img/logo.png"
IMAGE_ALT = "ggpubfigs logo"
SOFTWARE = {
    "programmingLanguage": "R",
    "license": "https://github.com/JLSteenwyk/ggpubfigs/blob/master/LICENSE.md",
    "citation": "https://doi.org/10.1128/MRA.00871-21",
}
RESOURCES = [
    ("Source code", "https://github.com/JLSteenwyk/ggpubfigs"),
    ("Paper: Steenwyk and Rokas (2021), Microbiology Resource Announcements", "https://doi.org/10.1128/MRA.00871-21"),
    ("The same palettes in Python: pypubfigs", "https://github.com/JLSteenwyk/pypubfigs"),
]
# Page name: (title, description). Update an entry when its page changes.
PAGES = {
    "index": (
        "ggpubfigs — Colorblind-friendly ggplot2 themes and palettes",
        "ggpubfigs is an R package that extends ggplot2 with publication-ready themes and colorblind-friendly palettes. Install it from GitHub and try two examples.",
    ),
    "usage/index": (
        "ggplot2 themes and color palettes — ggpubfigs",
        "Compare ggpubfigs themes such as theme_simple() and theme_big_grid() on scatterplots and histograms, then apply palettes with friendly_pal().",
    ),
    "frequently_asked_questions/index": (
        "ggpubfigs FAQ — Palettes, themes and installation",
        "Are ggpubfigs palettes colorblind friendly? How do you make a continuous palette or adjust a theme? Find answers and installation help.",
    ),
    "about/index": (
        "About ggpubfigs — Purpose and developers",
        "Learn why ggpubfigs pairs clean ggplot2 themes with colorblind-friendly palettes for the life sciences, and meet its developers.",
    ),
    "change_log/index": (
        "ggpubfigs release notes",
        "Track changes to ggpubfigs themes and R compatibility, including the tableau_ten, glasbey_twelve, viridis_eight and cividis_eight palettes.",
    ),
    "other_software/index": (
        "Related tools for scientific figures — ggpubfigs",
        "Use the ggpubfigs palettes in Python with pypubfigs, design scientific figures with Iris and find other open-source research software.",
    ),
}

def url(name):
    """Return the public address of a page, without index.html."""
    if name == "index" or name.endswith("/index"):
        return BASE + name.removesuffix("index")
    return BASE + name + ".html"


def software():
    data = {
        "@context": "https://schema.org",
        "@type": ["SoftwareApplication", "SoftwareSourceCode"],
        "@id": BASE + "#software",
        "name": NAME,
        "url": BASE,
        "description": PAGES["index"][1],
        "applicationCategory": "ScienceApplication",
        "codeRepository": REPO,
        "isAccessibleForFree": True,
        "maintainer": {
            "@type": "Person",
            "@id": "https://jlsteenwyk.com/#person",
            "name": "Jacob L. Steenwyk",
            "url": "https://jlsteenwyk.com/",
        },
    }
    data.update(SOFTWARE)
    if IMAGE:
        data["image"] = BASE + IMAGE
    return data


def page_context(app, name, template, context, doctree):
    if name not in app.env.found_docs:
        return
    fallback = f"{context.get('title', NAME)} — {NAME}"
    heading, description = PAGES.get(name, (fallback, ""))
    data = software()
    if name != "index":
        data = {
            "@context": "https://schema.org",
            "@type": "TechArticle",
            "headline": heading,
            "description": description,
            "url": url(name),
            "inLanguage": "en",
            "about": {"@id": data["@id"], "name": NAME, "url": BASE},
            "isPartOf": {"@type": "WebSite", "name": NAME + " documentation", "url": BASE},
        }
    context.update(
        pageurl=url(name), heading=heading, summary=description, structured=data,
        social_image=BASE + IMAGE if IMAGE else "", social_image_alt=IMAGE_ALT,
    )


def write_indexes(app, exception):
    if exception or app.builder.name != "html":
        return
    out = Path(app.outdir)
    # The custom domain belongs to the main website. Sphinx would claim it here.
    (out / "CNAME").unlink(missing_ok=True)
    names = [name for name in PAGES if name in app.env.found_docs]
    names += sorted(app.env.found_docs - PAGES.keys())
    root = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    lines = [f"# {NAME}", "", "> " + PAGES["index"][1], "", "## Documentation", ""]
    for name in names:
        ET.SubElement(ET.SubElement(root, "url"), "loc").text = url(name)
        title, description = PAGES.get(name, (name, ""))
        lines.append(f"- [{title}]({url(name)})" + (f": {description}" if description else ""))
    lines += ["", "## Software and citation", ""]
    lines += [f"- [{label}]({link})" for label, link in RESOURCES]
    lines.append(f"- [Software metadata]({BASE}software.jsonld)")
    ET.ElementTree(root).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    (out / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "software.jsonld").write_text(json.dumps(software(), indent=2) + "\n", encoding="utf-8")


def setup(app):
    app.connect("html-page-context", page_context)
    app.connect("build-finished", write_indexes)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
