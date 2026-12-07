"""Shared helpers: number format and the server-side trust token."""
import re

PAD = 3
LIMIT = 99999
# A rise of the counter by more than this needs an explicit confirmation.
JUMP_LIMIT = 1000
STOCK_USAGES = ("internal", "transit")
# Vendors and customers: one kind of "outside" for a returning number (9.4).
PARTNER_USAGES = ("supplier", "customer")

# The token is a plain Python object. A client request can only carry JSON
# values in its context, so nothing sent over RPC, import or the web client
# can ever be *identical* to it. Only server code of this module can lift
# the guards, and only by calling ``trusted()`` explicitly.
_TOKEN = object()
_KEY = "om_managed_serial_token"


def trusted(records):
    return records.with_context(**{_KEY: _TOKEN})


def is_trusted(env):
    return env.context.get(_KEY) is _TOKEN


def untrusted(records, env):
    """Hand records back in the caller's environment (drops the token)."""
    return records.with_env(env)


def client_key(space, key):
    """Key of a request that comes from a client, inside its own key space.

    Keys of documents ("stock.picking:...", "mrp.production:...") are built
    by the server. A key sent by a client is stored as "<space>:<key>", so
    it can never be equal to, and never block, the key of a document.
    """
    if not key or not isinstance(key, str):
        return False
    return "%s:%s" % (space, key)


def format_name(prefix, number):
    return "%s-%s" % (prefix, str(number).zfill(PAD))


def parse_name(prefix, name):
    """Classify ``name`` against ``prefix``.

    Returns ``("om", n)`` for a canonical number, ``("bad", None)`` for a
    name that looks like one but is not canonical (``-000``, ``-0999``,
    stray spaces, non-ASCII digits, above the limit) and ``("legacy", None)``
    for anything else.
    """
    if not prefix or not name:
        return ("legacy", None)
    # Spaces are squeezed out of both sides: a prefix may contain spaces
    # inside ("AB 12"), and a name with stray spaces must still be noticed.
    squeezed = re.sub(r"\s+", "", name)
    match = re.fullmatch(re.escape(re.sub(r"\s+", "", prefix)) + r"-(\d+)", squeezed)
    if not match:
        return ("legacy", None)
    digits = match.group(1)
    if not digits.isascii():
        return ("bad", None)
    number = int(digits)
    if 1 <= number <= LIMIT and name == format_name(prefix, number):
        return ("om", number)
    return ("bad", None)
