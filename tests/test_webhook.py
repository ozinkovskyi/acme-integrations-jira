import hashlib
import hmac

from app.routes.webhook import _verify_signature, WEBHOOK_SECRET


def test_signature_pass() -> None:
    body = b'{"webhookEvent":"jira:issue_updated"}'
    sig = hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
    assert _verify_signature(body, f"sha256={sig}") is True


def test_signature_fail() -> None:
    body = b'{"webhookEvent":"jira:issue_updated"}'
    assert _verify_signature(body, "sha256=garbage") is False


def test_missing_header() -> None:
    assert _verify_signature(b"", None) is False
