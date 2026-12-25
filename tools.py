import ast
import ipaddress
import operator
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup


def search_web(query):
    """Return short search results with source links."""
    from ddgs import DDGS

    results = DDGS().text(query, max_results=5, safesearch="on")
    return [
        f"{item.get('title', '')}\n{item.get('body', '')}\n{item.get('href', '')}"
        for item in results
    ]


def search_wikipedia(query):
    params = {
        "action": "query", "list": "search", "srsearch": query,
        "srlimit": 4, "format": "json",
    }
    response = requests.get(
        "https://en.wikipedia.org/w/api.php", params=params,
        headers={"User-Agent": "GAIAStudentProject/1.0"}, timeout=25,
    )
    response.raise_for_status()
    results = []
    for item in response.json().get("query", {}).get("search", []):
        snippet = BeautifulSoup(item["snippet"], "html.parser").get_text(" ")
        results.append(f"{item['title']}: {snippet}\nhttps://en.wikipedia.org/?curid={item['pageid']}")
    return results


def find_wikipedia_article(query):
    """Find a real article when the model supplies search terms as a title."""
    params = {
        "action": "query", "list": "search", "srsearch": query,
        "srlimit": 3, "format": "json",
    }
    response = requests.get(
        "https://en.wikipedia.org/w/api.php", params=params,
        headers={"User-Agent": "GAIAStudentProject/1.0"}, timeout=25,
    )
    response.raise_for_status()
    results = response.json().get("query", {}).get("search", [])
    if not results:
        return "Page not found."
    title = results[0]["title"]
    article = read_wikipedia(title)
    return f"Wikipedia search result: {title}\n{article}" if article != "Page not found." else article


def calculate(expression):
    """Evaluate basic arithmetic only. Never execute Python from a question."""
    operations = {
        ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    }
    if len(expression) > 200:
        raise ValueError("Expression is too long")

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = node.value
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
        elif isinstance(node, ast.BinOp) and type(node.op) in operations:
            value = operations[type(node.op)](evaluate(node.left), evaluate(node.right))
        else:
            raise ValueError("Only basic arithmetic is supported")
        if not abs(value) <= 10 ** 15:
            raise ValueError("Number is too large")
        return value

    return str(evaluate(ast.parse(expression, mode="eval").body))


def read_wikipedia(title):
    url = "https://en.wikipedia.org/w/api.php"

    params = {
        "action": "query",
        "prop": "extracts",
        "titles": title,
        "redirects": 1,
        "explaintext": 1,
        "format": "json",
        "formatversion": 2
    }

    response = requests.get(
        url,
        params=params,
        headers={"User-Agent": "GAIAStudentProject/1.0"},
        timeout=30
    )

    response.raise_for_status()

    pages = response.json().get("query", {}).get("pages", [])

    if not pages:
        return "Page not found."

    return pages[0].get("extract", "Page not found.")[:18000]


def read_web_page(url):
    from ddgs import DDGS

    if not is_public_https_url(url):
        raise ValueError("Use a public HTTPS page URL")
    result = DDGS().extract(url, fmt="text_plain")
    content = result.get("content", "")
    return content[:4000] if isinstance(content, str) else ""


def is_public_https_url(url):
    """Accept HTTPS links with a public-looking host, without credentials."""
    try:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").lower()
        if (parsed.scheme != "https" or not host or parsed.username or parsed.password
                or host == "localhost" or host.endswith((".local", ".localhost"))):
            return False
        try:
            return ipaddress.ip_address(host).is_global
        except ValueError:
            return "." in host
    except ValueError:
        return False


def result_urls(results):
    """Get the URL line from each formatted web search result."""
    urls = set()
    for result in results:
        lines = result.splitlines()
        if lines and is_public_https_url(lines[-1].strip()):
            urls.add(lines[-1].strip())
    return urls
