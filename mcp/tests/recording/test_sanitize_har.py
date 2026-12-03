import json
import re
import sys

import pytest
from bs4 import BeautifulSoup

import fake_sigaa as real
from pseudonyms import Pseudonyms
from sanitize_har import Findings, LeakError, Replacer, abbreviate, check_no_leaks, main, sanitize


@pytest.fixture
def map_path(tmp_path):
    return tmp_path / "private" / "map.json"


@pytest.fixture
def out(tmp_path, map_path):
    out_dir = tmp_path / "fixtures"
    sanitize(real.fake_har(), out_dir, fakes=Pseudonyms(map_path))
    return out_dir


def read_all(out_dir):
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(out_dir.iterdir())}


def soup(out_dir, name):
    return BeautifulSoup((out_dir / name).read_text(encoding="utf-8"), "html.parser")


def grade_rows(out_dir):
    table = soup(out_dir, "01-ava-index.html").find("table", class_="tabelaRelatorio")
    return [[td.get_text(strip=True) for td in tr.find_all("td")] for tr in table.find("tbody").find_all("tr")]


def test_writes_only_sigaa_html_pages_and_a_manifest(out):
    assert sorted(p.name for p in out.iterdir()) == ["00-logon.html", "01-ava-index.html", "manifest.json"]


def test_output_has_no_password_cookies_or_tokens(out):
    for name, text in read_all(out).items():
        for secret in real.SECRETS:
            assert secret not in text, f"{secret} leaked in {name}"
        assert "jsessionid" not in text.lower()


def test_output_has_no_personal_data(out):
    for name, text in read_all(out).items():
        folded = text.casefold()
        for value in real.REAL_VALUES + [real.USER_ID, real.IRA]:
            assert value.casefold() not in folded, f"{value} leaked in {name}"
        for token in real.REAL_TOKENS:
            assert not re.search(rf"\b{token}\b", text, re.I), f"{token} leaked in {name}"


def test_grades_are_replaced(out):
    student, classmate = grade_rows(out)
    assert student[2:4] != real.GRADES
    assert classmate[2:4] != real.CLASSMATE_GRADES
    for grade in student[2:4] + classmate[2:4]:
        assert re.fullmatch(r"\d{1,2},\d", grade)


def test_page_structure_is_kept(out):
    student, classmate = grade_rows(out)
    assert len(student) == len(classmate) == 9
    assert student[7] == "4" and student[8] == "--"
    portal = soup(out, "00-logon.html")
    assert portal.find("p", class_="periodo-atual").strong.get_text() == "2026.2"
    assert "frontEndIdTurma':'13472A842F5C7114'" in str(portal)


def test_same_real_name_becomes_the_same_fake_name_everywhere(out):
    portal, turma = soup(out, "00-logon.html"), soup(out, "01-ava-index.html")
    fake_full = portal.find("potiguan-help")["nome"]
    assert portal.find("p", class_="info-docente").get_text(strip=True) == fake_full
    assert grade_rows(out)[0][1] == fake_full
    assert turma.find("p").get_text(strip=True) == fake_full
    assert portal.find("p", class_="usuario").span.get_text(strip=True) == abbreviate(fake_full)
    assert grade_rows(out)[0][0] == portal.find(string=re.compile(r"2099\d{7}")).strip()


def test_first_names_in_free_text_follow_the_same_mapping(out, map_path):
    tokens = json.loads(map_path.read_text(encoding="utf-8"))["name_token"]
    news = soup(out, "01-ava-index.html").find("div", class_="noticia").p.get_text()
    assert tokens["THIAGO"].title() in news
    assert tokens["EDUARDA"].title() in news


def test_same_real_name_becomes_the_same_fake_name_across_runs(tmp_path, map_path):
    sanitize(real.fake_har(), tmp_path / "a", fakes=Pseudonyms(map_path))
    sanitize(real.fake_har(), tmp_path / "b", fakes=Pseudonyms(map_path))
    assert read_all(tmp_path / "a") == read_all(tmp_path / "b")


def test_different_real_names_get_different_fake_names(out):
    tokens = [t for t in json.loads((out.parent / "private" / "map.json").read_text(encoding="utf-8"))["name_token"].values()]
    assert len(tokens) == len(set(tokens))


def test_manifest_keeps_requests_without_secrets(out):
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    logon = dict(manifest[0]["params"])
    assert manifest[0]["method"] == "POST" and manifest[0]["url"].endswith("/sigaa/logon.do")
    assert logon["user.senha"] == "REDACTED"
    assert logon["user.login"].startswith("usuario.")
    assert dict(manifest[1]["params"])["javax.faces.ViewState"] == "j_id2"


def test_photo_url_token_is_removed(out):
    img = soup(out, "00-logon.html").find("img")
    assert img["src"] == "https://arquivos.info.ufrn.br/get?k=REDACTED"


def test_extra_names_cover_places_the_script_cannot_detect(tmp_path):
    har = real.fake_har()
    entry = har["log"]["entries"][2]["response"]["content"]
    entry["text"] = entry["text"].replace("</body>", "<div>LUCIANA PEREIRA GOUVEIA</div></body>")
    sanitize(har, tmp_path / "out", fakes=Pseudonyms(), extra_names=["Luciana Pereira Gouveia"])
    assert "GOUVEIA" not in (tmp_path / "out" / "01-ava-index.html").read_text(encoding="utf-8")


def test_cli_writes_pages_and_keeps_the_map_private(tmp_path, map_path, capsys):
    har_file = tmp_path / "recording.har"
    har_file.write_text(json.dumps(real.fake_har()))
    assert main([str(har_file), "--out", str(tmp_path / "out"), "--map", str(map_path)]) == 0
    assert "2 pages written" in capsys.readouterr().out
    if sys.platform != "win32":  # Windows has no owner-only file mode
        assert map_path.stat().st_mode & 0o777 == 0o600


def test_enrollment_certificate_loses_teachers_and_verification_code(tmp_path):
    sanitize(real.certificate_har(), tmp_path / "out", fakes=Pseudonyms())
    page = (tmp_path / "out" / "01-portais-discente-discente.html").read_text(encoding="utf-8")

    for token in real.CERTIFICATE_TEACHER.split():
        assert token not in page
    assert real.CERTIFICATE_CODE not in page
    teacher = BeautifulSoup(page, "html.parser").find("span", class_="docente").get_text()
    assert len(teacher.split()) == 3


def test_student_id_in_the_portal_menu_is_replaced_in_pages_and_requests(tmp_path):
    sanitize(real.certificate_har(), tmp_path / "out", fakes=Pseudonyms())
    portal = soup(tmp_path / "out", "00-portais-discente-discente.html")
    manifest = json.loads((tmp_path / "out" / "manifest.json").read_text(encoding="utf-8"))

    fake_id = portal.find("form", id="menu:form_menu_discente").find("input", attrs={"name": "id"})["value"]
    assert fake_id != real.STUDENT_ID and fake_id.isdigit()
    assert ["id", fake_id] in manifest[1]["params"]


def test_leak_check_catches_a_short_student_id():
    replace = Replacer(Findings(ids={"4815"}), Pseudonyms())

    with pytest.raises(LeakError):
        check_no_leaks({"page.html": '<input name="id" value="4815"/>'}, replace, [])
    check_no_leaks({"page.html": "<p>Protocolo 948150</p>"}, replace, [])
