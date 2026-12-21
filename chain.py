import argparse
from retriever import NotesRetriever
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama.chat_models import ChatOllama
from langchain_core.output_parsers import StrOutputParser


THRESHOLD = 0.845
NO_ANSWER = "в заметках ничего не нашлось"
llm = ChatOllama(
    model="qwen2.5:1.5b", 
    temperature=0.2,
    num_predict=500,
    num_ctx=4000,
)


template = ChatPromptTemplate(
    [
        ("system", f"отвечай только на основе контекста ниже, отвечай по-русски, если ответа нет отвечай {NO_ANSWER}."),
        ("user", "Контекст для вопроса: {context}. Вопрос: {question}"),
    ]
)



def formatter(documents):
    context = ""
    for i, doc in enumerate(documents, start=1):
        context += f"{i}. "
        context += doc.metadata["source"]
        context += "\n"
        context += doc.page_content
        context += "\n\n"
    return context
    


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="+")
    args = parser.parse_args()
    quest = " ".join(args.question)
    retriever = NotesRetriever()
    docs = retriever.invoke(quest)
    llm_parser = StrOutputParser()
    if not docs or docs[0].metadata["score"] < THRESHOLD:
        print(NO_ANSWER)
    else:
        context = formatter(docs)
        chain = template | llm | llm_parser
        result = chain.invoke({"question":quest, "context": context})
        print(result)
        unique_sources = dict.fromkeys([doc.metadata["source"] for doc in docs])
        result = ""        
        for counter, source in enumerate(unique_sources, start= 1):
            result += f"{counter}. {source} \n"
        print(result)
#        print([f"Source: {source}\n" for source in set([doc.metadata["source"] for doc in docs])])
