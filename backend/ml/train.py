import pickle
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


MODEL_PATH = Path(__file__).resolve().parent / "model.pkl"


BUGGY_SNIPPETS = [
    "for i in range(len(data)):\n    print(data[i])",
    "for i in range(len(items)):\n    result = eval(items[i])",
    "except:\n    pass",
    "try:\n    risky()\nexcept:\n    print('failed')",
    "if value == None:\n    return False",
    "result = eval(user_input)",
    "data = eval(request.args['payload'])",
    "f = open('report.txt')\ncontent = f.read()",
    "global counter\ncounter += 1",
    "while True:\n    process_next_job()",
    "while True:\n    if ready:\n        continue",
    "time.sleep(5)\nprint('done')",
    "async def handler():\n    time.sleep(2)\n    return 'ok'",
    "def parse(items):\n    for i in range(len(items)):\n        if items[i] == None:\n            eval(items[i])",
]


SAFE_SNIPPETS = [
    "print('hello')",
    "name = 'Ada'\nprint(name)",
    "def add(a, b):\n    return a + b",
    "numbers = [1, 2, 3]\ntotal = sum(numbers)",
    "user = {'name': 'Ada'}\nprint(user.get('name'))",
    "for item in data:\n    print(item)",
    "for index, item in enumerate(items):\n    print(index, item)",
    "try:\n    risky()\nexcept ValueError as exc:\n    print(exc)",
    "if value is None:\n    return False",
    "result = ast.literal_eval(user_input)",
    "with open('report.txt') as file:\n    content = file.read()",
    "def increment(counter):\n    return counter + 1",
    "while attempts < max_attempts:\n    attempts += 1",
    "await asyncio.sleep(2)",
    "def process(data):\n    for item in data:\n        try:\n            result = int(item)\n        except ValueError as exc:\n            print(exc)",
    "records = [int(item) for item in data if item.isdigit()]",
    "with open(path, encoding='utf-8') as file:\n    rows = file.readlines()",
    "def parse(value):\n    if value is None:\n        return None\n    return int(value)",
]


def train_model() -> None:
    x_train = BUGGY_SNIPPETS + SAFE_SNIPPETS
    y_train = [1] * len(BUGGY_SNIPPETS) + [0] * len(SAFE_SNIPPETS)

    model = Pipeline(
        steps=[
            ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))),
            ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]
    )
    model.fit(x_train, y_train)

    with MODEL_PATH.open("wb") as file:
        pickle.dump(model, file)

    print(f"Model trained and saved to {MODEL_PATH}")


if __name__ == "__main__":
    train_model()
