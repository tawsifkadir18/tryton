# This file is part of the E-CASS Tryton configuration (GPL-3.0-or-later).
from trytond.tests.test_tryton import ModuleTestCase


class EcassControlsTestCase(ModuleTestCase):
    "Test E-CASS Controls module"
    module = 'ecass_controls'


del ModuleTestCase
