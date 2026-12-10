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


def test_nginx_sets_hsts_with_preload(nginx_client):
    """The nginx service should send a preload-eligible HSTS header."""
    nginx_client.request("GET", "/")
    response = nginx_client.getresponse()
    response.read()

    assert (
        response.headers["strict-transport-security"]
        == "max-age=31536000; includeSubDomains; preload"
    )


def test_nginx_sets_content_security_policy(nginx_client):
    """The nginx service should send a Content-Security-Policy header."""
    nginx_client.request("GET", "/")
    response = nginx_client.getresponse()
    response.read()

    assert "default-src 'self'" in response.headers["content-security-policy"]


def test_nginx_omits_deprecated_xss_protection(nginx_client):
    """The nginx service should not send the deprecated X-XSS-Protection header."""
    nginx_client.request("GET", "/")
    response = nginx_client.getresponse()
    response.read()

    assert response.headers["x-xss-protection"] is None
