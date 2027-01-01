import urllib.request, json, os, sys
port=os.environ.get("OMNIWARDEN_PORT","8765")
try:
    print(json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/health",timeout=3)))
except Exception as e:
    print("unhealthy:",e); sys.exit(1)
