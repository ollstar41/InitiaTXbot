import requests
import time
import telebot

TOKEN    = '' #BOT Token
CHAT_ID  = '' #TG Chat ID
ADDRESS  = '' #your address

bot = telebot.TeleBot(TOKEN)
last_seen = set()

TOKEN_MAPPING = {
    "uinit": "INIT",
    "ibc/6490A7EAB61059BFC1CDDEB05917DD70BDF3A611654162A1A47DB930D40D8AF4": "USDC"
}

def get_transactions(address, offset=0):
    url = f"https://celatone-api-prod.alleslabs.dev/v1/initia/interwoven-1/accounts/{address}/txs?limit=10&offset={offset}"
    try:
        response = requests.get(url)
        if response.status_code != 200:
            print(f"Failed to fetch transactions, status code {response.status_code}")
            return []
        data = response.json()
        return data.get("items", [])
    except Exception as e:
        print(f"Error fetching transactions: {e}")
        return []

def parse_and_notify(txs):
    global last_seen
    new_txs = []
    for tx in txs:
        if not isinstance(tx, dict):
            print(f"Invalid transaction format: {tx}")
            continue
        tx_hash = tx.get("hash", "").replace("\\x", "")
        if not tx_hash or tx_hash in last_seen:
            continue
        new_txs.append((tx, tx_hash))
    
    for tx, tx_hash in reversed(new_txs):
        timestamp = tx.get("created", "")[:19].replace("T", " ")
        messages = tx.get("messages", [])
        action = messages[0].get("detail", {}).get("@type", "unknown") if messages else "unknown"
        amount = 0
        token_denom = "unknown"
        sender = ""
        receiver = ""
        for message in messages:
            detail = message.get("detail", {})
            amounts = detail.get("amount", []) if isinstance(detail.get("amount"), list) else [detail.get("amount", {})]
            sender = detail.get("from_address", "")
            receiver = detail.get("to_address", "")
            for item in amounts:
                if isinstance(item, dict):
                    try:
                        amount += int(item.get("amount", 0))
                        token_denom = item.get("denom", "unknown")
                    except (ValueError, TypeError):
                        continue
        amount_in_tokens = amount / 1000000
        token_type = TOKEN_MAPPING.get(token_denom, "unknown")
        tx_url = f"https://scan.initia.xyz/interwoven-1/tx/{tx_hash}"
        token_contract_url = f"https://scan.initia.xyz/interwoven-1/denom/{token_denom}"
        tx_type = "SEND" if sender == ADDRESS else "RECEIVE" if receiver == ADDRESS else "UNKNOWN"
        msg = f"📦 Tx: <a href='{tx_url}'>Initia Scan</a>\n🕒 {timestamp}\n🔄 Type: {tx_type}\n🪙 <a href='{token_contract_url}'>{token_type}</a>: {amount_in_tokens}"
        try:
            bot.send_message(CHAT_ID, msg, parse_mode="HTML")
            last_seen.add(tx_hash)
        except Exception as e:
            print(f"Error sending message: {e}")

bot.send_message(CHAT_ID, "🤖 Bot started. Waiting for new transactions...")
txs = get_transactions(ADDRESS, offset=0)
for tx in txs:
    if isinstance(tx, dict):
        tx_hash = tx.get("hash", "").replace("\\x", "")
        if tx_hash:
            last_seen.add(tx_hash)
print("Initialized with existing transactions. Waiting for new ones...")

while True:
    try:
        txs = get_transactions(ADDRESS, offset=0)
        if not txs:
            print("No new transactions...")
        else:
            new_txs_count = sum(1 for tx in txs if tx.get("hash", "").replace("\\x", "") not in last_seen)
            if new_txs_count > 0:
                print(f"Found {new_txs_count} new transactions!")
                parse_and_notify(txs)
            else:
                print("No new transactions since last check...")
    except Exception as e:
        print(f"Error: {e}")
    time.sleep(15)