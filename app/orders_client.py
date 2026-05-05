import requests
from app.config import ORDER_SERVICE_URL


def get_order_details(order_id: str, token: str):
    url = f"{ORDER_SERVICE_URL}/orders/{order_id}"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    try:
        response = requests.get(url, headers=headers, timeout=5)

        if response.status_code == 404:
            return None

        response.raise_for_status()
        data = response.json()
        print(f"Order Service response: {data}")
        return {
            "order_id": data["id"],
            "user_id": data.get("user_email"),
            "items": data["items"],
            "amount": data["total_amount"],
            "currency": data.get("currency", "INR"),
            "status": data.get("status", "created")
        }

    except requests.exceptions.RequestException as e:
        print(f"Error calling Order Service: {e}")
        return None