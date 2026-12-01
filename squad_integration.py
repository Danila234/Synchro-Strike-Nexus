import re

from ml.predictor import PredictionRequest, predict
from .system_prompt import CLASS_NAMES, PLAYSTYLE_NAMES

CLASS_PATTERNS = {
    "Soldier": r"\b(?:soldier|солдат\w*)\b",
    "Sniper": r"\b(?:sniper|снайпер\w*)\b",
    "Shield": r"\b(?:shield|щитовик\w*)\b",
    "Ninja": r"\b(?:ninja|ниндзя)\b",
    "Trapper": r"\b(?:trapper|ловушечник\w*)\b",
    "Medic": r"\b(?:medic|медик\w*)\b",
    "Annihilator": r"\b(?:annihilator|анигилятор\w*|аннигилятор\w*)\b",
    "Liquidator": r"\b(?:liquidator|ликвидатор\w*)\b",
    "Engineer": r"\b(?:engineer|инженер\w*)\b"
}

STYLE_PATTERNS = {
    "Balanced": r"balanced|сбалансирован|баланс",
    "Aggressive": r"aggressive|агрессив",
    "Defensive": r"defensive|оборонитель|защитн",
    "Mobile": r"mobile|мобильн",
    "Support": r"support|поддерж",
    "Technical": r"technical|техническ"
}

NUMBER_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "один": 1,
    "одного": 1,
    "два": 2,
    "двух": 2,
    "двое": 2,
    "три": 3,
    "трёх": 3,
    "трех": 3,
    "четыре": 4,
    "четырёх": 4,
    "четырех": 4
}


def detect_prediction_intent(text):
    pattern = (
        r"подбер|подбор|порекоменду|посовет|"
        r"рекоменду|состав|отряд|команд|"
        r"recommend|suggest|predict|squad|lineup"
    )

    return bool(re.search(pattern, text, re.IGNORECASE))


def extract_classes(text):
    text = text.lower()
    matches = []

    for class_name, pattern in CLASS_PATTERNS.items():
        for match in re.finditer(pattern, text):
            matches.append({
                "name": class_name,
                "start": match.start(),
                "end": match.end()
            })

    matches.sort(key=lambda item: item["start"])

    classes = []

    for match in matches:
        prefix = text[max(0, match["start"] - 20):match["start"]]

        quantity_match = re.search(
            r"(\d+|[a-zа-яё]+)\s*[xх×]?\s*$",
            prefix
        )

        quantity = 1

        if quantity_match:
            value = quantity_match.group(1)

            if value.isdigit():
                quantity = int(value)
            else:
                quantity = NUMBER_WORDS.get(value, 1)

        quantity = max(1, min(quantity, 4))

        classes.extend([match["name"]] * quantity)

    return classes


def extract_playstyle(text):
    for style, pattern in STYLE_PATTERNS.items():
        if re.search(pattern, text, re.IGNORECASE):
            return style

    return "Balanced"


def format_class_name(class_name, language):
    if language == "ru":
        return CLASS_NAMES.get(class_name, class_name)

    return class_name


def format_playstyle(playstyle, language):
    if language == "ru":
        return PLAYSTYLE_NAMES.get(playstyle, playstyle)

    return playstyle


def format_squad(squad, language):
    return ", ".join(
        format_class_name(class_name, language)
        for class_name in squad
    )


def run_prediction(enemy, playstyle):
    request = PredictionRequest(
        enemy=enemy,
        playstyle=playstyle
    )

    return predict(request)


def build_prediction_context(text, language):
    if not detect_prediction_intent(text):
        return ""

    enemy = extract_classes(text)
    playstyle = extract_playstyle(text)

    if len(enemy) != 4:
        if language == "ru":
            return (
                "Для запуска модели необходимо указать "
                "ровно четыре класса противника. "
                "Одинаковые классы могут повторяться. "
                "Не придумывай отсутствующих персонажей."
            )

        return (
            "The prediction model requires exactly four "
            "enemy classes. Duplicate classes are allowed. "
            "Do not invent missing characters."
        )

    result = run_prediction(enemy, playstyle)

    if language == "ru":
        lines = [
            "Получены результаты модели машинного обучения.",
            f"Отряд противника: {format_squad(enemy, language)}",
            f"Игровой стиль: {format_playstyle(playstyle, language)}",
            f"Проанализировано составов: {result['evaluated_squads']}",
            "",
            "Рекомендованные составы:"
        ]

        for recommendation in result["recommendations"]:
            squad = format_squad(
                recommendation["squad"],
                language
            )

            lines.append(
                f"{recommendation['rank']}. {squad}. "
                f"Оценка соответствия: "
                f"{recommendation['score']:.2f} из 100."
            )

        lines.append(
            "\nИспользуй полученные результаты без изменений. "
            "Объясни рекомендации понятным языком. "
            "Оценка соответствия не является вероятностью победы."
        )

    else:
        lines = [
            "Machine learning prediction results received.",
            f"Enemy squad: {format_squad(enemy, language)}",
            f"Playstyle: {playstyle}",
            f"Evaluated squads: {result['evaluated_squads']}",
            "",
            "Recommended squads:"
        ]

        for recommendation in result["recommendations"]:
            squad = format_squad(
                recommendation["squad"],
                language
            )

            lines.append(
                f"{recommendation['rank']}. {squad}. "
                f"Fit score: "
                f"{recommendation['score']:.2f} out of 100."
            )

        lines.append(
            "\nUse the prediction results without modification. "
            "Explain the recommendations clearly. "
            "Fit scores are not victory probabilities."
        )

    return "\n".join(lines)