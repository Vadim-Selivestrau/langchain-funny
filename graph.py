from retriever import NotesRetriever
from config import THRESHOLD, NO_ANSWER
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from chain import formatter, template, llm


import argparse


retriever = NotesRetriever()
llm_parser = StrOutputParser()


class GraphState(TypedDict):
    question: str
    # context: str
    answer: str
    docs: list[Document]
    sources: str

def add_docs(state: GraphState):
    docs = retriever.invoke(state["question"])
    return {"docs": docs}


def generate_answer(state: GraphState):
    context = formatter(state["docs"])
    chain = template | llm | llm_parser
    answer = chain.invoke({"question":state["question"], "context": context})
    unique_sources = dict.fromkeys([doc.metadata["source"] for doc in state["docs"]])        
    sources = ""
    for counter, source in enumerate(unique_sources, start = 1):
        sources += f"{counter}. {source}\n"
    return {"answer": answer, "sources": sources}


def is_valid(state: GraphState):
    if state["docs"][0].metadata["score"] < THRESHOLD:
        return False
    return True


def no_answer(state: GraphState):
    return {"answer": NO_ANSWER, "sources": ""}
    


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="+")
    args = parser.parse_args()
    quest = " ".join(args.question)
            
    graph = StateGraph(GraphState)
    
    graph.add_node("add_docs", add_docs)
    graph.add_node("generate_answer", generate_answer)
    graph.add_node("no_answer", no_answer)


    graph.add_edge(START, "add_docs")
    graph.add_conditional_edges(
        "add_docs", 
        is_valid,
        {
            True: "generate_answer",
            False: "no_answer"
        }
    )
    graph.add_edge("generate_answer", END)
    graph.add_edge("no_answer", END)
    
    app = graph.compile()
    
    result = app.invoke({"question": quest})

    print(result["answer"])
    print(result["sources"])