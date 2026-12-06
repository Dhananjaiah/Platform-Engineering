"""Synthetic traffic: about 8 requests a second to the service, split between its two pages."""
import time, urllib.request, urllib.error, uuid
URL = "http://eta-api.checkout.svc"
while True:
    for path in ("/eta", "/eta", "/eta", "/"):
        try: urllib.request.urlopen(URL + path, timeout=2).read()
        except (urllib.error.URLError, OSError): pass
        time.sleep(0.12)
