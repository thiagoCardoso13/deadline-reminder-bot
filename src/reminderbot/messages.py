"""User-facing texts in English, Spanish and Portuguese."""

from datetime import date

LANGS = ("en", "es", "pt")

MESSAGES = {
    "en": {
        "help": (
            "I remind you of paperwork deadlines.\n"
            "/add 2027-03-15 NIE renewal\n/list\n/done <id>\n/delete <id>\n"
            "/remind <id> 30,7,1\n/lang en|es|pt\n/forget"
        ),
        "unknown": "Unknown command. Send /help.",
        "add_usage": "Usage: /add <date> <label>, for example /add 2027-03-15 NIE renewal",
        "bad_date": "I could not read the date '{value}'. Use 2027-03-15 or 15/03/2027.",
        "past_date": "That date has already passed.",
        "far_date": "That date is too far away (limit: {years} years).",
        "label_long": "The label is too long (limit: {limit} characters).",
        "id_usage": "Usage: {command} <id>, where the id comes from /list.",
        "remind_usage": "Usage: /remind <id> 30,7,1 (up to {limit} values, 0 to {max_days} days).",
        "bad_days": "Reminder days must be whole numbers from 0 to {max_days}.",
        "many_days": "Too many reminder days (limit: {limit}).",
        "lang_usage": "Usage: /lang en, /lang es or /lang pt.",
        "not_found": "I could not find #{number}. Check /list.",
        "saved": "Saved #{number}: {due} {label}. Reminders, days before: {days}.",
        "limit_reached": "You have {limit} deadlines, the maximum. Remove some with /delete <id>.",
        "list_empty": "No open deadlines. Add one with /add.",
        "list_header": "Your open deadlines:",
        "when_today": "today",
        "when_tomorrow": "tomorrow",
        "when_yesterday": "yesterday, overdue",
        "when_in": "in {n} days",
        "when_ago": "{n} days ago, overdue",
        "done_ok": "Marked #{number} as done.",
        "deleted": "Deleted #{number}.",
        "remind_ok": "Reminders for #{number}, days before: {days}.",
        "lang_ok": "Language set to English.",
        "forgot": "Everything stored about this chat was erased.",
        "reminder": "Reminder #{number} {label} ({due}): {when}.",
        "overdue": (
            "Overdue #{number} {label} ({due}): {when}. "
            "Use /done {number} or /delete {number}."
        ),
    },
    "es": {
        "help": (
            "Te recuerdo los plazos de tus trámites.\n"
            "/add 2027-03-15 Renovación NIE\n/list\n/done <id>\n/delete <id>\n"
            "/remind <id> 30,7,1\n/lang en|es|pt\n/forget"
        ),
        "unknown": "Comando desconocido. Envía /help.",
        "add_usage": "Uso: /add <fecha> <etiqueta>, por ejemplo /add 15/03/2027 Renovación NIE",
        "bad_date": "No pude leer la fecha '{value}'. Usa 2027-03-15 o 15/03/2027.",
        "past_date": "Esa fecha ya pasó.",
        "far_date": "Esa fecha está demasiado lejos (límite: {years} años).",
        "label_long": "La etiqueta es demasiado larga (límite: {limit} caracteres).",
        "id_usage": "Uso: {command} <id>, donde el id sale de /list.",
        "remind_usage": "Uso: /remind <id> 30,7,1 (hasta {limit} valores, de 0 a {max_days} días).",
        "bad_days": "Los días de aviso deben ser números enteros de 0 a {max_days}.",
        "many_days": "Demasiados días de aviso (límite: {limit}).",
        "lang_usage": "Uso: /lang en, /lang es o /lang pt.",
        "not_found": "No encontré el #{number}. Revisa /list.",
        "saved": "Guardado #{number}: {due} {label}. Avisos, días antes: {days}.",
        "limit_reached": "Ya tienes {limit} plazos, el máximo. Quita alguno con /delete <id>.",
        "list_empty": "No hay plazos abiertos. Añade uno con /add.",
        "list_header": "Tus plazos abiertos:",
        "when_today": "hoy",
        "when_tomorrow": "mañana",
        "when_yesterday": "ayer, vencido",
        "when_in": "en {n} días",
        "when_ago": "hace {n} días, vencido",
        "done_ok": "Marcado #{number} como hecho.",
        "deleted": "Eliminado #{number}.",
        "remind_ok": "Avisos del #{number}, días antes: {days}.",
        "lang_ok": "Idioma cambiado a español.",
        "forgot": "Se borró todo lo guardado sobre este chat.",
        "reminder": "Aviso #{number} {label} ({due}): {when}.",
        "overdue": (
            "Vencido #{number} {label} ({due}): {when}. "
            "Usa /done {number} o /delete {number}."
        ),
    },
    "pt": {
        "help": (
            "Eu lembro você dos prazos da sua burocracia.\n"
            "/add 2027-03-15 Renovação NIE\n/list\n/done <id>\n/delete <id>\n"
            "/remind <id> 30,7,1\n/lang en|es|pt\n/forget"
        ),
        "unknown": "Comando desconhecido. Envie /help.",
        "add_usage": "Uso: /add <data> <rótulo>, por exemplo /add 15/03/2027 Renovação NIE",
        "bad_date": "Não consegui ler a data '{value}'. Use 2027-03-15 ou 15/03/2027.",
        "past_date": "Essa data já passou.",
        "far_date": "Essa data está longe demais (limite: {years} anos).",
        "label_long": "O rótulo é longo demais (limite: {limit} caracteres).",
        "id_usage": "Uso: {command} <id>, onde o id vem de /list.",
        "remind_usage": "Uso: /remind <id> 30,7,1 (até {limit} valores, de 0 a {max_days} dias).",
        "bad_days": "Os dias de aviso devem ser números inteiros de 0 a {max_days}.",
        "many_days": "Dias de aviso demais (limite: {limit}).",
        "lang_usage": "Uso: /lang en, /lang es ou /lang pt.",
        "not_found": "Não encontrei o #{number}. Veja /list.",
        "saved": "Salvo #{number}: {due} {label}. Avisos, dias antes: {days}.",
        "limit_reached": "Você já tem {limit} prazos, o máximo. Remova algum com /delete <id>.",
        "list_empty": "Nenhum prazo em aberto. Adicione um com /add.",
        "list_header": "Seus prazos em aberto:",
        "when_today": "hoje",
        "when_tomorrow": "amanhã",
        "when_yesterday": "ontem, vencido",
        "when_in": "em {n} dias",
        "when_ago": "há {n} dias, vencido",
        "done_ok": "Marcado #{number} como feito.",
        "deleted": "Removido #{number}.",
        "remind_ok": "Avisos do #{number}, dias antes: {days}.",
        "lang_ok": "Idioma alterado para português.",
        "forgot": "Tudo o que estava guardado sobre este chat foi apagado.",
        "reminder": "Aviso #{number} {label} ({due}): {when}.",
        "overdue": (
            "Vencido #{number} {label} ({due}): {when}. "
            "Use /done {number} ou /delete {number}."
        ),
    },
}


def text(lang: str, code: str, **params: object) -> str:
    return MESSAGES.get(lang, MESSAGES["en"])[code].format(**params)


def when(due: date, today: date, lang: str) -> str:
    """Relative phrase for a due date: today, in 5 days, 2 days ago, overdue."""
    delta = (due - today).days
    if delta == 0:
        return text(lang, "when_today")
    if delta == 1:
        return text(lang, "when_tomorrow")
    if delta == -1:
        return text(lang, "when_yesterday")
    if delta > 1:
        return text(lang, "when_in", n=delta)
    return text(lang, "when_ago", n=-delta)
