from __future__ import annotations

import hashlib
import ipaddress
import re

UUID_RE = re.compile(r"(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")
IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
ROUTE_ID_RE = re.compile(r"(?i)(?P<prefix>/(?:users|orders|customers|accounts|sessions)/)(?P<value>\d+)(?=/|[?#\s]|$)")
NAMED_ID_RE = re.compile(
    r"(?i)\b(?P<key>user_id|user|order_id|order|customer_id|customer|account_id|account|"
    r"request_id|trace_id|session_id|key_id|cluster_id)(?P<separator>\s*(?:=|:|#|is)?\s*)"
    r"(?P<value>(?:[0-9a-f]{8,}-[0-9a-f-]{4,}|[0-9a-f]{8,}|[0-9]+))\b"
)


def _replace_ipv4(match: re.Match[str]) -> str:
    value = match.group(0)
    try:
        ipaddress.IPv4Address(value)
    except ipaddress.AddressValueError:
        return value
    return "<IP>"


ROUTE_TOKENS = {
    "users": "USER_ID",
    "orders": "ORDER_ID",
    "customers": "CUSTOMER_ID",
    "accounts": "ACCOUNT_ID",
    "sessions": "SESSION_ID",
}

ID_TOKENS = {
    "user": "USER_ID",
    "user_id": "USER_ID",
    "order": "ORDER_ID",
    "order_id": "ORDER_ID",
    "customer": "CUSTOMER_ID",
    "customer_id": "CUSTOMER_ID",
    "account": "ACCOUNT_ID",
    "account_id": "ACCOUNT_ID",
    "request_id": "REQUEST_ID",
    "trace_id": "TRACE_ID",
    "session_id": "SESSION_ID",
    "key_id": "KEY_ID",
    "cluster_id": "CLUSTER_ID",
}


def _replace_route_id(match: re.Match[str]) -> str:
    prefix = match.group("prefix")
    route = prefix.strip("/").lower()
    token = ROUTE_TOKENS.get(route, "RESOURCE_ID")
    return f"{prefix}<{token}>"


def _replace_named_id(match: re.Match[str]) -> str:
    key = match.group("key")
    separator = match.group("separator") or " "
    token = ID_TOKENS.get(key.lower())
    if token is None:
        return match.group(0)
    return f"{key}{separator}<{token}>"


def normalize_message(message: str) -> str:
    normalized = re.sub(
        r"(?i)(\b(?:open file|file_path=|path=)\s*)(?:/[^\s]+|[A-Z]:\\[^\s]+)", r"\1<FILE_PATH>", message
    )
    normalized = UUID_RE.sub("<UUID>", normalized)
    normalized = IPV4_RE.sub(_replace_ipv4, normalized)
    normalized = ROUTE_ID_RE.sub(_replace_route_id, normalized)
    return NAMED_ID_RE.sub(_replace_named_id, normalized)


def group_fingerprint(level: str, template: str) -> str:
    payload = f"{level.upper()}\x1f{template}".encode()
    return hashlib.sha256(payload).hexdigest()
