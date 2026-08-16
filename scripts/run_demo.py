import json
import urllib.request

url = "http://localhost:8000/api/v1/demo/cancellation"
req = urllib.request.Request(url, method="POST")
with urllib.request.urlopen(req, timeout=60) as response:
    print(json.dumps(json.loads(response.read()), indent=2, default=str))
