"""Write the About pages (editorial standards, use of AI, corrections, contact) in EN, IT, ES and RU.

Usage (repo root): python3 pipeline/make_about.py
Output: about/<page>/index.html (English) and <lang>/about/<page>/index.html (it, es, ru).
Edit the texts below and run the script again. No em dashes (site rule).
"""
import html, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTACT_EMAIL = "press@gamingscroll.example"  # TODO: replace with the real address

LANGS = ["en", "it", "es", "ru"]
PREFIX = {"en": "", "it": "/it", "es": "/es", "ru": "/ru"}
HOME = {"en": "/", "it": "/it/", "es": "/es/", "ru": "/ru/"}
PAGES = ["editorial-standards", "use-of-ai", "corrections", "contact"]

UI = {
    "en": {"tag": "Independent news on licensed online gambling.", "back": "Back to the front page", "about": "About", "skip": "Skip to content"},
    "it": {"tag": "Notizie indipendenti sul gioco online con licenza.", "back": "Torna alla prima pagina", "about": "Chi siamo", "skip": "Vai al contenuto"},
    "es": {"tag": "Noticias independientes sobre el juego online con licencia.", "back": "Volver a la portada", "about": "Acerca de", "skip": "Ir al contenido"},
    "ru": {"tag": "Независимые новости о лицензированных онлайн-азартных играх.", "back": "На главную", "about": "О нас", "skip": "Перейти к содержанию"},
}
TITLES = {
    "editorial-standards": {"en": "Editorial standards", "it": "Linee editoriali", "es": "Normas editoriales", "ru": "Редакционные стандарты"},
    "use-of-ai": {"en": "Use of AI", "it": "Uso dell'IA", "es": "Uso de la IA", "ru": "Использование ИИ"},
    "corrections": {"en": "Corrections", "it": "Rettifiche", "es": "Correcciones", "ru": "Исправления"},
    "contact": {"en": "Contact", "it": "Contatti", "es": "Contacto", "ru": "Контакты"},
}

SCALE = {
    "en": ["an official document is cited (number, date or link) but its text has not yet been checked",
           "two or more independent outlets cite an official act, statement or document",
           "one specialist outlet cites an official act, statement or document",
           "outlets report it with no reference to an official act or statement",
           "a single outlet with unnamed sources, social media, or conflicting reports"],
    "it": ["è citato un documento ufficiale (numero, data o link), ma il testo non è ancora stato verificato",
           "due o più testate indipendenti citano un atto, una dichiarazione o un documento ufficiale",
           "una testata specializzata cita un atto, una dichiarazione o un documento ufficiale",
           "notizie di stampa senza riferimento a un atto o a una dichiarazione ufficiale",
           "una sola testata con fonti anonime, solo social network o versioni contrastanti"],
    "es": ["se cita un documento oficial (número, fecha o enlace), pero su texto aún no se ha comprobado",
           "dos o más medios independientes citan un acto, declaración o documento oficial",
           "un medio especializado cita un acto, declaración o documento oficial",
           "medios que no citan ningún acto ni declaración oficial",
           "un solo medio con fuentes anónimas, redes sociales o versiones contradictorias"],
    "ru": ["есть ссылка на официальный документ (номер, дата или ссылка), но его текст еще не проверен",
           "два или более независимых издания ссылаются на официальный акт, заявление или документ",
           "одно отраслевое издание ссылается на официальный акт, заявление или документ",
           "сообщения прессы без ссылки на официальный акт или заявление",
           "одно издание с анонимными источниками, соцсети или противоречивые сообщения"],
}

def scale(l):
    return "<ul class=\"scale\">" + "".join(f"<li><b>{5 - i}/5</b> {html.escape(t)}</li>" for i, t in enumerate(SCALE[l])) + "</ul>"

def link(l, page):
    return f'<a href="{PREFIX[l]}/about/{page}/">{html.escape(TITLES[page][l])}</a>'

def mail(l):
    return f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>'

# Each body is a list of (heading or None, html paragraph).
BODY = {
"editorial-standards": {
 "en": lambda l: [
  (None, "<p class=\"lede\">The Gaming Scroll reports on regulated gambling markets in six regions: Europe, Latin America, the Caribbean, Africa, Asia and Oceania.</p>"),
  ("Official sources first", "<p>Every story starts from an official text: a regulator's decision or notice, an official gazette, a parliament record or a court ruling. We rewrite it in plain language and check the facts against that text.</p>"),
  ("What we publish as news", "<p>Only stories checked against an official source go online as news. Each story lists its sources at the end, and official sources are marked.</p>"),
  ("Rumors stay apart", "<p>Press reports that no official source has confirmed yet go to a separate Rumors section. They are never mixed with the news. Each one gets a score from 1 to 5 Scrollpoints:</p>" + scale(l)),
  ("Four languages", "<p>Every story is published in English, Italian, Spanish and Russian, with the same facts in each language.</p>"),
  ("Mistakes", f"<p>If you find an error, see {link(l,'corrections')}. For anything else, see {link(l,'contact')}.</p>"),
 ],
 "it": lambda l: [
  (None, "<p class=\"lede\">The Gaming Scroll segue i mercati del gioco regolamentato in sei regioni: Europa, America Latina, Caraibi, Africa, Asia e Oceania.</p>"),
  ("Prima le fonti ufficiali", "<p>Ogni notizia parte da un testo ufficiale: una decisione o un avviso del regolatore, una gazzetta ufficiale, un atto del parlamento o una sentenza. La riscriviamo in modo chiaro e verifichiamo i fatti su quel testo.</p>"),
  ("Cosa pubblichiamo come notizia", "<p>Vanno online come notizie solo i pezzi verificati su una fonte ufficiale. Ogni notizia elenca le fonti in fondo, con quelle ufficiali evidenziate.</p>"),
  ("Le indiscrezioni restano separate", "<p>Le notizie di stampa non ancora confermate da una fonte ufficiale vanno nella sezione Indiscrezioni. Non sono mai mescolate con le notizie. Ognuna ha un punteggio da 1 a 5 Scrollpoints:</p>" + scale(l)),
  ("Quattro lingue", "<p>Ogni notizia è pubblicata in inglese, italiano, spagnolo e russo, con gli stessi fatti in ogni lingua.</p>"),
  ("Errori", f"<p>Se trovi un errore, vedi {link(l,'corrections')}. Per tutto il resto, vedi {link(l,'contact')}.</p>"),
 ],
 "es": lambda l: [
  (None, "<p class=\"lede\">The Gaming Scroll informa sobre los mercados de juego regulado en seis regiones: Europa, América Latina, el Caribe, África, Asia y Oceanía.</p>"),
  ("Primero, las fuentes oficiales", "<p>Cada noticia parte de un texto oficial: una resolución o un aviso del regulador, un boletín oficial, un acta parlamentaria o una sentencia. La redactamos en lenguaje claro y comprobamos los datos con ese texto.</p>"),
  ("Qué publicamos como noticia", "<p>Solo se publican como noticias las piezas comprobadas con una fuente oficial. Cada noticia enumera sus fuentes al final, con las oficiales marcadas.</p>"),
  ("Los rumores, aparte", "<p>Las informaciones de prensa que ninguna fuente oficial ha confirmado todavía van a la sección Rumores. Nunca se mezclan con las noticias. Cada una tiene una nota de 1 a 5 Scrollpoints:</p>" + scale(l)),
  ("Cuatro idiomas", "<p>Cada noticia se publica en inglés, italiano, español y ruso, con los mismos datos en cada idioma.</p>"),
  ("Errores", f"<p>Si encuentras un error, consulta {link(l,'corrections')}. Para todo lo demás, consulta {link(l,'contact')}.</p>"),
 ],
 "ru": lambda l: [
  (None, "<p class=\"lede\">The Gaming Scroll пишет о регулируемых рынках азартных игр в шести регионах: Европа, Латинская Америка, Карибский бассейн, Африка, Азия и Океания.</p>"),
  ("Сначала официальные источники", "<p>Каждая новость начинается с официального текста: решения или уведомления регулятора, официального бюллетеня, документа парламента или решения суда. Мы пересказываем его простым языком и сверяем факты с этим текстом.</p>"),
  ("Что мы публикуем как новости", "<p>Как новости публикуются только материалы, сверенные с официальным источником. В конце каждой новости перечислены источники, официальные отмечены.</p>"),
  ("Слухи отдельно", "<p>Сообщения прессы, которые еще не подтвердил официальный источник, попадают в отдельный раздел «Слухи». Они никогда не смешиваются с новостями. Каждое получает оценку от 1 до 5 Scrollpoints:</p>" + scale(l)),
  ("Четыре языка", "<p>Каждая новость публикуется на английском, итальянском, испанском и русском языках, с одними и теми же фактами.</p>"),
  ("Ошибки", f"<p>Если вы нашли ошибку, см. раздел {link(l,'corrections')}. По другим вопросам см. {link(l,'contact')}.</p>"),
 ],
},
"use-of-ai": {
 "en": lambda l: [
  (None, "<p class=\"lede\">We use AI tools to cover many markets every day. This page says what they do.</p>"),
  ("What the tools do", "<ul><li>Find new official texts from regulators, gazettes, parliaments and courts.</li><li>Draft each story from the official text.</li><li>Translate each story into Italian, Spanish and Russian.</li><li>Run checks before anything goes online.</li></ul>"),
  ("Checks before publication", "<p>Automated checks refuse a story with no official source, or one that is missing a language. A separate verification pass compares each story with its official text. Reports that no official source confirms go to Rumors, never to the news.</p>"),
  ("Who is responsible", "<p>The editor sets the rules the tools follow and is responsible for everything we publish.</p>"),
  ("Mistakes", f"<p>AI tools can make mistakes, and so can people. If you find one, see {link(l,'corrections')}.</p>"),
 ],
 "it": lambda l: [
  (None, "<p class=\"lede\">Usiamo strumenti di IA per seguire ogni giorno molti mercati. Questa pagina spiega cosa fanno.</p>"),
  ("Cosa fanno gli strumenti", "<ul><li>Trovano i nuovi testi ufficiali di regolatori, gazzette, parlamenti e tribunali.</li><li>Scrivono la bozza di ogni notizia partendo dal testo ufficiale.</li><li>Traducono ogni notizia in italiano, spagnolo e russo.</li><li>Eseguono controlli prima di ogni pubblicazione.</li></ul>"),
  ("Controlli prima della pubblicazione", "<p>I controlli automatici bloccano una notizia senza fonte ufficiale o a cui manca una lingua. Un passaggio di verifica separato confronta ogni notizia con il suo testo ufficiale. Le notizie non confermate da una fonte ufficiale vanno in Indiscrezioni, mai tra le notizie.</p>"),
  ("Chi è responsabile", "<p>Il direttore stabilisce le regole che gli strumenti seguono ed è responsabile di tutto ciò che pubblichiamo.</p>"),
  ("Errori", f"<p>Gli strumenti di IA possono sbagliare, e anche le persone. Se trovi un errore, vedi {link(l,'corrections')}.</p>"),
 ],
 "es": lambda l: [
  (None, "<p class=\"lede\">Usamos herramientas de IA para seguir cada día muchos mercados. Esta página explica qué hacen.</p>"),
  ("Qué hacen las herramientas", "<ul><li>Encuentran los nuevos textos oficiales de reguladores, boletines, parlamentos y tribunales.</li><li>Redactan un borrador de cada noticia a partir del texto oficial.</li><li>Traducen cada noticia al italiano, al español y al ruso.</li><li>Hacen comprobaciones antes de publicar nada.</li></ul>"),
  ("Comprobaciones antes de publicar", "<p>Los controles automáticos rechazan una noticia sin fuente oficial o a la que le falta un idioma. Una verificación aparte compara cada noticia con su texto oficial. Las informaciones que ninguna fuente oficial confirma van a Rumores, nunca a las noticias.</p>"),
  ("Quién es responsable", "<p>El director fija las reglas que siguen las herramientas y es responsable de todo lo que publicamos.</p>"),
  ("Errores", f"<p>Las herramientas de IA pueden equivocarse, y las personas también. Si encuentras un error, consulta {link(l,'corrections')}.</p>"),
 ],
 "ru": lambda l: [
  (None, "<p class=\"lede\">Мы используем инструменты ИИ, чтобы каждый день следить за многими рынками. Здесь рассказано, что они делают.</p>"),
  ("Что делают инструменты", "<ul><li>Находят новые официальные тексты регуляторов, бюллетеней, парламентов и судов.</li><li>Готовят черновик каждой новости по официальному тексту.</li><li>Переводят каждую новость на итальянский, испанский и русский языки.</li><li>Проводят проверки перед публикацией.</li></ul>"),
  ("Проверки перед публикацией", "<p>Автоматические проверки не пропускают новость без официального источника или без одного из языков. Отдельная проверка сверяет каждую новость с ее официальным текстом. Сообщения, которые не подтвердил официальный источник, попадают в «Слухи», а не в новости.</p>"),
  ("Кто отвечает", "<p>Редактор задает правила для инструментов и отвечает за все, что мы публикуем.</p>"),
  ("Ошибки", f"<p>Инструменты ИИ могут ошибаться, как и люди. Если вы нашли ошибку, см. раздел {link(l,'corrections')}.</p>"),
 ],
},
"corrections": {
 "en": lambda l: [
  (None, "<p class=\"lede\">We want every fact to match the official text. If you find a mistake, please tell us.</p>"),
  ("How to report a mistake", f"<p>Email {mail(l)} with the link to the story, what is wrong, and if you can, a link to the official text that shows it.</p>"),
  ("What we do", "<p>We check your report against the official text. If the story is wrong, we correct it in all four languages.</p>"),
  ("Rumors", "<p>If an official source later confirms or denies a rumor, we update or remove it.</p>"),
 ],
 "it": lambda l: [
  (None, "<p class=\"lede\">Vogliamo che ogni fatto corrisponda al testo ufficiale. Se trovi un errore, faccelo sapere.</p>"),
  ("Come segnalare un errore", f"<p>Scrivi a {mail(l)} con il link alla notizia, cosa è sbagliato e, se puoi, il link al testo ufficiale che lo dimostra.</p>"),
  ("Cosa facciamo", "<p>Verifichiamo la segnalazione sul testo ufficiale. Se la notizia è sbagliata, la correggiamo in tutte e quattro le lingue.</p>"),
  ("Indiscrezioni", "<p>Se una fonte ufficiale conferma o smentisce un'indiscrezione, la aggiorniamo o la togliamo.</p>"),
 ],
 "es": lambda l: [
  (None, "<p class=\"lede\">Queremos que cada dato coincida con el texto oficial. Si encuentras un error, avísanos.</p>"),
  ("Cómo avisar de un error", f"<p>Escribe a {mail(l)} con el enlace a la noticia, qué está mal y, si puedes, el enlace al texto oficial que lo demuestra.</p>"),
  ("Qué hacemos", "<p>Comprobamos tu aviso con el texto oficial. Si la noticia está mal, la corregimos en los cuatro idiomas.</p>"),
  ("Rumores", "<p>Si una fuente oficial confirma o desmiente después un rumor, lo actualizamos o lo retiramos.</p>"),
 ],
 "ru": lambda l: [
  (None, "<p class=\"lede\">Мы хотим, чтобы каждый факт совпадал с официальным текстом. Если вы нашли ошибку, сообщите нам.</p>"),
  ("Как сообщить об ошибке", f"<p>Напишите на {mail(l)}: ссылку на новость, в чем ошибка и, если можете, ссылку на официальный текст, который это подтверждает.</p>"),
  ("Что мы делаем", "<p>Мы сверяем ваше сообщение с официальным текстом. Если в новости ошибка, мы исправляем ее на всех четырех языках.</p>"),
  ("Слухи", "<p>Если официальный источник позже подтверждает или опровергает слух, мы обновляем или удаляем его.</p>"),
 ],
},
"contact": {
 "en": lambda l: [
  (None, f"<p class=\"lede\">Write to us at {mail(l)}.</p>"),
  ("Press and general questions", f"<p>Use {mail(l)} for press requests and anything about the site.</p>"),
  ("Send us an official text", "<p>If a regulator, gazette, parliament or court has published something we have missed, send us the link.</p>"),
  ("Mistakes", f"<p>To report an error in a story, see {link(l,'corrections')}.</p>"),
 ],
 "it": lambda l: [
  (None, f"<p class=\"lede\">Scrivici a {mail(l)}.</p>"),
  ("Stampa e domande generali", f"<p>Usa {mail(l)} per richieste della stampa e per qualsiasi domanda sul sito.</p>"),
  ("Mandaci un testo ufficiale", "<p>Se un regolatore, una gazzetta, un parlamento o un tribunale ha pubblicato qualcosa che ci è sfuggito, mandaci il link.</p>"),
  ("Errori", f"<p>Per segnalare un errore in una notizia, vedi {link(l,'corrections')}.</p>"),
 ],
 "es": lambda l: [
  (None, f"<p class=\"lede\">Escríbenos a {mail(l)}.</p>"),
  ("Prensa y consultas generales", f"<p>Usa {mail(l)} para solicitudes de prensa y cualquier consulta sobre el sitio.</p>"),
  ("Envíanos un texto oficial", "<p>Si un regulador, un boletín, un parlamento o un tribunal ha publicado algo que se nos ha escapado, envíanos el enlace.</p>"),
  ("Errores", f"<p>Para avisar de un error en una noticia, consulta {link(l,'corrections')}.</p>"),
 ],
 "ru": lambda l: [
  (None, f"<p class=\"lede\">Пишите нам на {mail(l)}.</p>"),
  ("Пресса и общие вопросы", f"<p>Используйте {mail(l)} для запросов прессы и любых вопросов о сайте.</p>"),
  ("Пришлите официальный текст", "<p>Если регулятор, бюллетень, парламент или суд опубликовал то, что мы пропустили, пришлите нам ссылку.</p>"),
  ("Ошибки", f"<p>Чтобы сообщить об ошибке в новости, см. раздел {link(l,'corrections')}.</p>"),
 ],
},
}

CSS = """:root{--paper:#FFFFFF;--ink:#14181F;--muted:#5A616B;--rule:#E2DCD6;--navy:#0B2E59;--salmon:#FBE9DD;--onnavy:#FFFFFF;--serif:"Source Serif 4",Georgia,serif;--sans:"Source Sans 3",Arial,sans-serif;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--paper:#0F141B;--ink:#ECE7E2;--muted:#A39C95;--rule:#2B323C;--navy:#8FB4E8;--salmon:#2A1F1A;--onnavy:#0F141B;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.6 var(--sans)}
a{color:var(--navy)}:focus-visible{outline:2px solid var(--navy);outline-offset:2px}
.wrap{max-width:760px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-left,0px))}
.skip{position:absolute;left:8px;top:-60px;background:var(--navy);color:var(--onnavy);padding:10px 14px;font-weight:700}.skip:focus{top:8px}
header{border-bottom:3px solid var(--ink)}header .wrap{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:space-between;padding-block:14px}
.name{font:800 28px var(--serif);color:var(--ink);text-decoration:none}
.langs{display:flex;gap:4px}.langs a{min-width:44px;min-height:44px;display:flex;align-items:center;justify-content:center;font:600 14px var(--sans);text-decoration:none;border:1px solid var(--rule);border-radius:3px}
.langs a[aria-current]{background:var(--navy);color:var(--onnavy);border-color:var(--navy)}
main{padding-block:28px 40px}.kick{font:700 12px var(--sans);text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
h1{font:800 clamp(32px,5vw,44px)/1.1 var(--serif);margin:6px 0 18px}h2{font:700 22px/1.25 var(--serif);margin:28px 0 6px}
p{margin:0 0 12px}.lede{font:19px/1.55 var(--serif)}ul{padding-left:20px;margin:0 0 12px}li{margin:4px 0}
.scale{list-style:none;padding:0}.scale li{display:grid;grid-template-columns:44px 1fr;gap:8px}.scale b{color:var(--muted)}
.back{display:inline-flex;align-items:center;min-height:44px;font-weight:600}
nav.more{border-top:1px solid var(--rule);margin-top:28px;padding-top:12px}nav.more ul{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:4px 20px}nav.more a{display:inline-flex;min-height:44px;align-items:center}
footer{border-top:3px solid var(--ink)}footer .wrap{padding-block:20px 32px;font-size:14px;color:var(--muted)}footer b{font:800 20px var(--serif);color:var(--ink);display:block}
"""

def page(l, key):
    u = UI[l]; title = TITLES[key][l]
    body = "".join((f"<h2>{html.escape(h)}</h2>" if h else "") + p for h, p in BODY[key][l](l))
    langs = "".join(f'<a href="{PREFIX[x]}/about/{key}/" lang="{x}" hreflang="{x}"' + (' aria-current="page"' if x == l else "") + f">{x.upper()}</a>" for x in LANGS)
    alts = "".join(f'<link rel="alternate" hreflang="{x}" href="https://gamingscroll.net{PREFIX[x]}/about/{key}/">' for x in LANGS)
    more = "".join(f"<li>{link(l, k)}</li>" for k in PAGES if k not in (key, "use-of-ai"))
    return f"""<!doctype html>
<html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)} | The Gaming Scroll</title>
<meta name="description" content="{html.escape(title)}: The Gaming Scroll. {html.escape(u['tag'])}">
<meta name="author" content="Diego Socrates Mendez">
<link rel="canonical" href="https://gamingscroll.net{PREFIX[l]}/about/{key}/">{alts}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,700;8..60,800&family=Source+Sans+3:wght@400;600;700&display=swap">
<style>{CSS}</style></head><body>
<a class="skip" href="#main">{html.escape(u['skip'])}</a>
<header><div class="wrap"><a class="name" href="{HOME[l]}">The Gaming Scroll</a><nav class="langs" aria-label="Language">{langs}</nav></div></header>
<main id="main"><div class="wrap">
<div class="kick">{html.escape(u['about'])}</div>
<h1>{html.escape(title)}</h1>
{body}
<nav class="more" aria-label="{html.escape(u['about'])}"><ul>{more}</ul></nav>
<a class="back" href="{HOME[l]}">{html.escape(u['back'])}</a>
</div></main>
<footer><div class="wrap"><b>The Gaming Scroll</b>{html.escape(u['tag'])}</div></footer>
<script src="/t.js" defer></script>
</body></html>
"""

for l in LANGS:
    for key in PAGES:
        d = os.path.join(REPO, PREFIX[l].strip("/"), "about", key)
        os.makedirs(d, exist_ok=True)
        out = page(l, key)
        assert "—" not in out, (l, key)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(out)
        print(os.path.relpath(os.path.join(d, "index.html"), REPO))
