"""Service fixtures."""

import ssl
from http.client import HTTPSConnection

import pytest


@pytest.fixture(scope="session")
def compose_env(compose_project_name):
    """Environment variables for the services."""
    return {
        "COMPOSE_PROJECT_NAME": compose_project_name,
        "SERVER_HOSTNAME": "test.local",
        "CERT_SELF_SIGNED": "1",
        "CERT_RELOAD_INTERVAL": "1",
        "SHEET_ID": "test",
    }


@pytest.fixture(scope="session")
def certbot_service(compose_server):
    """Certbot service fixture, with a self-signed dev cert."""
    server = compose_server("Ready")
    with server.run("certbot") as service:
        yield service


@pytest.fixture(scope="session")
def nginx_service(compose_server):
    """Nginx service fixture, with the frontend behind it."""
    server = compose_server("start worker process")
    with server.run("nginx") as service:
        yield service


@pytest.fixture
def nginx_client(nginx_service):
    """Client to the nginx service fixture, over the self-signed dev cert."""
    client = HTTPSConnection(nginx_service.ip, timeout=5, context=ssl._create_unverified_context())  # noqa: S323
    yield client
    client.close()
