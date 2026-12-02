"""User-facing texts in English, Spanish and Portuguese."""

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
        "not_ready": "That command is not available yet.",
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
        "not_ready": "Ese comando todavía no está disponible.",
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
        "not_ready": "Esse comando ainda não está disponível.",
    },
}


def text(lang: str, code: str, **params: object) -> str:
    return MESSAGES.get(lang, MESSAGES["en"])[code].format(**params)
