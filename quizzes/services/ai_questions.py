import json
import logging

from django.conf import settings
from openai import OpenAI

from quizzes.models import AIQuestion
from quizzes.services.ollama_client import chat_completion as ollama_chat_completion

logger = logging.getLogger(__name__)


def _validate_unique_questions(candidates):
    """Keep only valid question objects and drop repeated question text."""
    if isinstance(candidates, dict):
        candidates = candidates.get("questions", [])
    if not isinstance(candidates, list):
        return []

    validated = []
    seen_texts = set()
    for question in candidates:
        if not isinstance(question, dict):
            continue
        question_text = question.get("question")
        options = question.get("options")
        answer = question.get("answer")
        if (
            not isinstance(question_text, str)
            or not question_text.strip()
            or not isinstance(options, list)
            or len(options) != 4
            or not all(isinstance(option, str) and option.strip() for option in options)
            or not isinstance(answer, str)
        ):
            continue

        question_text = " ".join(question_text.split())
        options = [option.strip() for option in options]
        answer = answer.strip()
        if answer not in options:
            continue

        text_key = question_text.casefold()
        if text_key in seen_texts:
            continue
        seen_texts.add(text_key)
        validated.append(
            {
                "question": question_text,
                "options": options,
                "answer": answer,
            }
        )
    return validated


def get_offline_fallback_questions(category, subcategory, difficulty, count, start_idx=1):
    """
    Generate distinct, subject-specific fallback quiz questions offline.
    """
    questions = []
    sample_topics = {
        "Mathematics": [
            (
                "What is the value of Pi rounded to two decimal places?",
                ["3.14", "3.16", "3.12", "3.18"],
                "3.14",
            ),
            ("What is the square root of 144?", ["12", "14", "10", "16"], "12"),
            (
                "What is the sum of interior angles in a triangle?",
                ["180 degrees", "360 degrees", "90 degrees", "270 degrees"],
                "180 degrees",
            ),
            ("Solve for x: 3x - 5 = 10", ["5", "3", "4", "6"], "5"),
            ("What is 7 multiplied by 8?", ["56", "54", "48", "64"], "56"),
            (
                "What is the Pythagorean theorem formula for a right triangle?",
                ["a^2 + b^2 = c^2", "a + b = c", "a * b = c", "a^2 - b^2 = c^2"],
                "a^2 + b^2 = c^2",
            ),
            ("What is the median of [2, 5, 7, 10, 12]?", ["7", "5", "8", "6"], "7"),
            ("What is 2 raised to the power of 5?", ["32", "16", "64", "25"], "32"),
            (
                "What is the area formula for a circle with radius r?",
                ["πr²", "2πr", "πr", "4πr²"],
                "πr²",
            ),
            ("What is 15% of 200?", ["30", "25", "35", "20"], "30"),
        ],
        "History": [
            ("In which year did World War II end?", ["1945", "1939", "1918", "1950"], "1945"),
            (
                "Who was the first President of the United States?",
                ["George Washington", "Thomas Jefferson", "Abraham Lincoln", "John Adams"],
                "George Washington",
            ),
            (
                "Which ancient empire constructed the Colosseum in Rome?",
                ["Roman Empire", "Ottoman Empire", "Byzantine Empire", "Greek Empire"],
                "Roman Empire",
            ),
            (
                "In which year did the French Revolution begin?",
                ["1789", "1776", "1804", "1815"],
                "1789",
            ),
            (
                "Who wrote the Declaration of Independence?",
                [
                    "Thomas Jefferson",
                    "Benjamin Franklin",
                    "Alexander Hamilton",
                    "George Washington",
                ],
                "Thomas Jefferson",
            ),
            (
                "Which ancient civilization built the Pyramids of Giza?",
                ["Ancient Egyptians", "Mayans", "Babylonians", "Persians"],
                "Ancient Egyptians",
            ),
            (
                "Which Treaty officially ended World War I in 1919?",
                ["Treaty of Versailles", "Treaty of Paris", "Treaty of Ghent", "Treaty of Utrecht"],
                "Treaty of Versailles",
            ),
            (
                "Who was the British Prime Minister during most of World War II?",
                ["Winston Churchill", "Neville Chamberlain", "Clement Attlee", "Harold Macmillan"],
                "Winston Churchill",
            ),
        ],
        "Physics": [
            ("What is the SI unit of force?", ["Newton", "Joule", "Watt", "Pascal"], "Newton"),
            (
                "How is average speed calculated?",
                [
                    "Distance divided by time",
                    "Time divided by distance",
                    "Mass times speed",
                    "Force divided by area",
                ],
                "Distance divided by time",
            ),
            (
                "What is the SI unit of electric current?",
                ["Ampere", "Volt", "Ohm", "Watt"],
                "Ampere",
            ),
            (
                "Which kind of energy does a moving object have?",
                ["Kinetic energy", "Chemical energy", "Nuclear energy", "Potential energy only"],
                "Kinetic energy",
            ),
            (
                "What force keeps planets in orbit around the Sun?",
                ["Gravity", "Friction", "Magnetism", "Buoyancy"],
                "Gravity",
            ),
            (
                "In which medium does light travel fastest?",
                ["Vacuum", "Water", "Glass", "Air"],
                "Vacuum",
            ),
            (
                "What is the SI unit of power?",
                ["Watt", "Joule", "Newton", "Coulomb"],
                "Watt",
            ),
            (
                "What force opposes motion between two surfaces in contact?",
                ["Friction", "Gravity", "Thrust", "Tension"],
                "Friction",
            ),
            (
                "What is the approximate acceleration due to gravity near Earth's surface?",
                ["9.8 m/s²", "3.0 m/s²", "15 m/s²", "1.6 m/s²"],
                "9.8 m/s²",
            ),
            (
                "Which simple machine is a rigid bar that turns around a fixed point?",
                ["Lever", "Pulley", "Screw", "Wedge"],
                "Lever",
            ),
        ],
        "Computer Science": [
            (
                "What is the primary function of an Operating System?",
                [
                    "Manage system resources and hardware",
                    "Design web pages",
                    "Compile Python code",
                    "Perform database queries",
                ],
                "Manage system resources and hardware",
            ),
            (
                "Which data structure operates on a First In, First Out (FIFO) basis?",
                ["Queue", "Stack", "Tree", "Graph"],
                "Queue",
            ),
            (
                "What does CPU stand for?",
                [
                    "Central Processing Unit",
                    "Central Power Unit",
                    "Computer Processing Utility",
                    "Control Program Unit",
                ],
                "Central Processing Unit",
            ),
            (
                "Which sorting algorithm has a worst-case time complexity of O(n^2)?",
                ["Bubble Sort", "Merge Sort", "Quick Sort", "Heap Sort"],
                "Bubble Sort",
            ),
            (
                "What is the main purpose of an IP address?",
                [
                    "Identify devices on a network",
                    "Store local files",
                    "Encrypt password hashes",
                    "Speed up CPU clock",
                ],
                "Identify devices on a network",
            ),
            (
                "Which data structure follows the Last In, First Out (LIFO) rule?",
                ["Stack", "Queue", "Tree", "Graph"],
                "Stack",
            ),
            (
                "What does HTML stand for?",
                [
                    "HyperText Markup Language",
                    "HighText Machine Language",
                    "Hyperlink and Text Management Language",
                    "Home Tool Markup Language",
                ],
                "HyperText Markup Language",
            ),
            (
                "Which language is commonly used to query relational databases?",
                ["SQL", "HTML", "CSS", "XML"],
                "SQL",
            ),
            (
                "What is the binary representation of the decimal number 10?",
                ["1010", "1001", "1100", "1110"],
                "1010",
            ),
            (
                "What does a compiler do?",
                [
                    "Translates source code into another code form",
                    "Stores files permanently",
                    "Connects a computer to Wi-Fi",
                    "Displays images on a monitor",
                ],
                "Translates source code into another code form",
            ),
            (
                "Which protocol is commonly used to load web pages securely?",
                ["HTTPS", "FTP", "SMTP", "Telnet"],
                "HTTPS",
            ),
            (
                "What is an algorithm?",
                [
                    "A sequence of steps for solving a problem",
                    "A computer's physical memory",
                    "A type of network cable",
                    "A programming language keyword",
                ],
                "A sequence of steps for solving a problem",
            ),
        ],
        "Artificial Intelligence": [
            (
                "What is the main goal of Machine Learning?",
                [
                    "Learn patterns from data to make predictions",
                    "Manually code IF-ELSE logic",
                    "Build faster computer hardware",
                    "Create database tables",
                ],
                "Learn patterns from data to make predictions",
            ),
            (
                "Which neural network architecture is widely used for computer vision tasks?",
                [
                    "Convolutional Neural Network (CNN)",
                    "Recurrent Neural Network (RNN)",
                    "Multilayer Perceptron (MLP)",
                    "Transformer",
                ],
                "Convolutional Neural Network (CNN)",
            ),
            (
                "What is Supervised Learning?",
                [
                    "Training with labeled input-output pairs",
                    "Training without target labels",
                    "Learning via trial and error rewards",
                    "Clustering raw data",
                ],
                "Training with labeled input-output pairs",
            ),
            (
                "Which evaluation metric measures the ratio of true positives to all positive predictions?",
                ["Precision", "Recall", "Accuracy", "F1 Score"],
                "Precision",
            ),
            (
                "What does NLP stand for in AI?",
                [
                    "Natural Language Processing",
                    "Neural Language Parsing",
                    "Network Logic Protocol",
                    "Numerical Linear Programming",
                ],
                "Natural Language Processing",
            ),
        ],
        "Python Programming": [
            (
                "Which keyword is used to define a function in Python?",
                ["def", "function", "fn", "define"],
                "def",
            ),
            (
                "What data type is returned by the range() function in Python 3?",
                ["range object", "list", "tuple", "set"],
                "range object",
            ),
            ("How do you start a single-line comment in Python?", ["#", "//", "/*", "--"], "#"),
            (
                "Which built-in method adds an element to the end of a list?",
                ["append()", "add()", "insert()", "push()"],
                "append()",
            ),
            (
                "What is the output of print(type([])) in Python?",
                ["<class 'list'>", "<class 'array'>", "<class 'tuple'>", "<class 'dict'>"],
                "<class 'list'>",
            ),
        ],
    }

    subcat_samples = sample_topics.get(subcategory, [])
    start = max(0, start_idx - 1)
    for q_text, opts, ans in subcat_samples[start : start + count]:
        questions.append(
            {
                "question": q_text,
                "options": opts,
                "answer": ans,
            }
        )

    return questions


def generate_questions(
    category,
    subcategory,
    difficulty,
    num_questions,
    max_retries=2,
):
    """Generate unique questions using the configured provider and local fallbacks."""
    if not isinstance(num_questions, int) or not 1 <= num_questions <= 50:
        return []

    provider = getattr(settings, "AI_PROVIDER", "openai").strip().lower()
    api_key = getattr(settings, "OPENAI_API_KEY", "")
    prompt = f"""
Generate {num_questions} distinct multiple-choice quiz questions.

Category: {category}
Subcategory: {subcategory}
Difficulty: {difficulty}

Each question must have four text options and exactly one correct answer that
matches an option. Do not repeat question text. Return a JSON object with a
"questions" array; each item has question, options, and answer. Keep question
stems and options concise.
"""

    provider_questions = []
    if provider == "ollama":
        try:
            content = ollama_chat_completion(
                [
                    {
                        "role": "system",
                        "content": "You write clear, accurate multiple-choice quiz questions.",
                    },
                    {"role": "user", "content": prompt},
                ],
                output_schema="json",
                temperature=0.2,
                max_tokens=max(1400, num_questions * 180),
            )
            provider_questions = _validate_unique_questions(parse_ai_response_safely(content))
            if len(provider_questions) >= num_questions:
                logger.info("Ollama generated %s unique quiz question(s).", len(provider_questions))
                return provider_questions[:num_questions]
            logger.warning(
                "Ollama returned %s unique question(s) for a request of %s; using local fallbacks.",
                len(provider_questions),
                num_questions,
            )
        except Exception as error:
            logger.warning("Ollama question generation failed (%s).", type(error).__name__)
    elif provider == "openai" and api_key:
        for attempt_number in range(1, max(1, max_retries) + 1):
            try:
                client = OpenAI(api_key=api_key, timeout=20.0, max_retries=0)
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a quiz question generator."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.7,
                    max_tokens=1400,
                )
                content = response.choices[0].message.content or ""
                validated = _validate_unique_questions(parse_ai_response_safely(content))
                if len(validated) >= num_questions:
                    logger.info("Generated %s unique quiz question(s).", len(validated))
                    return validated[:num_questions]
                if len(validated) > len(provider_questions):
                    provider_questions = validated
                logger.warning(
                    "Question provider returned %s unique question(s) on attempt %s.",
                    len(validated),
                    attempt_number,
                )
            except Exception as error:
                logger.warning(
                    "Question generation attempt %s failed (%s).",
                    attempt_number,
                    type(error).__name__,
                )
    elif provider == "openai":
        logger.info("OPENAI_API_KEY is unset; using saved or offline questions.")
    elif provider != "ollama" and provider != "offline":
        logger.warning("Unknown AI_PROVIDER %r; using saved or offline questions.", provider)

    results = []
    seen_texts = set()

    def add_unique(question):
        key = " ".join(question["question"].split()).casefold()
        if key not in seen_texts:
            seen_texts.add(key)
            results.append(question)

    for question in provider_questions:
        add_unique(question)
        if len(results) == num_questions:
            return results

    try:
        existing_questions = AIQuestion.objects.filter(
            category=category,
            subcategory=subcategory,
            difficulty=difficulty,
        ).order_by("pk")
        for item in existing_questions.iterator():
            candidate = _validate_unique_questions(
                [
                    {
                        "question": item.question_text,
                        "options": item.options,
                        "answer": item.answer,
                    }
                ]
            )
            if candidate:
                add_unique(candidate[0])
            if len(results) == num_questions:
                return results
    except Exception as error:
        logger.warning("Question database fallback failed (%s).", type(error).__name__)

    for question in get_offline_fallback_questions(
        category,
        subcategory,
        difficulty,
        num_questions,
    ):
        add_unique(question)
        if len(results) == num_questions:
            break
    return results[:num_questions]


# ------------------------------------------------------------------
# OPTIONAL UTILITY (kept for safety / future use)
# ------------------------------------------------------------------


def parse_ai_response_safely(response_text):
    """
    Safely parse AI response that might contain markdown formatting.
    """
    try:
        if response_text.startswith("```"):
            response_text = response_text.replace("```json", "").replace("```", "").strip()

        return json.loads(response_text)

    except json.JSONDecodeError:
        logger.warning("AI response was not valid JSON.")
        return []
