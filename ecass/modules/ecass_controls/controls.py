# This file is part of the E-CASS Tryton configuration (GPL-3.0-or-later).
"""Server-side financial controls for E-CASS on Tryton 8.0 LTS.

All checks run only for user-originated changes (``external``), so internal
processing (posting, reconciliation, closing) keeps the standard behaviour.

C1  Approvals reset on change: any user change to a draft invoice/journal
    entry (header or lines) clears the approval clicks registered on its
    Post button, so approvers always approve the final content.
C2  Reversal needs a second user: the Cancel Moves wizard leaves the
    reversing entry in draft; it is posted through the normal Post button
    and its two-user rule.
C3  Evidence lock: supporting documents and notes attached to posted
    invoices, journal entries and bank statements cannot be modified or
    deleted (new ones can still be added).
C4  Historical exchange-rate lock: a rate that is used by posted entries
    cannot be created (back-dated), changed or deleted.
C5  Analytic coding lock: analytic entries flagged non-editable by Tryton
    (document no longer draft) cannot be changed through the API either.
"""
from trytond.i18n import gettext
from trytond.model import dualmethod
from trytond.pool import Pool, PoolMeta
from trytond.transaction import Transaction

from .exceptions import LockedAnalyticError, LockedEvidenceError, LockedRateError

LOCKED_STATES = {
    'account.invoice': {'posted', 'paid', 'cancelled'},
    'account.move': {'posted'},
    'account.statement': {'posted'},
    }


def is_locked(record):
    if record is None or isinstance(record, str) or record.id is None:
        return False
    states = LOCKED_STATES.get(record.__name__)
    return bool(states) and getattr(record, 'state', None) in states


def reset_clicks(model, records, button='post'):
    pool = Pool()
    ButtonClick = pool.get('ir.model.button.click')
    records = [r for r in records if r.id is not None and r.id >= 0]
    if records:
        ButtonClick.reset(model, [button], records)


# --- C1 / C2 : journal entries ---------------------------------------------

class Move(metaclass=PoolMeta):
    __name__ = 'account.move'

    @classmethod
    def check_modification(cls, mode, moves, values=None, external=False):
        super().check_modification(
            mode, moves, values=values, external=external)
        if external and mode == 'write':
            reset_clicks(cls.__name__, [m for m in moves if m.state == 'draft'])

    @dualmethod
    def post(cls, moves):
        if Transaction().context.get('_ecass_hold_reversal'):
            # Reversing entries created by the cancel wizard stay draft
            moves = [m for m in moves
                if not (m.origin and str(m.origin).startswith('account.move,'))]
            if not moves:
                return
        super().post(moves)


class MoveLine(metaclass=PoolMeta):
    __name__ = 'account.move.line'

    @classmethod
    def check_modification(cls, mode, lines, values=None, external=False):
        super().check_modification(
            mode, lines, values=values, external=external)
        if external:
            Move = Pool().get('account.move')
            reset_clicks(Move.__name__, list({
                        l.move for l in lines
                        if l.move and l.move.state == 'draft'}))


class CancelMoves(metaclass=PoolMeta):
    __name__ = 'account.move.cancel'

    def transition_cancel(self):
        with Transaction().set_context(_ecass_hold_reversal=True):
            return super().transition_cancel()


# --- C1 : invoices ---------------------------------------------------------

class Invoice(metaclass=PoolMeta):
    __name__ = 'account.invoice'

    @classmethod
    def check_modification(cls, mode, invoices, values=None, external=False):
        super().check_modification(
            mode, invoices, values=values, external=external)
        if external and mode == 'write':
            reset_clicks(cls.__name__, [
                    i for i in invoices if i.state in {'draft', 'validated'}])


class InvoiceLine(metaclass=PoolMeta):
    __name__ = 'account.invoice.line'

    @classmethod
    def check_modification(cls, mode, lines, values=None, external=False):
        super().check_modification(
            mode, lines, values=values, external=external)
        if external:
            Invoice = Pool().get('account.invoice')
            reset_clicks(Invoice.__name__, list({
                        l.invoice for l in lines
                        if l.invoice
                        and l.invoice.state in {'draft', 'validated'}}))


# --- C3 : evidence lock -----------------------------------------------------

class _EvidenceLockMixin:
    __slots__ = ()
    _evidence_free_fields = set()

    @classmethod
    def check_modification(cls, mode, records, values=None, external=False):
        super().check_modification(
            mode, records, values=values, external=external)
        if not external or mode not in {'write', 'delete'}:
            return
        if (mode == 'write' and values
                and set(values) <= cls._evidence_free_fields):
            return
        for record in records:
            if is_locked(record.resource):
                raise LockedEvidenceError(gettext(
                        'ecass_controls.msg_evidence_locked',
                        attachment=record.rec_name,
                        record=record.resource.rec_name))


class Attachment(_EvidenceLockMixin, metaclass=PoolMeta):
    __name__ = 'ir.attachment'


class Note(_EvidenceLockMixin, metaclass=PoolMeta):
    __name__ = 'ir.note'
    _evidence_free_fields = {'unread'}


# --- C4 : exchange-rate lock -------------------------------------------------

class CurrencyRate(metaclass=PoolMeta):
    __name__ = 'currency.currency.rate'

    @classmethod
    def _ecass_used_by(cls, currency, date, exclude_ids=()):
        "Return a posted move using the rate effective from date, if any"
        pool = Pool()
        Line = pool.get('account.move.line')
        Company = pool.get('company.company')
        following = cls.search([
                ('currency', '=', currency.id),
                ('date', '>', date),
                ('id', 'not in', list(exclude_ids)),
                ], order=[('date', 'ASC')], limit=1)
        domain = [
            ('move.state', '=', 'posted'),
            ('move.date', '>=', date),
            ]
        if following:
            domain.append(('move.date', '<', following[0].date))
        if currency in {c.currency for c in Company.search([])}:
            domain.append(('second_currency', '!=', None))
        else:
            domain.append(('second_currency', '=', currency.id))
        lines = Line.search(domain, limit=1)
        return lines[0].move if lines else None

    @classmethod
    def check_modification(cls, mode, rates, values=None, external=False):
        super().check_modification(
            mode, rates, values=values, external=external)
        if not external:
            return
        for rate in rates:
            checks = [(rate.currency, rate.date, ())]
            if mode == 'write' and values and 'date' in values:
                checks.append((rate.currency, values['date'], (rate.id,)))
            for currency, date, exclude in checks:
                move = cls._ecass_used_by(currency, date, exclude)
                if move:
                    raise LockedRateError(gettext(
                            'ecass_controls.msg_rate_locked',
                            currency=currency.code, date=date,
                            move=move.rec_name))


# --- C5 : analytic coding lock -----------------------------------------------

class AnalyticAccountEntry(metaclass=PoolMeta):
    __name__ = 'analytic.account.entry'

    @classmethod
    def check_modification(cls, mode, entries, values=None, external=False):
        super().check_modification(
            mode, entries, values=values, external=external)
        if not external:
            return
        for entry in entries:
            if not entry.editable:
                origin = entry.origin
                raise LockedAnalyticError(gettext(
                        'ecass_controls.msg_analytic_locked',
                        origin=origin.rec_name if origin else entry.rec_name))
