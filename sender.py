import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from headers import build_headers

class FBSender:
    def __init__(self, proxy=None):
        self.proxy = proxy
        self.session = self._make_session()

    def _make_session(self):
        s = requests.Session()
        retries = Retry(total=2, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504])
        s.mount("https://", HTTPAdapter(max_retries=retries))
        if self.proxy:
            s.proxies = {"http": self.proxy, "https": self.proxy}
        return s

    def request_reset(self, number: str):
        try:
            # Warmup request to get cookies
            self.session.get("https://www.facebook.com/login/identify/", headers=build_headers(), timeout=10)
            
            url = "https://www.facebook.com/login/identify/?ctx=recover&ars=facebook_login"
            payload = {"email": number, "did_submit": "Search", "_fb_noscript": "1"}
            
            r = self.session.post(url, data=payload, headers=build_headers(), timeout=10, allow_redirects=True)
            body = r.text.lower()

            if "checkpoint" in r.url or "recover/initiate" in r.url:
                return {"ok": True, "msg": "OTP Sent (Reset flow entered)"}
            if "no account" in body or "couldn't find" in body or "couldn’t find" in body:
                return {"ok": False, "msg": "Account not found"}
            if "please wait" in body or "temporarily blocked" in body or "too many" in body:
                return {"ok": False, "msg": "Rate limited (Change Proxy)"}
            if r.status_code == 429:
                return {"ok": False, "msg": "HTTP 429 (Too many requests)"}
            
            return {"ok": True, "msg": "Request sent (Maybe successful)"}
        except Exception as e:
            return {"ok": False, "msg": f"Network/Proxy Error"}
