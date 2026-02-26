import datetime

# Часть A. Функции


def normalize_addresses(value: str) -> str:
    """Приводит email к нижнему регистру и убирает пробелы по краям."""
    return value.strip().lower()


def add_short_body(email: dict) -> dict:
    """Добавляет в словарь письма короткую версию тела (первые 10 символов + '...')."""
    email["short_body"] = email["body"][:10] + "..."
    return email


def clean_body_text(body: str) -> str:
    """Заменяет табуляции и переводы строк на пробелы."""
    return body.replace("\t", " ").replace("\n", " ")


def build_sent_text(email: dict) -> str:
    """
    Формирует итоговый текст письма в формате:
    Кому: {recipient}, от {masked_sender}
    Тема: {subject}, дата {date}
    {short_body}
    """
    return f"""Кому: {email["recipient"]}, от {email["masked_sender"]}
Тема: {email["subject"]}, дата {email["date"]}
{email["short_body"]}"""


def check_empty_fields(subject: str, body: str) -> tuple[bool, bool]:
    """Проверяет, пустые ли тема и тело (с учётом пробелов). Возвращает (пустая_тема, пустое_тело)."""
    return not bool(subject.strip()), not bool(body.strip())


def mask_sender_email(login: str, domain: str) -> str:
    """Маскирует логин: первые два символа + '***@' + домен."""
    return login[:2] + "***@" + domain


def get_correct_email(email_list: list[str]) -> list[str]:
    """
    Возвращает список email, которые содержат '@' и оканчиваются на .com, .ru или .net.
    Проверка выполняется без учёта регистра и пробелов, сами адреса возвращаются без изменений.
    """
    correct = []
    for email in email_list:
        clean = email.strip().lower()
        if "@" in clean and (
            clean.endswith(".com") or clean.endswith(".ru") or clean.endswith(".net")
        ):
            correct.append(email)
    return correct


def create_email(sender: str, recipient: str, subject: str, body: str) -> dict:
    """Создаёт словарь с базовыми полями письма."""
    return {"sender": sender, "recipient": recipient, "subject": subject, "body": body}


def add_send_date(email: dict) -> dict:
    """Добавляет текущую дату в формате ГГГГ-ММ-ДД."""
    email["date"] = datetime.datetime.now().strftime("%Y-%m-%d")
    return email


def extract_login_domain(address: str) -> tuple[str, str]:
    """Разделяет email на логин и домен."""
    login, domain = address.split("@")
    return login, domain


# Часть B. Отправка письма


def sender_email(
    recipient_list: list[str], subject: str, message: str, *, sender="default@study.com"
) -> list[dict]:
    """
    Основная функция отправки письма.
    Возвращает список подготовленных писем (словарей) после валидации и обработки.
    """
    if not recipient_list:
        return []

    correct_recipients = get_correct_email(recipient_list)
    if not get_correct_email([sender]) or not correct_recipients:
        return []

    if any(check_empty_fields(subject, message)):
        return []

    recipients_without_self = [r for r in correct_recipients if r != sender]

    cleaned_subject = clean_body_text(subject)
    cleaned_message = clean_body_text(message)
    normalized_recipients = [normalize_addresses(r) for r in recipients_without_self]
    normalized_sender = normalize_addresses(sender)

    emails = []
    for recipient in normalized_recipients:
        email = create_email(
            normalized_sender, recipient, cleaned_subject, cleaned_message
        )
        add_send_date(email)
        login, domain = extract_login_domain(normalized_sender)
        email["masked_sender"] = mask_sender_email(login, domain)
        add_short_body(email)
        email["sent_text"] = build_sent_text(email)
        emails.append(email)

    return emails


# Демонстрация работы (для самопроверки)
if __name__ == "__main__":
    # Корректные данные – письмо должно пройти все проверки
    demo_recipients = ["  hr@company.ru  ", "admin@company.ru"]
    demo_subject = "Job Application"
    demo_message = "Dear HR,\nPlease find my CV attached.\nThanks!"
    demo_sender = "  alex@business.net  "

    result = sender_email(
        demo_recipients, demo_subject, demo_message, sender=demo_sender
    )

    if result:
        for mail in result:
            print(mail["sent_text"])
            print("-" * 40)
    else:
        print("Письмо не прошло валидацию.")
