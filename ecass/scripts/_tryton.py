"""Shared helper: open a server-side transaction (user 0 = internal superuser)
without any network login. Used only by administration scripts run on the
server; never exposed over HTTP."""
import contextlib
import os


@contextlib.contextmanager
def transaction(database, config_file=None, user=0, readonly=False):
    from trytond import config
    config.update_etc(config_file or os.environ.get('TRYTOND_CONFIG'))
    from trytond.pool import Pool
    from trytond.transaction import Transaction
    Pool.start()
    pool = Pool(database)
    pool.init()
    with Transaction().start(database, user, readonly=readonly) as t:
        yield pool, t
        if not readonly:
            t.commit()
