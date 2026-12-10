import sys
import asyncio
import httpx

CONCURRENCE = 10

sites = [
    ("GitHub", "https://github.com/{}", None),
    ("Codeberg", "https://codeberg.org/{}", None),
    ("HackerNews", "https://news.ycombinator.com/user?id={}", "No such user.")
    #("Reddit", "https://www.reddit.com/user/{}", "Sorry, nobody on Reddit goes by that name.")
]

headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "es-AR,es;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
}

async def check_site(client, semaphore, name, url_template, error_text, user):
    url = url_template.format(user)
    try:
        async with semaphore:
            r = await client.get(url, timeout = 5)
    except httpx.RequestError as e:
        print(f"[!] {name}: error de red ({e})")
        return

    #Check site blocking
    if r.status_code in (403,429):
        print(f"[!] {name}: bloqueado o limitado (código {r.status_code})")
        return
    
    if error_text is not None:
        if error_text in r.text:
            print(f"[-] {name}: no existe")
        else:
            print(f"[+] {name}: {url}")
    else:
        if r.status_code == 200:
            print(f"[+] {name}: {url}")
        elif r.status_code == 404:
            print(f"[-] {name}: no existe")
        else:
            print(f"[?] {name}: código {r.status_code}")

async def main(user):
    print(f"Buscando '{user}'...\n")
    print("Disclaimer: ")
    print(" [+] Cuenta encontrada.")
    print(" [-] No existe.")
    print(" [?] Código inexperado.")
    print(" [!] error de red.\n")

    semaphore = asyncio.Semaphore(CONCURRENCE)

    async with httpx.AsyncClient(headers = headers, follow_redirects = True) as client:
        tasks = [
            check_site(client, semaphore, name, url_template, error_text, user)
            for name, url_template, error_text in sites
        ]
        await asyncio.gather(*tasks)


if len(sys.argv) != 2:
    print("Uso: python usearch.py <user>")
    sys.exit(1)

asyncio.run(main(sys.argv[1]))
