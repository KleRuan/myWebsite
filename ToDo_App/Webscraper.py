import urllib.request
import re

def fetch(url):
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0",
            }
        )
        return urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="ignore")
    except:
        return ""

# UNIVERSAL PRICE REGEX
PRICE_RE = re.compile(r'R\s*([0-9]+(?:\.[0-9]{1,2})?)', re.I)

# -------------------------------
# WOOLWORTHS PARSER
# -------------------------------
def parse_woolworths(html, query):
    # Product tiles
    blocks = re.findall(r'<article[^>]*?product-tile.*?</article>', html, re.S)

    results = []

    for block in blocks:
        # name
        name_m = re.search(r'"name":"([^"]+)"', block)
        if not name_m:
            continue
        name = name_m.group(1).lower()

        # fuzzy matching
        if not all(w in name for w in query.split()):
            continue

        # price
        price_m = PRICE_RE.search(block)
        if not price_m:
            continue
        price = float(price_m.group(1))

        results.append((price, name))

    return results

# -------------------------------
# CHECKERS PARSER
# -------------------------------
def parse_checkers(html, query):
    # product grid items
    blocks = re.findall(r'<div class="product-list-item.*?</div></div>', html, re.S)

    results = []

    for block in blocks:
        # Name
        name_m = re.search(r'"productName":"([^"]+)"', block)
        if not name_m:
            continue
        name = name_m.group(1).lower()

        if not all(w in name for w in query.split()):
            continue

        # Price
        price_m = re.search(r'"price":\s*([0-9]+(?:\.[0-9]{1,2})?)', block)
        if not price_m:
            continue

        price = float(price_m.group(1))

        results.append((price, name))

    return results

# -------------------------------
# PICK N PAY PARSER
# -------------------------------
def parse_pnp(html, query):
    # Every product is inside a div with data-product-name
    blocks = re.findall(r'<div[^>]+data-product-name="[^"]+".*?</div>', html, re.S)

    results = []

    for block in blocks:
        # Name
        name_m = re.search(r'data-product-name="([^"]+)"', block)
        if not name_m:
            continue
        name = name_m.group(1).lower()

        if not all(w in name for w in query.split()):
            continue

        # Price
        price_m = PRICE_RE.search(block)
        if not price_m:
            continue

        price = float(price_m.group(1))

        results.append((price, name))

    return results


# -------------------------------
# MAIN SCRAPER LOGIC
# -------------------------------
def scrape(query):
    q = query.replace(" ", "+").lower()

    urls = {
        "Woolworths": f"https://www.woolworths.co.za/cat?Ntt={q}",
        "Checkers":   f"https://www.checkers.co.za/search?q={q}",
        "Pick n Pay": f"https://www.pnp.co.za/pnpstorefront/pnp/en/search?q={q}",
    }

    parsers = {
        "Woolworths": parse_woolworths,
        "Checkers": parse_checkers,
        "Pick n Pay": parse_pnp,
    }

    results = {}

    for store in urls:
        html = fetch(urls[store])
        products = parsers[store](html, query.lower())

        print(f"\n--- {store} ---")
        if products:
            for p in products[:5]:  # show top 5
                print(f"R{p[0]:.2f} -> {p[1]}")
            cheapest = min(products, key=lambda x: x[0])
            results[store] = cheapest
        else:
            print("No matched products.")

    # Overall best:
    valid = [(s, r) for s, r in results.items()]
    if valid:
        best = min(valid, key=lambda x: x[1][0])
        print("\n=== CHEAPEST OVERALL ===")
        print(f"{best[0]}: R{best[1][0]:.2f} -> {best[1][1]}")
    else:
        print("\nNo products found anywhere.")

# ---------------------------------
# RUN
# ---------------------------------
query = input("Enter product: ")
scrape(query)
