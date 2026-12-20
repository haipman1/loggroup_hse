from loggroup.normalization import group_fingerprint, normalize_message


def test_dynamic_user_and_ip_values_are_normalized():
    first = normalize_message("Connection timeout for user 125 at 10.1.2.3")
    second = normalize_message("Connection timeout for user 847 at 192.0.2.14")
    assert first == second
    assert "<USER_ID>" in first
    assert "<IP>" in first


def test_uuid_and_route_id_are_normalized():
    first = normalize_message("Request 123e4567-e89b-12d3-a456-426614174000 failed for /orders/123")
    second = normalize_message("Request 123e4567-e89b-12d3-a456-426614174001 failed for /orders/999")
    assert first == second
    assert "<UUID>" in first
    assert "/orders/<ORDER_ID>" in first


def test_http_codes_and_operation_names_are_preserved():
    not_found = normalize_message("HTTP status 404 for /orders/123")
    server_error = normalize_message("HTTP status 500 for /orders/456")
    read_error = normalize_message("Cache read failed for key_id=123")
    write_error = normalize_message("Cache write failed for key_id=456")
    assert not_found != server_error
    assert read_error != write_error
    assert "404" in not_found and "500" in server_error


def test_group_fingerprint_includes_level():
    assert group_fingerprint("ERROR", "connection failed") != group_fingerprint("CRITICAL", "connection failed")


def test_invalid_ipv4_is_not_masked():
    assert normalize_message("connection to 999.999.999.999 failed") == "connection to 999.999.999.999 failed"


def test_contextual_file_path_and_hex_request_id():
    assert normalize_message("request_id=ab12cd98 operation failed") == "request_id=<REQUEST_ID> operation failed"
    assert normalize_message("Failed to open file /var/data/tenant-17/report.csv") == "Failed to open file <FILE_PATH>"
    assert normalize_message("Database error code 23505") != normalize_message("Database error code 08006")
    assert normalize_message("Connection to 192.0.2.15:5432 failed") == "Connection to <IP>:5432 failed"


def test_unicode_identifier_names_do_not_crash():
    assert normalize_message("user_ıd=12 failed") == "user_ıd=12 failed"
    assert normalize_message("HTTP 404 /uſers/12") == "HTTP 404 /uſers/<RESOURCE_ID>"
