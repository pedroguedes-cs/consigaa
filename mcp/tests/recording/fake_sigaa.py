"""A small HAR shaped like a real SIGAA recording, filled with invented people.

The markup copies the structures seen in real SIGAA pages (student portal,
Class page and the grades page), so the sanitizer is tested against the
places where personal data actually shows up.
"""

PASSWORD = "SenhaSecreta#2024"
SESSION_COOKIE = "A1B2C3D4E5F6A7B8C9D0E1F2A3B4C5D6"
ANALYTICS_COOKIE = "GA1.1.987654321.1700000000"
PHOTO_KEY = "fotoChaveSecretaXYZ123"

STUDENT = "MARIA EDUARDA SOARES LIMA DE OLIVEIRA"
STUDENT_SHORT = "MARIA EDUARDA S. L. DE OLIVEIRA"
STUDENT_LOGIN = "maria.oliveira.7"
STUDENT_EMAIL = "maria.eduarda.oliveira@example.com"
MATRICULA = "20231234567"
USER_ID = "918273"
STUDENT_ID = "4815162"
ADVISOR = "JOSE RICARDO NUNES BRAGANCA"
ADVISOR_EMAIL = "jricardo@example.com"
FORUM_AUTHOR = "HELIO AUGUSTO PRATES"
FORUM_LOGIN = "helio.prates"
CLASSMATE = "THIAGO HENRIQUE VALADARES"
CLASSMATE_MATRICULA = "20229876543"
DOCENTE = "ROBERTO CARLOS FAGUNDES"
GRADES = ["6,7", "4,3"]
CLASSMATE_GRADES = ["9,2", "8,8"]
IRA = "7.4321"

REAL_VALUES = [
    STUDENT_ID, STUDENT, STUDENT_SHORT, STUDENT_LOGIN, STUDENT_EMAIL, MATRICULA, ADVISOR, ADVISOR_EMAIL,
    FORUM_AUTHOR, FORUM_LOGIN, CLASSMATE, CLASSMATE_MATRICULA, DOCENTE,
]
REAL_TOKENS = ["EDUARDA", "SOARES", "OLIVEIRA", "RICARDO", "BRAGANCA", "HELIO", "PRATES", "THIAGO", "VALADARES", "FAGUNDES"]
SECRETS = [PASSWORD, SESSION_COOKIE, ANALYTICS_COOKIE, PHOTO_KEY]

PORTAL = f"""<!DOCTYPE html>
<html><head><title>SIGAA - Sistema Integrado de Gest&#227;o de Atividades Acad&#234;micas</title></head>
<body>
<potiguan-help idusuario="{USER_ID}" login="{STUDENT_LOGIN}" email="{STUDENT_EMAIL}" nome="{STUDENT}" unidade="CENTRO DE CI&#202;NCIAS EXATAS E DA TERRA"></potiguan-help>
<div id="info-usuario">
  <p class="periodo-atual"> Semestre atual: <strong>2026.2</strong> </p>
  <p class="usuario"> <span title="{STUDENT_SHORT}"> {STUDENT_SHORT} </span> </p>
</div>
<div id="perfil-docente">
  <div class="foto"><img src="https://arquivos.info.ufrn.br/get?k={PHOTO_KEY}" /></div>
  <p class="info-docente"><small><b>{STUDENT}</b></small></p>
  <div id="agenda-docente">
    <h4> Dados Institucionais </h4>
    <table>
      <tr><td> Matr&#237;cula: </td><td> {MATRICULA} </td></tr>
      <tr><td> E-Mail: </td><td> maria.eduarda.oliveira@example... </td></tr>
      <tr><td> Orientador Acad&#234;mico: </td><td><span class="nome-orientador"> {ADVISOR} </span>
        <div class="popUp" id="tooltip"><strong>{ADVISOR_EMAIL}</strong></div></td></tr>
    </table>
    <table>
      <tr><td><acronym title="&#205;ndice de Rendimento Acad&#234;mico">IRA:</acronym></td>
          <td align="right"><div style="margin-right:15px;">{IRA}</div></td></tr>
    </table>
  </div>
</div>
<table class="listagem">
  <tr><th>T&#237;tulo</th><th>Autor</th><th>Respostas</th></tr>
  <tr><td><a href="/sigaa/verForum.jsf;jsessionid={SESSION_COOKIE}">Grupos de estudo</a></td>
      <td><acronym title="{FORUM_AUTHOR}"> {FORUM_LOGIN} </acronym></td><td>2</td></tr>
</table>
<form id="menu:form_menu_discente" action="/sigaa/portais/discente/discente.jsf" method="post">
  <input type="hidden" name="menu:form_menu_discente" value="menu:form_menu_discente" />
  <input type="hidden" name="id" value="{STUDENT_ID}" />
  <input type="hidden" name="jscook_action" />
</form>
<form id="form_acessarTurmaVirtual" action="/sigaa/portais/discente/discente.jsf;jsessionid={SESSION_COOKIE}" method="post">
  <a href="#" onclick="jsfcljs(document.getElementById('form_acessarTurmaVirtual'),{{'frontEndIdTurma':'13472A842F5C7114'}},'');">GRAFOS</a>
  <input type="hidden" name="javax.faces.ViewState" value="j_id1" />
</form>
<script type="text/javascript">var usuario = "{STUDENT_LOGIN}";</script>
</body></html>
"""

TURMA = f"""<!DOCTYPE html>
<html><head><title>SIGAA - Sistema Integrado de Gest&#227;o de Atividades Acad&#234;micas</title></head>
<body>
<p style="font-weight:bold;font-size:7pt;"> {STUDENT} </p>
<div class="noticia">
  <p>Ordem das apresenta&#231;&#245;es: primeiro o grupo do Thiago, depois o da Eduarda.</p>
  <small> Cadastrado por: <i> {DOCENTE}</i> </small>
</div>
<div class="forum">
  <span class="data"> Enviada por: </span> <span style="font-size: 0.8em">{CLASSMATE}</span>
  <i>Algu&#233;m quer fazer grupo comigo?</i>
</div>
<table class="tabelaRelatorio">
  <caption>Alunos Matriculados</caption>
  <thead><tr>
    <th>Matr&#237;cula</th><th>Nome</th>
    <th colspan="1">Unid. 1</th><th colspan="1">Unid. 2</th><th colspan="1">Unid. 3</th>
    <th>Reposi&#231;&#227;o</th><th>Resultado</th><th>Faltas</th><th>Sit.</th>
  </tr></thead>
  <tbody>
    <tr><td>{MATRICULA} </td><td>{STUDENT}</td>
        <td> {GRADES[0]} </td><td> {GRADES[1]} </td><td></td><td></td><td></td><td> 4 </td><td> -- </td></tr>
    <tr><td>{CLASSMATE_MATRICULA} </td><td>{CLASSMATE}</td>
        <td> {CLASSMATE_GRADES[0]} </td><td> {CLASSMATE_GRADES[1]} </td><td></td><td></td><td></td><td> 0 </td><td> -- </td></tr>
  </tbody>
</table>
</body></html>
"""


def _entry(method, url, *, html=None, mime="text/html;charset=UTF-8", params=(), cookies=(), headers=(), status=200):
    request = {
        "method": method,
        "url": url,
        "headers": [{"name": n, "value": v} for n, v in headers],
        "cookies": [{"name": n, "value": v} for n, v in cookies],
    }
    if params:
        request["postData"] = {
            "mimeType": "application/x-www-form-urlencoded",
            "params": [{"name": n, "value": v} for n, v in params],
            "text": "&".join(f"{n}={v}" for n, v in params),
        }
    response = {
        "status": status,
        "headers": [{"name": "Set-Cookie", "value": f"JSESSIONID={SESSION_COOKIE}; Path=/sigaa; Secure; HttpOnly"}],
        "cookies": [{"name": "JSESSIONID", "value": SESSION_COOKIE}],
        "content": {"mimeType": mime, "text": html or ""},
    }
    return {"request": request, "response": response}


def fake_har() -> dict:
    cookie_header = [("Cookie", f"JSESSIONID={SESSION_COOKIE}; _ga={ANALYTICS_COOKIE}")]
    entries = [
        _entry(
            "POST",
            "https://sigaa.ufrn.br/sigaa/logon.do",
            html=PORTAL,
            params=[("dispatch", "logOn"), ("user.login", STUDENT_LOGIN), ("user.senha", PASSWORD)],
        ),
        _entry("GET", "https://sigaa.ufrn.br/sigaa/css/sigaa.css", mime="text/css", html="body{}", headers=cookie_header),
        _entry(
            "POST",
            "https://sigaa.ufrn.br/sigaa/ava/index.jsf",
            html=TURMA,
            params=[("formMenu", "formMenu"), ("javax.faces.ViewState", "j_id2")],
            cookies=[("JSESSIONID", SESSION_COOKIE)],
            headers=cookie_header,
        ),
        _entry(
            "GET",
            f"https://www.google-analytics.com/collect?cid={ANALYTICS_COOKIE}",
            html="<html>ok</html>",
            cookies=[("_ga", ANALYTICS_COOKIE)],
        ),
    ]
    return {"log": {"version": "1.2", "entries": entries}}


CERTIFICATE_TEACHER = "OSMAR TEODORICO BRASILEIRO"
CERTIFICATE_CODE = "9f31c07a2b"

CERTIFICATE = f"""<!DOCTYPE html>
<html><head><title>Sistema Integrado de Gest&#227;o de Atividades Acad&#234;micas</title></head>
<body>
<h3>Atestado de Matr&#237;cula</h3>
<table id="matriculas">
<thead><tr><th>C&#243;d.</th><th>Componentes Curriculares/Docentes</th><th>Turma</th><th>Status</th><th>Hor&#225;rio</th></tr></thead>
<tbody><tr>
  <td class="codigo"> DIM0549 </td>
  <td valign="top">
    <span class="componente"> GRAFOS </span>
    <span class="docente">{CERTIFICATE_TEACHER}</span>
    <span class="local"><b>Local:</b> Setor 3 - 3H4</span>
  </td>
  <td class="turma">01</td><td class="status">MATRICULADO</td><td class="horario">24M34 (10/08/2026 - 11/12/2026) </td>
</tr></tbody>
</table>
<p>Para verificar a autenticidade deste documento acesse
  <span>https://sigaa.ufrn.br/sigaa/documentos/</span> informando a matr&#237;cula, a data de emiss&#227;o e
  o c&#243;digo de verifica&#231;&#227;o <span>{CERTIFICATE_CODE}</span></p>
</body></html>
"""


def certificate_har() -> dict:
    portal_url = "https://sigaa.ufrn.br/sigaa/portais/discente/discente.jsf"
    entries = [
        _entry("GET", portal_url, html=PORTAL),
        _entry(
            "POST",
            portal_url,
            html=CERTIFICATE,
            params=[
                ("id", STUDENT_ID),
                ("jscook_action", "menu_form_menu_discente_discente_menu:A]#{ portalDiscente.atestadoMatricula }"),
            ],
        ),
    ]
    return {"log": {"version": "1.2", "entries": entries}}
