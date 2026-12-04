import pytest


@pytest.fixture(scope="session")
def api_url():
    return "http://localhost:15000"


@pytest.fixture(scope="session")
def frontend_url():
    return "http://localhost:13000"
