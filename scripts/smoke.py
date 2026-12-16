"""Exercise a disposable stack. Run again with --verify after DB recreation."""
import json, sys, urllib.request, urllib.error, time

marker = sys.argv[sys.argv.index("--marker") + 1] if "--marker" in sys.argv else "demo-check"
base = sys.argv[1].rstrip("/")
def request(path, data=None, expected=200):
    req = urllib.request.Request(base + path, json.dumps(data).encode() if data else None,
                                 {"Content-Type": "application/json"})
    try:
        response = urllib.request.urlopen(req, timeout=8)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        assert response.status == expected, (path, response.status)
        return json.load(response)

for service, field in [("users", "name"), ("orders", "item")]:
    path = "/api/" + service
    for attempt in range(45):
        try:
            rows = request(path)
            break
        except (AssertionError, OSError):
            if attempt == 44:
                raise
            time.sleep(2)
    if "--verify" not in sys.argv:
        request(path, {field: ""}, 422)
        created = request(path, {field: marker}, 201)
        assert created in request(path)
    else:
        assert any(r[field] == marker for r in rows)
    print(service, "passed")
