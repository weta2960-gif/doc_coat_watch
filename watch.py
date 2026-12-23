import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"].strip()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip()
URL = "https://document-document.com/product/b9839886-dbc6-4a07-beb7-fd6ab565956a"
STATE_FILE = Path("state.json")


def send_tg(text: str) -> None:
    api = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(api, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=15) as res:
        res.read()


def fetch_status() -> dict:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "ko-KR,ko;q=0.9",
    }
    req = urllib.request.Request(URL, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as res:
        html = res.read().decode("utf-8", errors="ignore")

    title_match = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    title = title_match.group(1).strip() if title_match else "도큐먼트 코트"

    # 가장 큰 원화 금액을 상품 가격으로 간주 (배송비 3,000원/6,000원 제외)
    raw_prices = re.findall(r"([\d,]{5,})\s*원", html)
    nums = [int(p.replace(",", "")) for p in raw_prices if int(p.replace(",", "")) >= 100000]
    price = max(nums) if nums else 0

    sold_out = "품절" in html or "SOLD OUT" in html.upper()
    return {"title": title, "price": price, "sold_out": sold_out}


def main() -> None:
    curr = fetch_status()
    prev = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else None

    if prev is None:
        send_tg(
            f"[감시 시작] {curr['title']}\n"
            f"- 현재 가격: {curr['price']:,}원\n"
            f"- 품절 키워드: {'있음' if curr['sold_out'] else '없음'}\n"
            f"{URL}"
        )
    else:
        changes = []
        if curr["price"] != prev.get("price") and curr["price"] > 0:
            diff = curr["price"] - prev.get("price", 0)
            arrow = "하락" if diff < 0 else "변동"
            changes.append(f"가격 {arrow}: {prev.get('price', 0):,}원 → {curr['price']:,}원")
        if curr["sold_out"] != prev.get("sold_out"):
            state_txt = "품절됨" if curr["sold_out"] else "재입고(품절 해제) 가능성!"
            changes.append(f"재고 상태: {state_txt}")

        if changes:
            send_tg(
                f"[도큐먼트 코트 변동 알림]\n"
                + "\n".join(f"- {c}" for c in changes)
                + f"\n{URL}"
            )

    STATE_FILE.write_text(json.dumps(curr, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
