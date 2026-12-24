import json
import threading

from search_flow import build_search_graph
from pathlib import Path

from langchain_core.tools import tool
from langchain_chroma import Chroma
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.retrievers import BM25Retriever
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

DOCUMENTS = Path(__file__).resolve().parent / "documents"
EMBEDDING_MODEL = "text-embedding-3-small"
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"


def load_chunks(directory=DOCUMENTS):
    """PDF 페이지를 청크로 나누고 출처·페이지·청크 ID를 붙인다."""
    # TODO(Q1): PDF를 페이지별로 읽고 청크를 나눈 뒤 source, page, chunk_id를 채운다.
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = []

    for path in sorted(Path(directory).glob("*.pdf")):
        loader = PyPDFLoader(path)
        pages = loader.load()
        split_pages = splitter.split_documents(pages)
        for chunk in split_pages:
            chunk.metadata["source"] = path.name
            chunk.metadata["page"] = chunk.metadata["page"] + 1
            chunk.metadata["chunk_id"] = path.name + "-" + str(len(chunks))
            chunks.append(chunk)

    return chunks


def build_index(directory=DOCUMENTS, embeddings=None):
    chunks = load_chunks(directory)
    ids = [doc.metadata["chunk_id"] for doc in chunks]
    vector = Chroma.from_documents(
        chunks, embedding=embeddings if embeddings is not None else OpenAIEmbeddings(model=EMBEDDING_MODEL),
        ids=ids, collection_name="course_v2",
    )
    keyword = BM25Retriever.from_documents(chunks, k=min(6, len(chunks)))
    return vector.as_retriever(search_kwargs={"k": min(6, len(chunks))}), keyword


def hybrid_search(query, vector, keyword):
    """두 순위를 역순위 점수로 합치고 청크 ID 기준 중복을 제거한다."""
    # TODO(Q2): 두 검색기의 결과를 청크 ID로 합치고 순위 점수가 높은 후보를 정렬한다.
    scores = {} # chunk_id -> 점수
    docs = {} # chunk_id -> 청크

    for retriever in [vector, keyword]:
        results = retriever.invoke(query)
        rank = 1
        for doc in results:
            chunk_id = doc.metadata["chunk_id"]
            if chunk_id not in scores:
                scores[chunk_id] = 0
                docs[chunk_id] = doc
            scores[chunk_id] += 1 / (60 + rank)
            rank += 1

    ranked_ids = sorted(scores, key=scores.get, reverse=True)
    return [docs[chunk_id] for chunk_id in ranked_ids] 


def rerank(query, candidates, ranker, limit=3):
    """Cross-Encoder 점수로 재정렬하고 근거와 출처를 반환한다."""
    # TODO(Q3): 질문·청크 쌍을 점수화하고 text, source, page가 담긴 상위 근거를 반환한다.
    if not candidates:
        return []

    # 1. 후보마다 (질문, 본문)을 짝지어 점수를 매긴다
    pairs = []
    for doc in candidates:
        pairs.append((query, doc.page_content))
    scores = ranker.score(pairs)

    # 2. (점수, 청크)로 묶어 점수가 높은 순서로 줄 세운다
    scored = list(zip(scores, candidates))
    scored.sort(key=lambda item: item[0], reverse=True)

    # 3. 상위 limit개만 본문, 파일명, 페이지를 담아 돌려준다
    results = []
    for score, doc in scored[:limit]:
        results.append({
            "text": doc.page_content,
            "source": doc.metadata["source"],
            "page": doc.metadata["page"],
        })
    return results



def build_search_tool(review, directory=DOCUMENTS):
    @tool
    def search_documents(query: str) -> str:
        """프로젝트 PDF에서 정책, 규정, 공략 등의 근거와 페이지를 검색한다."""
        nonlocal index, ranker
        with lock:  # 병렬 첫 검색이 인덱스를 동시에 만들지 않도록 한다.
            if index is None:
                index = build_index(directory)
            if ranker is None:
                ranker = HuggingFaceCrossEncoder(
                    model_name=RERANK_MODEL, model_kwargs={"device": "cpu"}
                )
        vector, keyword = index

        def retrieve(question):
            return rerank(question, hybrid_search(question, vector, keyword), ranker)

        # TODO(Q4): build_search_graph(retrieve, review)를 만들고 invoke 결과의 result를 JSON으로 반환한다.
        # 입력 상태는 original=query, query=query, rewrites=0이다.
        # 검색 → 근거 검토 흐름을 만들어 실행하고, 결과를 JSON 글자로 돌려준다
        graph = build_search_graph(retrieve, review)
        state = graph.invoke({"original": query, "query": query, "rewrites": 0})
        return json.dumps(state["result"], ensure_ascii=False)

    index = ranker = None
    lock = threading.Lock()
    return search_documents
