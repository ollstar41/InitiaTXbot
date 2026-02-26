import requests
import json

RPC_URL = 'https://rpc.initia.xyz/tx_search'
ADDRESS = ''  #your address

def debug_rpc():
    # looking for income & outcome TX's
    query = f"transfer.sender='{ADDRESS}' OR transfer.recipient='{ADDRESS}'"
    params = {
        'query': query,
        'page': 1,
        'per_page': 5,
        'order_by': 'desc'
    }
    r = requests.get(RPC_URL, params=params)
    print("RPC Request URL:", r.url)
    print("Status code:", r.status_code)
    try:
        data = r.json()
        print("RPC JSON response:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except ValueError:
        print("RPC parcing failed:", r.text)

if __name__ == "__main__":
    debug_rpc()
