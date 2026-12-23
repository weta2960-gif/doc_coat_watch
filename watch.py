import os
import re
import urllib.error
import urllib.parse
import urllib.request

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
URL = "https://document-document.com/product/b9839886-dbc6-4a07-beb7-fd6ab565956a"


def send_tg(text: str) -> None:
    api = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(api, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=15) as res:
        res.read()


def main() -> None:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "ko-KR,ko;q=0.9",
    }
    try:
        req = urllib.request.Request(URL, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as res:
            html = res.read().decode("utf-8", errors="ignore")
            status = res.status
    except urllib.error.HTTPError as e:
        send_tg(f"[도큐먼트 코트] 접속 실패: HTTP {e.code}")
        return
    except Exception as e:
        send_tg(f"[도큐먼트 코트] 에러: {type(e).__name__}: {e}")
        return

    title_match = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    title = title_match.group(1).strip() if title_match else "제목 없음"
    sold_out = "품절" in html or "SOLD OUT" in html.upper()
    prices = re.findall(r"[\d,]{5,}\s*원", html)
    price_preview = ", ".join(list(dict.fromkeys(prices))[:3]) if prices else "가격 미감지"

    send_tg(
        f"[도큐먼트 코트 테스트]\n"
        f"- 상태: HTTP {status}\n"
        f"- 길이: {len(html)}자\n"
        f"- 제목: {title}\n"
        f"- 품절 키워드: {'있음' if sold_out else '없음'}\n"
        f"- 감지된 가격: {price_preview}\n"
        f"{URL}"
    )


if __name__ == "__main__":
    main()
