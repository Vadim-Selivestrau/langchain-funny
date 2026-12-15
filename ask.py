from ollama import chat
from ollama import ChatResponse
from search import search
import argparse


MODEL = "qwen2.5:1.5b"
THRESHOLD = 0.845
NO_ANSWER = "в заметках ничего не нашлось"
K = 3

def build_context(rows):
    result= ""
    for _, source, content in rows:
        result += source
        result += "\n"
        result += content
        result += "\n\n"
    return result

def ask_model(question, context):
    response: ChatResponse = chat(
        model = MODEL,
        messages=[
            {
                'role': 'system',
                'content': f'отвечай только на основе контекста ниже, если в контексте ответа нет, отвечай {NO_ANSWER}, отвечай по-русски'
            },
            {
                'role': 'user',
                'content': f"Контекст для вопроса: {context}. Вопрос: {question}",
            },
        ],
        options={
            'temperature': 0.2
        }

    )
    return response.message.content

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="+")
    args = parser.parse_args()
    quest = " ".join(args.question)
    rows = search(quest, K)
    if rows[0][0] < THRESHOLD:
        print(NO_ANSWER)
    else:
        context = build_context(rows)
        print(ask_model(quest,context))
        sources = [source for _, source, _ in rows]
        print([f"{source}\n" for source in set(sources)])
