# This file is part of the E-CASS Tryton configuration (GPL-3.0-or-later).
from trytond.exceptions import UserError
from trytond.model.exceptions import AccessError


class LockedEvidenceError(AccessError):
    pass


class LockedRateError(UserError):
    pass


class LockedAnalyticError(AccessError):
    pass
