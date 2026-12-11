"""Build i18n/pl.po, i18n/uk.po and i18n/ru.po from the exported .pot files.

Usage (from the repository root, with the Python of the Odoo virtualenv,
which has polib):
    python tools/build_po.py           # check, then write the .po files
    python tools/build_po.py --check   # check the texts and the written files only

The texts live in tools/translations/<language>.py, keyed by the English
message. Regenerate the .pot files first with ``odoo-bin --i18n-export``
when messages in the code or the views change.

The script stops, and writes nothing, when a message has no text in one of
the languages, when a text has other placeholders (%s, %(name)s) or other
markup (<b>, &lt;) than its message, or when a language has texts for
messages that no longer exist. Nothing is shipped half-translated.
"""
import collections
import importlib.util
import pathlib
import re
import sys

import polib

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULES = ("om_managed_serial", "om_managed_serial_mrp")
LANGUAGES = ("pl", "uk", "ru")
TOKENS = re.compile(r"%\(\w+\)s|%s|</?\w+>|&\w+;")


def tokens(text):
    """Placeholders, tags and entities of a text, as a multiset."""
    return collections.Counter(TOKENS.findall(text))


def load(language):
    path = ROOT / "tools" / "translations" / ("%s.py" % language)
    spec = importlib.util.spec_from_file_location("texts_%s" % language, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def problems(language, texts, pots):
    found = []
    wanted = set()
    for pot in pots.values():
        for entry in pot:
            wanted.add(entry.msgid)
            text = texts.get(entry.msgid)
            if not text:
                found.append("%s: no text for %r" % (language, entry.msgid))
            elif tokens(text) != tokens(entry.msgid):
                found.append("%s: placeholders or markup differ for %r" % (language, entry.msgid))
    for msgid in sorted(set(texts) - wanted):
        found.append("%s: text for a message that no longer exists: %r" % (language, msgid))
    return found


def check_written(language, pots):
    """The .po files on disk match their .pot and are complete."""
    found = []
    for module, pot in pots.items():
        path = ROOT / module / "i18n" / ("%s.po" % language)
        if not path.exists():
            found.append("%s is missing" % path.relative_to(ROOT))
            continue
        po = {entry.msgid: entry.msgstr for entry in polib.pofile(str(path))}
        for entry in pot:
            text = po.get(entry.msgid)
            if not text:
                found.append("%s: no text for %r" % (path.relative_to(ROOT), entry.msgid))
            elif tokens(text) != tokens(entry.msgid):
                found.append("%s: placeholders or markup differ for %r" % (path.relative_to(ROOT), entry.msgid))
        for msgid in sorted(set(po) - {entry.msgid for entry in pot}):
            found.append("%s: stale message %r" % (path.relative_to(ROOT), msgid))
    return found


def main(argv):
    only_check = "--check" in argv
    pots = {module: polib.pofile(str(ROOT / module / "i18n" / ("%s.pot" % module))) for module in MODULES}
    languages = {language: load(language) for language in LANGUAGES}
    found = []
    for language, module in languages.items():
        found += problems(language, module.TEXTS, pots)
    if not only_check and not found:
        for language, texts in languages.items():
            for module, pot in pots.items():
                po = polib.pofile(str(ROOT / module / "i18n" / ("%s.pot" % module)))
                for entry in po:
                    entry.msgstr = texts.TEXTS[entry.msgid]
                po.metadata["Language"] = language
                po.metadata["Plural-Forms"] = texts.PLURAL_FORMS
                target = ROOT / module / "i18n" / ("%s.po" % language)
                po.save(str(target))
                print("%s: %d messages" % (target.relative_to(ROOT), len(po)))
    for language in LANGUAGES:
        found += check_written(language, pots)
    if found:
        sys.exit("\n".join(found))
    print("OK: %s complete for %s" % (", ".join(LANGUAGES), ", ".join(MODULES)))


if __name__ == "__main__":
    main(sys.argv[1:])
