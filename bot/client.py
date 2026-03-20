from __future__ import annotations
import hashlib, hmac, os, time
from urllib.parse import urlencode
import requests
from bot.logging_config import setup_logging

logger = setup_logging().getChild("client")
TESTNET_BASE_URL = "https://testnet.binancefuture.com"

class BinanceAPIError(Exception):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message}")

class BinanceClient:
    def __init__(self, api_key=None, api_secret=None,
                 base_url=TESTNET_BASE_URL, timeout=10):
        self.api_key    = api_key    or os.getenv("BINANCE_API_KEY", "")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET", "")
        self.base_url   = base_url.rstrip("/")
        self.timeout    = timeout
        if not self.api_key or not self.api_secret:
            raise EnvironmentError(
                "Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables.")
        self._session = requests.Session()
        self._session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.debug("BinanceClient initialised. Base URL: %s", self.base_url)

    def _sign(self, params):
        params["timestamp"] = int(time.time() * 1000)
        qs = urlencode(params)
        sig = hmac.new(self.api_secret.encode(), qs.encode(), hashlib.sha256).hexdigest()
        params["signature"] = sig
        return params

    def _request(self, method, endpoint, params=None, signed=False):
        params = params or {}
        if signed:
            params = self._sign(params)
        url = f"{self.base_url}{endpoint}"
        logger.debug("→ %s %s params=%s", method, url,
                     {k:v for k,v in params.items() if k != "signature"})
        try:
            if method == "GET":
                r = self._session.get(url, params=params, timeout=self.timeout)
            elif method == "POST":
                r = self._session.post(url, data=params, timeout=self.timeout)
            elif method == "DELETE":
                r = self._session.delete(url, params=params, timeout=self.timeout)
        except requests.exceptions.ConnectionError as e:
            raise ConnectionError("Cannot reach Binance Testnet.") from e
        except requests.exceptions.Timeout as e:
            raise TimeoutError(f"Request timed out after {self.timeout}s.") from e
        logger.debug("← %d body=%s", r.status_code, r.text[:300])
        data = r.json()
        if isinstance(data, dict) and data.get("code", 0) < 0:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown"))
        return data

    def ping(self):
        try:
            self._request("GET", "/fapi/v1/ping")
            logger.info("Ping OK")
            return True
        except Exception as e:
            logger.warning("Ping failed: %s", e)
            return False

    def get_server_time(self):
        return self._request("GET", "/fapi/v1/time")["serverTime"]

    def place_order(self, **kwargs):
        logger.info("Placing: %s", {k:v for k,v in kwargs.items()})
        return self._request("POST", "/fapi/v1/order", params=kwargs, signed=True)

    def get_account_info(self):
        return self._request("GET", "/fapi/v2/account", params={}, signed=True)
