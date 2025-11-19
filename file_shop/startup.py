"""
Utilities that keep the database schema in sync at process start.

This module exposes :func:`ensure_database_schema` which can be imported and
called from any entrypoint (manage.py, ASGI/WSGI, Celery, etc.) to make sure the
database connection is available and all migrations are applied before the
process starts serving traffic.
"""

from __future__ import annotations

import os
import threading
from typing import Optional, Sequence


_AUTO_COMMANDS: Sequence[str] = ('runserver', 'shell', 'shell_plus')
_SKIP_COMMANDS: Sequence[str] = ('migrate', 'makemigrations', 'sqlmigrate', 'showmigrations')
_lock = threading.Lock()
_already_ran = False


def _should_run(command: Optional[str]) -> bool:
    """Determine whether the database auto-fix logic should execute."""
    if os.environ.get('DJANGO_DISABLE_AUTO_DB_FIX') == '1':
        return False

    if command and command in _SKIP_COMMANDS:
        return False

    if command is None:
        # Called from ASGI/WSGI startup – always check once.
        return True

    if command not in _AUTO_COMMANDS:
        return False

    if command == 'runserver':
        # Skip the autoreload fork that Django spawns.
        run_main = os.environ.get('RUN_MAIN')
        return run_main in (None, 'true')

    return True


def ensure_database_schema(command: Optional[str] = None) -> None:
    """
    Ensure the default database is reachable and fully migrated.

    The function is idempotent within a process, lightweight when the schema is
    already up-to-date, and emits console messages only when something needs
    attention.
    """
    global _already_ran

    if not _should_run(command):
        return

    with _lock:
        if _already_ran:
            return

        try:
            _apply_pending_migrations()
        finally:
            _already_ran = True


def _apply_pending_migrations() -> None:
    import django
    from django.core.management import call_command
    from django.db import connections
    from django.db.migrations.executor import MigrationExecutor
    from django.db.utils import OperationalError

    django.setup()

    connection = connections['default']
    try:
        connection.ensure_connection()
    except OperationalError as exc:
        print(f"[auto-db-check] Database unavailable: {exc}")
        return

    executor = MigrationExecutor(connection)
    plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
    if not plan:
        return

    print("[auto-db-check] Applying pending migrations...")
    try:
        call_command('migrate', interactive=False, run_syncdb=True, verbosity=0)
    except OperationalError as exc:
        if getattr(exc, 'args', (None,))[0] == 1050:
            print("[auto-db-check] Existing tables detected, reconciling with fake_initial...")
            call_command(
                'migrate',
                interactive=False,
                run_syncdb=True,
                verbosity=0,
                fake_initial=True,
            )
        else:
            raise
    print("[auto-db-check] Database schema synchronized.")

