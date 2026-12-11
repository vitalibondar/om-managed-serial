"""Shared check of the shipped translations, used by the tests of both addons."""
import collections
import os
import re

import polib

from odoo.modules.module import get_module_path
from odoo.tools.translate import TranslationModuleReader

LANGUAGES = ("pl", "uk", "ru")
# Placeholders, tags and entities must be the same in a text and its message.
TOKENS = re.compile(r"%\(\w+\)s|%s|</?\w+>|&\w+;")


def tokens(text):
    return collections.Counter(TOKENS.findall(text))


def translation_problems(env, module):
    """Every translatable term of ``module``, as Odoo itself finds it in the
    code and the data, has a text in each language, with the same
    placeholders and markup; the .pot and .po files hold no stale message."""
    sources = {row[4] for row in TranslationModuleReader(env.cr, modules=[module]) if row[0] == module}
    folder = os.path.join(get_module_path(module), "i18n")
    problems = []
    pot = {entry.msgid for entry in polib.pofile(os.path.join(folder, "%s.pot" % module))}
    if pot != sources:
        problems.append("%s.pot is out of date: missing %r, stale %r" % (
            module, sorted(sources - pot), sorted(pot - sources)))
    for language in LANGUAGES:
        po = {entry.msgid: entry.msgstr for entry in polib.pofile(os.path.join(folder, "%s.po" % language))}
        for source in sorted(sources):
            text = po.get(source)
            if not text:
                problems.append("%s/%s.po: no text for %r" % (module, language, source))
            elif tokens(text) != tokens(source):
                problems.append("%s/%s.po: placeholders or markup differ for %r" % (module, language, source))
        for msgid in sorted(set(po) - sources):
            problems.append("%s/%s.po: stale message %r" % (module, language, msgid))
    return problems
