import sys
import asyncio
import httpx

CONCURRENCE = 10

RED = "\033[38;2;255;80;80m"
GREEN = "\033[38;2;80;220;120m"
YELLOW = "\033[38;2;230;200;80m"
GRAY = "\033[38;2;150;150;150m"
RESET = "\033[0m"

sites = [
    ("Codeberg", "https://codeberg.org/{}", None, None),
    ("Dev.to", "https://dev.to/{}", None, None),
    ("GitHub", "https://github.com/{}", None, None),
    ("Gravatar", "https://gravatar.com/{}", None, None),
    ("Tumblr", "https://{}.tumblr.com", None, None),
    ("Wikipedia", "https://wikipedia.org/wiki/User:{}", None, None),
    #URL with detection string
    ("HackerNews", "https://news.ycombinator.com/user?id={}", "No such user.", None),
    ("Steam", "https://steamcommunity.com/id/{}", "the specified profile could not be found", {"User-Agent": "Mozilla/5.0"}),
]

headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "es-AR,es;q=0.9,en;q=0.8",
}

def paintText(text, color):
    return f"{color}{text}{RESET}"

async def check_site(client, semaphore, name, url_template, error_text, custom_headers, user):
    url = url_template.format(user)
    request_headers = custom_headers if custom_headers is not None else headers
    try:
        async with semaphore:
            r = await client.get(url, headers = request_headers, timeout = 5)
    except httpx.RequestError as e:
        print(paintText(f"[!] {name}: error de red ({e})", GRAY))
        return

    #Check site blocking
    if r.status_code in (403,429):
        print(paintText(f"[!] {name}: bloqueado o limitado (código {r.status_code})", GRAY))
        return
    
    if error_text is not None:
        if error_text.lower() in r.text.lower():
            print(paintText(f"[-] {name}: no existe el usuario {user}", RED))
        else:
            print(paintText(f"[+] {name}: la cuenta existe como {url}", GREEN))
    else:
        if r.status_code == 200:
            print(paintText(f"[+] {name}: la cuenta existe como {url}", GREEN))
        elif r.status_code == 404:
            print(paintText(f"[-] {name}: no existe el usuario {user}", RED))
        else:
            print(paintText(f"[?] {name}: código {r.status_code}", RED))

async def main(user):
    print(f"Buscando el usuario '{user}'...\n")
    print("Disclaimer: ")
    print(" [+] Cuenta encontrada.")
    print(" [-] No existe.")
    print(" [?] Código inexperado.")
    print(" [!] error de red.\n")

    semaphore = asyncio.Semaphore(CONCURRENCE)

    async with httpx.AsyncClient(follow_redirects = True) as client:
        tasks = [
            check_site(client, semaphore, name, url_template, error_text, custom_headers, user)
            for name, url_template, error_text, custom_headers in sites
        ]
        await asyncio.gather(*tasks)


if len(sys.argv) != 2:
    print("Uso: python usearch.py <user>")
    sys.exit(1)

asyncio.run(main(sys.argv[1]))
