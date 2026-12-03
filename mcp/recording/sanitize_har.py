"""Turns a SIGAA HAR recording into HTML pages that are safe to publish as fixtures.

Usage:
    uv run python recording/sanitize_har.py recording.har --out tests/fixtures/sigaa/portal

Only SIGAA's HTML pages are written, plus a manifest.json describing the
requests that produced them. Passwords, cookies and tokens never reach the
output. Names, logins, e-mails, matrículas, grades and índices are replaced by
fake values, consistently across pages and across runs.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import parse_qsl, quote, unquote_plus, urlencode, urlsplit, urlunsplit

from bs4 import BeautifulSoup, NavigableString, Tag
from bs4.element import Comment, Doctype, Script, Stylesheet

from pseudonyms import Pseudonyms

DEFAULT_HOST = "sigaa.ufrn.br"
DEFAULT_MAP = Path.home() / ".consigaa" / "anon-map.json"

CONNECTORS = {"DE", "DA", "DO", "DAS", "DOS", "E", "DI", "DU", "VAN", "VON"}
SECRET_PARAM = re.compile(r"senha|pass|pwd|secret|token|jsessionid|^k$|^key$|ticket|hash|^lt$|^execution$", re.I)
LOGIN_PARAM = re.compile(r"login|usuario|username|^user$", re.I)
EMAIL = re.compile(r"(?<![\w.+-])([\w.+-]+)@([\w-]+(?:\.[\w-]+)*)(\.\.\.)?", re.UNICODE)
MATRICULA = re.compile(r"(?<!\d)(?:19|20)\d{9}(?!\d)")
LOGIN_TEXT = re.compile(r"^[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+$")
NUMBER = re.compile(r"^\d{1,4}(?:[.,]\d{1,4})?$")
JSESSIONID = re.compile(r";jsessionid=[^?#\"'\s]*", re.I)

NAME_LABELS = {
    "enviada por:", "cadastrado por:", "orientador acadêmico:", "orientador:",
    "docente:", "docentes:", "professor:", "professor(a):", "autor:", "nome:",
    "discente:", "aluno:", "aluno(a):",
}
MATRICULA_LABELS = {"matrícula:"}
CODE_LABELS = ("código de verificação",)
INDICE_LABELS = {"mc:", "ira:", "mcn:", "iech:", "iepl:", "iea:", "iean:", "ispl:", "iechp:"}
NAME_HEADERS = {"nome", "discente", "aluno", "aluno(a)"}
MATRICULA_HEADERS = {"matrícula"}
GRADE_HEADER = re.compile(
    r"^(unid\.?\s*\d+|\d+ª?\s*unid.*|reposição|resultado|média.*|nota.*|n\d+|recupera.*)$", re.I
)
STUDENT_MENU_FORM = "menu:form_menu_discente"
ID_ATTRS = {"idusuario", "identrada", "idpessoa", "iddiscente", "cpf"}
NAME_ATTRS = {"nome"}
LOGIN_ATTRS = {"login"}
URL_ATTRS = {"href", "src", "action", "data-src"}


class LeakError(Exception):
    """A real value is still present in the output."""


@dataclass
class Page:
    index: int
    method: str
    url: str
    params: list[tuple[str, str]]
    soup: BeautifulSoup
    grade_nodes: list[NavigableString] = field(default_factory=list)
    indice_nodes: list[NavigableString] = field(default_factory=list)
    code_nodes: list[NavigableString] = field(default_factory=list)
    id_attrs: list[tuple[Tag, str]] = field(default_factory=list)


@dataclass
class Findings:
    names: set[str] = field(default_factory=set)
    logins: set[str] = field(default_factory=set)
    emails: set[str] = field(default_factory=set)
    matriculas: set[str] = field(default_factory=set)
    ids: set[str] = field(default_factory=set)


def norm(text: str) -> str:
    return " ".join(text.split()).casefold()


def looks_like_name(text: str) -> bool:
    text = " ".join(text.split())
    tokens = text.split()
    if not 2 <= len(tokens) <= 10 or text != text.upper():
        return False
    if not all(re.fullmatch(r"[A-ZÀ-Ý][A-ZÀ-Ý'’.-]*", t) for t in tokens):
        return False
    return any(t not in CONNECTORS and len(t) > 2 for t in tokens)


def is_initial(token: str) -> bool:
    return bool(re.fullmatch(r"\w\.", token))


def abbreviate(name: str) -> str:
    """SIGAA's short form: 'ANA MARIA SOUZA LIMA DE MELO' -> 'ANA MARIA S. L. DE MELO'."""
    tokens = name.split()
    if len(tokens) <= 3:
        return name
    middle = [t if t in CONNECTORS else f"{t[0]}." for t in tokens[2:-1]]
    return " ".join(tokens[:2] + middle + tokens[-1:])


def match_case(model: str, fake: str) -> str:
    if model.isupper():
        return fake.upper()
    if model.islower():
        return fake.lower()
    if model[:1].isupper():
        return fake.title()
    return fake


def text_nodes(soup: BeautifulSoup, include_code: bool = False):
    for node in soup.descendants:
        if not isinstance(node, NavigableString) or isinstance(node, Doctype):
            continue
        if not include_code and isinstance(node, (Script, Stylesheet, Comment)):
            continue
        yield node


def scrub_url(url: str) -> str:
    url = JSESSIONID.sub("", url)
    try:
        parts = urlsplit(url)
    except ValueError:
        return url
    if not parts.query:
        return url
    query = [(k, "REDACTED" if SECRET_PARAM.search(k) else v) for k, v in parse_qsl(parts.query, keep_blank_values=True)]
    return urlunsplit(parts._replace(query=urlencode(query, safe="/:")))


# --- Reading the HAR -------------------------------------------------------


def response_text(content: dict) -> str:
    text = content.get("text") or ""
    if content.get("encoding") == "base64":
        raw = base64.b64decode(text)
        charset = re.search(r"charset=([\w-]+)", content.get("mimeType", ""))
        try:
            return raw.decode(charset.group(1) if charset else "utf-8")
        except (UnicodeDecodeError, LookupError):
            return raw.decode("iso-8859-1")
    return text


def post_params(request: dict) -> list[tuple[str, str]]:
    post = request.get("postData") or {}
    if post.get("params"):
        return [(unquote_plus(p["name"]), unquote_plus(p.get("value", ""))) for p in post["params"]]
    if "urlencoded" in post.get("mimeType", ""):
        return parse_qsl(post.get("text", ""), keep_blank_values=True)
    return []


def read_pages(har: dict, host: str) -> list[Page]:
    pages = []
    for index, entry in enumerate(har["log"]["entries"]):
        request, response = entry["request"], entry["response"]
        parts = urlsplit(request["url"])
        content = response.get("content", {})
        if parts.hostname != host or response.get("status") != 200:
            continue
        if "html" not in content.get("mimeType", "") or not parts.path.endswith((".jsf", ".do")):
            continue
        soup = BeautifulSoup(response_text(content), "html.parser")
        pages.append(Page(index, request["method"], request["url"], post_params(request), soup))
    return pages


# --- Finding personal data ---------------------------------------------------


def find_personal_data(pages: list[Page], extra_names: list[str]) -> Findings:
    found = Findings(names={" ".join(n.upper().split()) for n in extra_names})
    for page in pages:
        find_in_text(page, found)
        find_in_tables(page, found)
        find_in_tags(page, found)
        for name, value in page.params:
            if LOGIN_PARAM.search(name) and not SECRET_PARAM.search(name) and value:
                found.logins.add(value)
    return found


def find_in_text(page: Page, found: Findings) -> None:
    nodes = [n for n in text_nodes(page.soup) if n.strip()]
    for current, following in zip(nodes, nodes[1:]):
        label, value = norm(current), " ".join(following.split())
        if label in NAME_LABELS and looks_like_name(value):
            found.names.add(value)
        elif label in MATRICULA_LABELS and MATRICULA.fullmatch(value):
            found.matriculas.add(value)
        elif label in INDICE_LABELS and NUMBER.match(value):
            page.indice_nodes.append(following)
        elif label.endswith(CODE_LABELS) and value:
            page.code_nodes.append(following)
    for node in text_nodes(page.soup, include_code=True):
        find_patterns(str(node), found)


def find_patterns(text: str, found: Findings) -> None:
    for match in EMAIL.finditer(text):
        found.emails.add(match.group(0))
    found.matriculas.update(MATRICULA.findall(text))


def header_columns(row: Tag) -> list[Tag]:
    columns = []
    for cell in row.find_all(["th", "td"], recursive=False):
        columns.extend([cell] * int(cell.get("colspan", 1) or 1))
    return columns


def find_in_tables(page: Page, found: Findings) -> None:
    for table in page.soup.find_all("table"):
        rows = table.find_all("tr")
        header = next((r for r in rows if r.find("th", recursive=False)), None)
        if not header:
            continue
        kinds = []
        for th in header_columns(header):
            label = norm(th.get_text())
            if label in NAME_HEADERS:
                kinds.append("name")
            elif label in MATRICULA_HEADERS:
                kinds.append("matricula")
            elif GRADE_HEADER.match(label) or str(th.get("id", "")).startswith("aval"):
                kinds.append("grade")
            else:
                kinds.append(None)
        if not any(kinds):
            continue
        for row in rows:
            if row is header or row.find("th", recursive=False):
                continue
            for kind, cell in zip(kinds, header_columns(row)):
                value = " ".join(cell.get_text().split())
                if kind == "name" and looks_like_name(value):
                    found.names.add(value)
                elif kind == "matricula" and MATRICULA.fullmatch(value):
                    found.matriculas.add(value)
                elif kind == "grade":
                    page.grade_nodes.extend(n for n in text_nodes(cell) if NUMBER.match(n.strip()))


def find_in_tags(page: Page, found: Findings) -> None:
    for tag in page.soup.find_all(True):
        for attr, value in tag.attrs.items():
            if not isinstance(value, str):
                continue
            if attr in ID_ATTRS and value.strip():
                page.id_attrs.append((tag, attr))
            elif attr in NAME_ATTRS and looks_like_name(value):
                found.names.add(" ".join(value.split()))
            elif attr in LOGIN_ATTRS and value.strip():
                found.logins.add(value.strip())
            find_patterns(value, found)
        if tag.name == "input" and tag.get("name") == "id" and tag.find_parent("form", id=STUDENT_MENU_FORM):
            # The portal menu carries the Student's internal SIGAA id, and posts it back.
            if tag.get("value", "").strip():
                found.ids.add(tag["value"].strip())
        if tag.name in {"acronym", "abbr"} and LOGIN_TEXT.match(tag.get_text().strip()):
            found.logins.add(tag.get_text().strip())
            if looks_like_name(tag.get("title", "")):
                found.names.add(" ".join(tag["title"].split()))
        if {"nome-orientador", "docente"} & set(tag.get("class", [])) or (tag.name == "span" and tag.find_parent("p", class_="usuario")):
            value = " ".join(tag.get_text().split())
            if looks_like_name(value):
                found.names.add(value)


# --- Replacing it --------------------------------------------------------------


class Replacer:
    """Swaps every real value for its fake in a single regex pass."""

    def __init__(self, found: Findings, fakes: Pseudonyms):
        self.fakes = fakes
        self.table: dict[str, str] = {}
        tokens = {t for n in found.names for t in n.split() if t not in CONNECTORS and not is_initial(t) and len(t) > 2}
        fakes.avoid = tokens
        for name in sorted(found.names, key=lambda n: -len(n)):
            if is_abbreviated(name):
                continue
            fake = self.fake_name(name)
            self.table[name.casefold()] = fake
            self.table.setdefault(abbreviate(name).casefold(), abbreviate(fake))
        for name in found.names:
            self.table.setdefault(name.casefold(), self.fake_name(name))
        for login in found.logins:
            self.table[login.casefold()] = fakes.get("login", login.casefold())
        for email in found.emails:
            self.table[email.casefold()] = self.fake_email(email)
        for matricula in found.matriculas:
            self.table[matricula] = fakes.get("matricula", matricula)
        for student_id in found.ids:
            self.table[student_id] = fakes.get("id", student_id)
        for token in tokens:
            self.table.setdefault(token.casefold(), fakes.get("name_token", token))
        keys = sorted(self.table, key=len, reverse=True)
        self.pattern = re.compile(r"(?<![\w@.])(?:" + "|".join(map(re.escape, keys)) + r")(?![\w@])", re.I) if keys else None
        self.secrets = {k for k in self.table if len(k) >= 5 and k not in {t.casefold() for t in tokens}}
        # Ids and matrículas are checked whatever their length, as whole numbers only.
        self.numbers = found.ids | found.matriculas

    def fake_name(self, name: str) -> str:
        return " ".join(
            t if t in CONNECTORS or is_initial(t) else self.fakes.get("name_token", t) for t in name.split()
        )

    def fake_email(self, email: str) -> str:
        match = EMAIL.fullmatch(email)
        local = self.fakes.get("email_local", match.group(1).casefold())
        return f"{local}@example..." if match.group(3) else f"{local}@example.com"

    def __call__(self, text: str) -> str:
        if not self.pattern or not text:
            return text
        return self.pattern.sub(lambda m: match_case(m.group(0), self.table[m.group(0).casefold()]), text)


def is_abbreviated(name: str) -> bool:
    return any(is_initial(t) for t in name.split())


def replace_node(node: NavigableString, new: str) -> None:
    if new != str(node):
        node.replace_with(type(node)(new))


def anonymize(page: Page, replace: Replacer, fakes: Pseudonyms) -> None:
    for kind, nodes in (("grade", page.grade_nodes), ("indice", page.indice_nodes), ("code", page.code_nodes)):
        for node in nodes:
            value = node.strip()
            replace_node(node, str(node).replace(value, fakes.get(kind, value)))
    for tag, attr in page.id_attrs:
        tag[attr] = fakes.get("id", tag[attr])
    for node in list(text_nodes(page.soup, include_code=True)):
        replace_node(node, replace(JSESSIONID.sub("", str(node))))
    for tag in page.soup.find_all(True):
        for attr, value in list(tag.attrs.items()):
            if not isinstance(value, str):
                continue
            value = scrub_url(value) if attr in URL_ATTRS else JSESSIONID.sub("", value)
            tag[attr] = replace(value)


def manifest_entry(page: Page, filename: str, replace: Replacer, fakes: Pseudonyms) -> dict:
    params = []
    for name, value in page.params:
        if SECRET_PARAM.search(name):
            value = "REDACTED"
        elif LOGIN_PARAM.search(name) and value:
            value = fakes.get("login", value.casefold())
        params.append([name, replace(value)])
    title = page.soup.title.get_text(" ", strip=True) if page.soup.title else ""
    return {"file": filename, "method": page.method, "url": replace(scrub_url(page.url)), "params": params, "title": title}


def slug(url: str) -> str:
    path = urlsplit(url).path.rsplit(".", 1)[0]
    return "-".join(p for p in path.split("/")[-3:] if p and p != "sigaa") or "page"


def check_no_leaks(outputs: dict[str, str], replace: Replacer, secrets: list[str]) -> None:
    leaks = []
    for filename, text in outputs.items():
        folded = text.casefold()
        leaks += [(filename, value) for value in replace.secrets if value in folded]
        leaks += [(filename, value) for value in replace.numbers if re.search(rf"(?<!\d){re.escape(value)}(?!\d)", text)]
        leaks += [(filename, "a secret value") for value in secrets if value and value in text]
    if leaks:
        lines = "\n".join(f"  {f}: {v}" for f, v in leaks)
        raise LeakError(f"Real data is still present, nothing was written:\n{lines}")


def sanitize(
    har: dict,
    out_dir: Path,
    *,
    host: str = DEFAULT_HOST,
    fakes: Pseudonyms | None = None,
    extra_names: list[str] = (),
) -> list[dict]:
    fakes = fakes or Pseudonyms()
    pages = read_pages(har, host)
    found = find_personal_data(pages, list(extra_names))
    replace = Replacer(found, fakes)
    secrets = collect_secrets(har)

    outputs, manifest = {}, []
    for number, page in enumerate(pages):
        anonymize(page, replace, fakes)
        filename = f"{number:02d}-{slug(page.url)}.html"
        outputs[filename] = str(page.soup)
        manifest.append(manifest_entry(page, filename, replace, fakes))
    outputs["manifest.json"] = json.dumps(manifest, ensure_ascii=False, indent=2)

    check_no_leaks(outputs, replace, secrets)
    out_dir.mkdir(parents=True, exist_ok=True)
    for filename, text in outputs.items():
        (out_dir / filename).write_text(text, encoding="utf-8")
    fakes.save()
    return manifest


def collect_secrets(har: dict) -> list[str]:
    """Cookie values, auth headers and password-like params found anywhere in the HAR."""
    secrets = set()
    for entry in har["log"]["entries"]:
        for message in (entry["request"], entry["response"]):
            secrets.update(c.get("value", "") for c in message.get("cookies", []))
            for header in message.get("headers", []):
                name, value = header["name"].lower(), header["value"]
                if name == "cookie":
                    secrets.update(pair.partition("=")[2].strip() for pair in value.split(";"))
                elif name == "set-cookie":
                    secrets.update(line.split(";")[0].partition("=")[2].strip() for line in value.splitlines())
                elif name == "authorization":
                    secrets.add(value.split(" ")[-1])
        for name, value in post_params(entry["request"]):
            if SECRET_PARAM.search(name):
                secrets.update({value, quote(value)})
    return sorted(s for s in secrets if len(s) >= 4)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("har", type=Path, help="HAR file exported from the browser")
    parser.add_argument("--out", type=Path, required=True, help="folder for the fixture pages")
    parser.add_argument("--host", default=DEFAULT_HOST, help=f"SIGAA host (default: {DEFAULT_HOST})")
    parser.add_argument("--map", type=Path, default=DEFAULT_MAP, help=f"real-to-fake map, kept private (default: {DEFAULT_MAP})")
    parser.add_argument("--name", action="append", default=[], help="a real name to replace that the script may miss; repeatable")
    args = parser.parse_args(argv)

    har = json.loads(args.har.read_text(encoding="utf-8"))
    try:
        manifest = sanitize(har, args.out, host=args.host, fakes=Pseudonyms(args.map), extra_names=args.name)
    except LeakError as error:
        print(error, file=sys.stderr)
        return 1
    print(f"{len(manifest)} pages written to {args.out}. Open them and check before committing.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
