#!/bin/sh
# Mutation check: break one guard at a time and make sure the test suite
# notices. A mutation that leaves the suite green means the tests do not
# really cover that guard.
#
# Usage: tools/mutation_check.sh <run-tests-command>
#   <run-tests-command> must run the module tests and exit non-zero on failure,
#   e.g. "./run-odoo.sh mydb om_managed_serial /om_managed_serial".
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
RUN="$*"
[ -n "$RUN" ] || { echo "usage: $0 <run-tests-command>"; exit 2; }
LOGS=${TMPDIR:-/tmp}
result=0

mutate() {
    name=$1; file=$ROOT/$2; from=$3; to=$4
    cp "$file" "$file.orig"
    python3 - "$file" "$from" "$to" <<'PY'
import sys
path, old, new = sys.argv[1:4]
text = open(path).read()
if text.count(old) != 1:
    sys.exit("mutation target not found exactly once: %r" % old)
open(path, "w").write(text.replace(old, new))
PY
    if [ $? -ne 0 ]; then mv "$file.orig" "$file"; echo "MUTATION $name: NOT APPLIED"; result=1; return; fi
    if $RUN > "$LOGS/om-mutation-$name.log" 2>&1; then
        echo "MUTATION $name: SURVIVED (tests stayed green) - coverage gap"
        result=1
    else
        failed=$(grep -c "FAIL:\|ERROR:" "$LOGS/om-mutation-$name.log")
        echo "MUTATION $name: killed ($failed failing test reports)"
    fi
    mv "$file.orig" "$file"
}

# (a) the counter is read without the lock
mutate counter-lock om_managed_serial/models/counter.py \
    'WHERE product_id = %s FOR UPDATE", [product.id])
        row = env.cr.fetchone()' \
    'WHERE product_id = %s", [product.id])
        row = env.cr.fetchone()'

# (b) a typed name is accepted when a serial is created directly
mutate typed-name om_managed_serial/models/stock_lot.py \
    '            if vals.get("name"):
                raise UserError(_(' \
    '            if False and vals.get("name"):
                raise UserError(_('

# (c) the "one unit in all companies" rule is switched off
mutate one-unit om_managed_serial/models/counter.py \
    'if delta > 0 and total > 1 + rounding / 2:' \
    'if False and delta > 0 and total > 1 + rounding / 2:'

# (d) a typed unknown name on an operation line is let through
mutate line-name om_managed_serial/models/stock_move_line.py \
    '        if not lot:
            raise self._om_unknown_name_error(product, name)
        return lot' \
    '        return lot'

# (e) the validation check (serial required, one unit) is skipped
mutate done-check om_managed_serial/models/stock_move_line.py \
    '        self._om_check_before_done()
        return super()._action_done()' \
    '        return super()._action_done()'

# (f) the same request key issues new numbers again
mutate request-key om_managed_serial/models/counter.py \
    '        if request:
            same = (' \
    '        if False and request:
            same = ('

# (g) the shared state row is locked but never updated, so two concurrent
#     transactions no longer conflict on it
mutate state-update om_managed_serial/models/counter.py \
    '        self.env.cr.execute(
            "UPDATE om_managed_serial_state SET quantity = %s WHERE id = %s", [total, state_id])
        self.browse(state_id).invalidate_recordset(["quantity"])' \
    '        self.browse(state_id).invalidate_recordset(["quantity"])'

# (h) a receipt no longer consumes the outgoing move it continues
mutate settle om_managed_serial/models/stock_move_line.py \
    '        outgoing.om_settled_by_id = self.id' \
    '        pass'

# ---------------------------------------------------------------------------
# Guards added after the independent review
# ---------------------------------------------------------------------------

# (i) "Pick From" on a done line is no longer seen as a change of the serial
mutate quant-id om_managed_serial/models/stock_move_line.py \
    '        if vals.get("quant_id"):
            lot_given = True' \
    '        if False and vals.get("quant_id"):
            lot_given = True'

# (j) a line created on a done move is not checked
mutate done-create om_managed_serial/models/stock_move_line.py \
    '        lines.filtered(lambda line: line.state == "done")._om_check_before_done()' \
    '        pass'

# (k) an edited done line is not checked again
mutate done-edit om_managed_serial/models/stock_move_line.py \
    '            done._om_check_before_done()' \
    '            pass'

# (l) the quantity of a done line is not checked before the stock changes
mutate done-quantity om_managed_serial/models/stock_move_line.py \
    '                    self._om_check_one_unit(product.sudo(), line.lot_id, quantity)' \
    '                    pass'

# (m) a receipt corrected to zero keeps the move out it had consumed
mutate release om_managed_serial/models/stock_move_line.py \
    '            done._om_release_settled_if_empty()' \
    '            pass'

# (n) one unit per serial is not checked at validation
mutate unit-at-validation om_managed_serial/models/stock_move_line.py \
    '            self._om_check_one_unit(product, line.lot_id, line.quantity_product_uom)' \
    '            pass'

# (o) a receipt of a known number need not continue a move out
mutate settle-rule om_managed_serial/models/stock_move_line.py \
    '                line._om_settle_return()' \
    '                pass'

# (p) the recount right opens every "inventory" location, scrap included
mutate recount-scrap om_managed_serial/models/stock_move_line.py \
    '            and adjustment
            and self.location_dest_id == adjustment
            and not self.location_dest_id.scrap_location)' \
    '            and self.location_dest_id.usage == "inventory")'

# (q) the company of a new line is taken from the values only
mutate line-company om_managed_serial/models/stock_move_line.py \
    '                company = self._om_company_of_vals(vals)' \
    '                company = self.env["res.company"].browse(vals.get("company_id"))'

# (r) a number may leave a location where it is not
mutate present om_managed_serial/models/counter.py \
    '        if delta >= 0 or location.usage not in STOCK_USAGES:
            return' \
    '        if True:
            return'

# (s) a negative row hides a real unit
mutate total-positive om_managed_serial/models/counter.py \
    'SUM(GREATEST(q.quantity, 0))' \
    'SUM(q.quantity)'

# (t) transit locations are not counted
mutate transit om_managed_serial/models/tools.py \
    'STOCK_USAGES = ("internal", "transit")' \
    'STOCK_USAGES = ("internal",)'

# (u) a prefix with a space inside is not recognised
mutate prefix-space om_managed_serial/models/tools.py \
    're.escape(re.sub(r"\s+", "", prefix))' \
    're.escape(prefix)'

# (v) a key of the public function is stored as sent
mutate key-rpc om_managed_serial/models/counter.py \
    'client_key("rpc", request_key)' \
    'request_key'

# (w) a key of a direct creation is stored as sent
mutate key-create om_managed_serial/models/stock_lot.py \
    'key = client_key("create", self.env.context.get(REQUEST_KEY))' \
    'key = self.env.context.get(REQUEST_KEY)'

# (x) the key of a move does not contain the product
mutate origin-move om_managed_serial/models/stock_move.py \
    'return "stock.move:%s:product:%s" % (self.id, self.product_id.id)' \
    'return "stock.move:%s" % self.id'

# (y) the key of a manufacturing order does not contain the product
mutate origin-mrp om_managed_serial_mrp/models/mrp.py \
    'return "mrp.production:%s:product:%s" % (self.id, self.product_id.id)' \
    'return "mrp.production:%s" % self.id'

# (z) the template button takes archived variants too
mutate template-archived om_managed_serial/models/product.py \
    '        return self.product_variant_ids.action_enable_managed_serial()' \
    '        return self.with_context(active_test=False).product_variant_ids.action_enable_managed_serial()'

# (aa) counters are locked in the order of the request
mutate lock-order om_managed_serial/models/stock_lot.py \
    'for product_id, index, unit_key in sorted(units):' \
    'for product_id, index, unit_key in units:'

# (ab) a document request is not all-or-nothing
mutate atomic-document om_managed_serial/models/counter.py \
    '        with self.env.cr.savepoint():
            for index in range(count - len(free)):' \
    '        if True:
            for index in range(count - len(free)):'

# (ac) a direct creation of several records is not all-or-nothing
mutate atomic-create om_managed_serial/models/stock_lot.py \
    '        with self.env.cr.savepoint():
            for product_id, index, unit_key in sorted(units):' \
    '        if True:
            for product_id, index, unit_key in sorted(units):'

# (ad) a typed name finds a record of another company
mutate find-company om_managed_serial/models/stock_lot.py \
    '("name", "=", name),
            ("company_id", "in", [False, company.id])])' \
    '("name", "=", name)])'

# ---------------------------------------------------------------------------
# Guards added with the three decisions
# ---------------------------------------------------------------------------

# (ad) a receipt from a vendor or a customer consumes any move out
mutate settle-partner om_managed_serial/models/stock_move_line.py \
    'same_kind = [("location_dest_id.usage", "in", PARTNER_USAGES)]' \
    'same_kind = []'

# (ae) vendors and customers are two kinds, not one
mutate settle-partner-split om_managed_serial/models/stock_move_line.py \
    'same_kind = [("location_dest_id.usage", "in", PARTNER_USAGES)]' \
    'same_kind = [("location_dest_id.usage", "=", self.location_id.usage)]'

# (af) another location of the same usage is enough (scrap for a count)
mutate settle-location om_managed_serial/models/stock_move_line.py \
    'same_kind = [("location_dest_id", "=", self.location_id.id)]' \
    'same_kind = [("location_dest_id.usage", "=", self.location_id.usage)]'

# (ag) the hint "left stock in another way" is given about another company too
mutate settle-hint om_managed_serial/models/stock_move_line.py \
    'left_stock + [("company_id", "=", self.company_id.id)], limit=1)' \
    'left_stock, limit=1)'

# (ah) "Reconcile Counter" jumps without the confirmation
mutate jump-reconcile om_managed_serial/models/counter.py \
    '            check_jump(self.env, product, last, target, confirm_jump)' \
    '            pass'

# (ai) "Correct Serial" jumps without the confirmation
mutate jump-correct om_managed_serial/models/stock_lot.py \
    '            check_jump(self.env, product, last, number, confirm_jump)' \
    '            pass'

# (aj) the confirmation is read from the context of the request
mutate jump-context om_managed_serial/models/counter.py \
    'if new - last <= JUMP_LIMIT or confirmed is True:' \
    'if new - last <= JUMP_LIMIT or confirmed is True or env.context.get("confirm_jump"):'

# (ak) a default from the context ticks the box of the dialog
mutate jump-default om_managed_serial/wizard/reason.py \
    '            values["confirm_jump"] = False' \
    '            pass'

# (al) the dialog does not hand its box over to "Correct Serial"
mutate jump-dialog om_managed_serial/wizard/reason.py \
    'self.lot_id._om_correct_name(self.new_name, self.reason, confirm_jump=self.confirm_jump)' \
    'self.lot_id._om_correct_name(self.new_name, self.reason)'

# (am) a direct creation keeps only two fields
mutate create-fields om_managed_serial/models/stock_lot.py \
    'for name, value in vals.items() if name not in ISSUED_FIELDS}' \
    'for name, value in vals.items() if name in ("ref", "note")}'

# (an) the company of the request is written to the issued record
mutate create-company om_managed_serial/models/stock_lot.py \
    'ISSUED_FIELDS = ("name", "product_id", "company_id", "om_number", "om_request_id")' \
    'ISSUED_FIELDS = ("name", "product_id", "om_number", "om_request_id")'

# Not in this script: "the administrator group implies the Inventory user
# group" (security/groups.xml). An implied group, once loaded, stays in the
# database when the line is removed from the file, so that mutation needs a
# new database: remove the implied_ids line, install into an empty database
# and run the tests; test_admin_group_alone_is_enough must fail.

exit $result
