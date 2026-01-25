import inspect

from src.db.session import SessionLocal, get_db


def test_get_db_is_generator():
    assert inspect.isgeneratorfunction(get_db)


def test_session_local_is_configured():
    assert SessionLocal is not None


def test_get_db_yields_session():
    gen = get_db()
    session = next(gen)
    assert session is not None
    try:
        next(gen)
    except StopIteration:
        pass
