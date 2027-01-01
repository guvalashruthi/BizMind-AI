
from ollama import Client

MODEL = "bizmind-cpu"

client = Client(
    host="http://127.0.0.1:11434",
    timeout=300.0
)


def ask_llm(question: str) -> str:

    response = client.chat(
        model=MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are BizMind, a professional "
                    "AI business analyst. Provide accurate, "
                    "concise and clear explanations. "
                    "Never invent business data."
                )
            },
            {
                "role": "user",
                "content": question
            }
        ],

        options={
            "temperature": 0.2,
            "num_ctx": 2048,
            "num_predict": 512,
            "num_gpu": 0
        },

        stream=False
    )

    return response.message.content or ""


if __name__ == "__main__":

    question = input("Ask BizMind: ")

    answer = ask_llm(question)

    print("\nBizMind:")
    print(answer)
