from pathlib import Path
import shutil


def on_post_build(config, **kwargs):
    """Duplicate the root sitemap.xml into each non-default locale directory.

    MkDocs generates a single sitemap at site/sitemap.xml listing all URLs
    (EN + PT). Some browser extensions and SEO tools request
    /<locale>/sitemap.xml; without a copy there, the dev server logs a 404
    warning and the production site returns 404 in DevTools.

    This hook copies the root sitemap to each locale subdirectory after the
    build finishes. The copy lists the same URLs as the root sitemap, which is
    functionally fine: hreflang tags in each HTML page already tell search
    engines which URL corresponds to which language.
    """
    site_dir = Path(config["site_dir"])
    root_sitemap = site_dir / "sitemap.xml"
    if not root_sitemap.exists():
        return

    # Non-default locales from the i18n plugin
    try:
        i18n = config["plugins"]["i18n"]
        locales = [
            lang.locale for lang in i18n.languages
            if not getattr(lang, "default", False)
        ]
    except (KeyError, AttributeError):
        # Fallback if plugin internals differ across versions
        locales = ["pt"]

    for locale in locales:
        locale_dir = site_dir / locale
        if locale_dir.is_dir() and not (locale_dir / "sitemap.xml").exists():
            shutil.copy2(root_sitemap, locale_dir / "sitemap.xml")