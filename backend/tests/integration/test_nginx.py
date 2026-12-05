"""Integration tests for the nginx service."""

from http.client import HTTPConnection

import pytest


def test_nginx_redirects_http_to_https(nginx_service):
    """The nginx service should redirect HTTP to HTTPS."""
    client = HTTPConnection(nginx_service.ip, timeout=5)
    client.request("GET", "/")
    response = client.getresponse()

    assert response.status == 301
    assert response.headers["location"] == f"https://{nginx_service.ip}/"


@pytest.mark.parametrize("path", [
    "/",
    "/a/route/of/the/app",
])
def test_nginx_serves_the_frontend(path, nginx_client):
    """The nginx service should serve the calendar from the frontend, which falls back to its index."""
    nginx_client.request("GET", path)
    response = nginx_client.getresponse()

    assert response.status == 200
    assert "text/html" in response.headers["content-type"]
    assert b'<div id="root">' in response.read()


def test_nginx_status(nginx_service):
    """The nginx service should expose its status on the internal port."""
    client = HTTPConnection(nginx_service.ip, 8080, timeout=5)
    client.request("GET", "/nginx_status")
    response = client.getresponse()

    assert response.status == 200
    assert b"Active connections" in response.read()
