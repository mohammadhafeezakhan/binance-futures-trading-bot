import time
import hmac
import hashlib
import requests
import logging
from urllib.parse import urlencode
from config import API_KEY, API_SECRET, BASE_URL


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class BinanceFuturesClient:

    def __init__(self):
        if not API_KEY or not API_SECRET:
            raise ValueError("API credentials not set in .env file")

        self.api_key = API_KEY
        self.api_secret = API_SECRET.encode()
        self.base_url = BASE_URL

    def _sign(self, params: dict) -> str:
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret,
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _send_request(self, method: str, endpoint: str, params: dict):
        params["timestamp"] = int(time.time() * 1000)
        params["signature"] = self._sign(params)

        headers = {
            "X-MBX-APIKEY": self.api_key
        }

        try:
            if method == "POST":
                response = requests.post(
                    f"{self.base_url}{endpoint}",
                    headers=headers,
                    params=params,
                    timeout=10
                )
            elif method == "GET":
                response = requests.get(
                    f"{self.base_url}{endpoint}",
                    headers=headers,
                    params=params,
                    timeout=10
                )
            else:
                raise ValueError("Unsupported HTTP method")

            response.raise_for_status()
            return response.json()

        except requests.exceptions.HTTPError:
            logging.error(f"HTTP Error: {response.text}")
            raise
        except requests.exceptions.RequestException as e:
            logging.error(f"Request Error: {e}")
            raise

    def place_order(self, symbol: str, side: str, order_type: str,
                    quantity: float, price: float = None):

        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity
        }

        if order_type.upper() == "LIMIT":
            if not price:
                raise ValueError("Price required for LIMIT order")
            params["price"] = price
            params["timeInForce"] = "GTC"

        logging.info(f"Placing order: {params}")

        return self._send_request("POST", "/fapi/v1/order", params)