"""
Sphinx configuration. The pages only include the READMEs of the repository, so the READMEs are the single source.

The page of the README in folder `a/b` must be `a/b.rst` (root README: `index.rst`): this is how the relative links in
the READMEs, which are written for browsing the repository, are resolved (see `ReadmeLinks`).
"""

import os
from pathlib import Path

from docutils import nodes
from sphinx import addnodes
from sphinx.transforms import SphinxTransform
from sphinx.util import logging

ROOT = Path(__file__).resolve().parents[2]

project = 'QBAF Analysis'
language = 'en'
extensions = []

html_theme = 'furo'
html_title = project
html_static_path = ['_static']
html_css_files = ['umu.css']
html_favicon = '_static/favicon.ico'
html_show_copyright = False
html_show_sourcelink = False
html_copy_source = False

# Colors of Umeå University's visual identity; the remaining styles are in _static/umu.css.
UMU_BLUE = '#2a4765'
SIDEBAR = {
    'color-sidebar-background': UMU_BLUE,
    'color-sidebar-background-border': UMU_BLUE,
    'color-sidebar-brand-text': '#ffffff',
    'color-sidebar-caption-text': '#f1efe4',
    'color-sidebar-link-text': '#f1efe4',
    'color-sidebar-link-text--top-level': '#ffffff',
    'color-sidebar-item-background--hover': '#1e344b',
    'color-sidebar-item-expander-background--hover': '#1e344b',
    'color-sidebar-search-background': '#1e344b',
    'color-sidebar-search-background--focus': '#1e344b',
    'color-sidebar-search-border': '#73a790',
    'color-sidebar-search-text': '#ffffff',
    'color-sidebar-search-icon': '#f1efe4',
    'color-header-background': UMU_BLUE,
    'color-header-border': UMU_BLUE,
    'color-header-text': '#ffffff',
}
FONTS = {
    'font-stack': 'Georgia, serif',  # free substitute for Publico
    'font-stack--headings': 'Verdana, sans-serif',  # free substitute for Gotham
    'font-stack--monospace': 'Consolas, "Liberation Mono", Menlo, Courier, monospace',
}
html_theme_options = {
    'light_logo': 'umu-logo-neg.svg',
    'dark_logo': 'umu-logo-neg.svg',
    'light_css_variables': {
        **SIDEBAR, **FONTS,
        'color-foreground-primary': '#000000',
        'color-brand-primary': UMU_BLUE,
        'color-brand-content': UMU_BLUE,
        'color-brand-visited': UMU_BLUE,
        'color-table-header-background': UMU_BLUE,
        'color-inline-code-background': '#f1efe4',
    },
    'dark_css_variables': {
        **SIDEBAR,
        'color-brand-primary': '#9cc7b3',
        'color-brand-content': '#9cc7b3',
        'color-brand-visited': '#9cc7b3',
        'color-table-header-background': UMU_BLUE,
        'color-inline-code-background': '#24303d',
    },
}

logger = logging.getLogger(__name__)


class ReadmeLinks(SphinxTransform):
    """Turn relative README links into links to the page of the linked README or into downloads of the linked file."""

    default_priority = 200

    def apply(self):
        docname = self.env.docname
        folder = ROOT if docname == 'index' else ROOT / docname
        for node in list(self.document.findall(nodes.reference)):
            uri = node.get('refuri', '')
            if not uri or '://' in uri or uri.startswith(('#', 'mailto:')):
                continue
            target = (folder / uri).resolve()
            if target.is_dir():
                target /= 'README.rst'
            if not target.is_file() or not target.is_relative_to(ROOT):
                logger.warning('README link to a missing file: %s', uri, location=node)
                continue
            path = target.relative_to(ROOT)
            if path.name == 'README.rst':
                page = 'index' if path.parent == Path('.') else path.parent.as_posix()
                new = addnodes.pending_xref('', refdomain='std', reftype='doc', reftarget='/' + page,
                                            refdoc=docname, refexplicit=True, refwarn=True)
            else:
                reftarget = '/' + Path(os.path.relpath(target, self.env.srcdir)).as_posix()
                new = addnodes.download_reference('', reftarget=reftarget, refdoc=docname)
            new.source, new.line = node.source, node.line
            new += nodes.inline('', '', *node.children)
            node.replace_self(new)


def setup(app):
    app.add_transform(ReadmeLinks)
    return {'parallel_read_safe': True, 'parallel_write_safe': True}
