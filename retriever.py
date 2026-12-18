from langchain_core.retrievers import BaseRetriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from search import search


class NotesRetriever(BaseRetriever):
    k: int = 3


    def _get_relevant_documents(
            self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        search_result = search(query, self.k)
        answer = []
        for i in range(self.k):
            score, source, content = search_result[i]
            doc = Document(page_content=content, metadata={"source":source, "score":score})
            answer.append(doc)
        return answer


if __name__ == "__main__":
    retriever = NotesRetriever()
    docs = retriever.invoke("чем triton отличается от tensorrt")
    print(docs)