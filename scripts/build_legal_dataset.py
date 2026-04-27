import json
import re
import urllib.request
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "laws.json"

IPC_URL = "https://www.indiacode.nic.in/handle/123456789/12850?locale=en"
CONSTITUTION_INDEX_URL = "https://www.constitutionofindia.net/read/"


def fetch_text(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8", errors="ignore")


def clean_html_text(value):
    value = re.sub(r"<[^>]+>", "", value)
    value = value.replace("&nbsp;", " ")
    value = value.replace("&amp;", "&")
    value = value.replace("&#8217;", "'")
    value = value.replace("&#8220;", '"').replace("&#8221;", '"')
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def parse_ipc_sections(html):
    pattern = re.compile(
        r'href=(?P<href>/show-data\?[^ >]+sectionno=(?P<sectionno>[^& >]+)[^ >]*)>'
        r'<span[^>]*>\s*Section\s+(?P<sectionlabel>[^<]+)</span>&nbsp;(?P<title>.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )
    results = []
    seen = set()

    for match in pattern.finditer(html):
        section_label = clean_html_text(match.group("sectionlabel")).rstrip(".")
        section = f"Section {section_label}"
        if section in seen:
            continue
        seen.add(section)

        title = clean_html_text(match.group("title")).rstrip(".")
        href = match.group("href")
        if href.startswith("/"):
            href = f"https://www.indiacode.nic.in{href}"

        results.append(
            {
                "code": "IPC",
                "section": section,
                "title": title,
                "description": title,
                "purpose": "Imported from India Code section index for search coverage.",
                "context": "Use the linked official source text for exact wording and current legal status.",
                "penalty": "Penalty varies by section. Refer to the official section text.",
                "keywords": f"ipc {section.lower()} {title.lower()}",
                "source_url": href,
                "source_name": "India Code",
            }
        )

    return results


def parse_constitution_articles(html):
    pattern = re.compile(
        r'<a href="(?P<href>https://www\.constitutionofindia\.net/articles/[^"]+)"[^>]*>'
        r'(?P<label>Article\s+[^:]+):\s*(?P<title>.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )
    results = []
    seen = set()

    for match in pattern.finditer(html):
        label = clean_html_text(match.group("label"))
        if label in seen:
            continue
        seen.add(label)

        title = clean_html_text(match.group("title"))
        results.append(
            {
                "code": "Constitution of India",
                "section": label,
                "title": title,
                "description": title,
                "purpose": "Imported from a Constitution article index for search coverage.",
                "context": "Use the linked article page and the official Legislative Department edition for authoritative text.",
                "penalty": "Most constitutional articles are not penalty provisions; they define powers, rights, procedures, or structure.",
                "keywords": f"constitution {label.lower()} {title.lower()}",
                "source_url": match.group("href"),
                "source_name": "Constitution of India",
            }
        )

    return results


def parse_constitution_part_links(html):
    pattern = re.compile(
        r'https://www\.constitutionofindia\.net/parts/[^"]+/',
        re.IGNORECASE,
    )
    links = []
    seen = set()
    for match in pattern.finditer(html):
        href = match.group(0)
        if href in seen:
            continue
        seen.add(href)
        links.append(href)
    return links


def build_dataset():
    ipc_html = fetch_text(IPC_URL)
    constitution_html = fetch_text(CONSTITUTION_INDEX_URL)

    ipc_entries = parse_ipc_sections(ipc_html)
    constitution_entries = parse_constitution_articles(constitution_html)

    for part_url in parse_constitution_part_links(constitution_html):
        part_html = fetch_text(part_url)
        constitution_entries.extend(parse_constitution_articles(part_html))

    deduped_constitution = []
    seen_constitution = set()
    for entry in constitution_entries:
        key = (entry["code"], entry["section"])
        if key in seen_constitution:
            continue
        seen_constitution.add(key)
        deduped_constitution.append(entry)
    constitution_entries = deduped_constitution

    extras = [
        {
            "code": "CrPC",
            "section": "Section 41A",
            "title": "Notice of appearance before police officer",
            "description": "Allows police to issue a notice to appear instead of making immediate arrest in suitable cases.",
            "purpose": "Supports procedural fairness and reduces unnecessary arrests.",
            "context": "Important when users search for arrest-related procedural safeguards.",
            "penalty": "Not itself a punishment provision. Consequences depend on later process and facts.",
            "keywords": "crpc 41a arrest notice appearance police safeguard",
            "source_url": "",
            "source_name": "",
        },
        {
            "code": "BNS",
            "section": "Section 318",
            "title": "Cheating",
            "description": "Covers cheating-related conduct under the Bharatiya Nyaya Sanhita framework.",
            "purpose": "Maps common user searches for cheating under the new criminal code.",
            "context": "Useful when users search by BNS instead of IPC terminology.",
            "penalty": "Verify the current official text before relying on a specific punishment range.",
            "keywords": "bns 318 cheating fraud deception",
            "source_url": "https://cytrain.ncrb.gov.in/staticpage/web_pages/SectionTableBNS.html",
            "source_name": "NCRB",
        },
    ]

    dataset = ipc_entries + constitution_entries + extras
    DATA_FILE.write_text(json.dumps(dataset, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(ipc_entries), len(constitution_entries), len(dataset)


if __name__ == "__main__":
    ipc_count, constitution_count, total = build_dataset()
    print(f"IPC entries: {ipc_count}")
    print(f"Constitution entries: {constitution_count}")
    print(f"Total entries: {total}")
