import os
from typing import List, Dict, Any

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_community.llms import FakeListLLM
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document


class RAGPipeline:
    """
    Simple RAG pipeline backed by a ChromaDB vector store.
    """

    def __init__(self, persist_directory: str = "./vector_store") -> None:
        """
        Args:
            persist_directory: Directory where the Chroma collection is stored.
        """
        self.persist_directory = persist_directory
        os.makedirs(self.persist_directory, exist_ok=True)

        # --- Embeddings ---
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if openai_api_key:
            try:
                self.embeddings = OpenAIEmbeddings(openai_api_key=openai_api_key)
                print("Using OpenAI embeddings")
            except Exception as exc:  # pragma: no cover - defensive
                print(f"Error initializing OpenAI embeddings: {exc}")
                print("Falling back to HuggingFace embeddings")
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2"
                )
        else:
            print("Using HuggingFace embeddings (no OPENAI_API_KEY provided)")
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )

        # --- Vector store: Chroma only ---
        self.vectorstore = self._init_chroma()

        # --- LLM ---
        if openai_api_key:
            try:
                self.llm = ChatOpenAI(
                    openai_api_key=openai_api_key,
                    temperature=0,
                    model_name="gpt-3.5-turbo",
                )
                print("Using OpenAI ChatOpenAI LLM")
            except Exception as exc:  # pragma: no cover - defensive
                print(f"Error initializing OpenAI LLM: {exc}")
                print("Falling back to FakeListLLM")
                self.llm = FakeListLLM(
                    responses=[
                        "This is a placeholder response. Please set OPENAI_API_KEY for full functionality."
                    ]
                )
        else:
            print("Using FakeListLLM (no OPENAI_API_KEY provided)")
            self.llm = FakeListLLM(
                responses=[
                    "This is a placeholder response. Please set OPENAI_API_KEY for full functionality."
                ]
            )

        # --- QA chain ---
        self.qa_chain = self._create_qa_chain()

    def _init_chroma(self):
        """Create or load a ChromaDB vector store."""
        try:
            store = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
            )
            print(f"✅ Initialized ChromaDB at {self.persist_directory}")
            return store
        except Exception as exc:  # pragma: no cover - defensive
            raise RuntimeError(f"Could not initialize Chroma vector store: {exc}") from exc

    def _create_qa_chain(self):
        """Create the RetrievalQA chain used to answer questions."""
        prompt_template = """Use the following pieces of context to answer the question at the end.
If you don't know the answer, just say that you don't know – don't make anything up.

Context:
{context}

Question: {question}

Answer:"""

        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"],
        )

        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vectorstore.as_retriever(search_kwargs={"k": 3}),
            chain_type_kwargs={"prompt": prompt},
            return_source_documents=True,
        )

        return qa_chain

    def ask(self, question: str) -> Dict[str, Any]:
        """
        Run the full RAG pipeline for a user question.

        Returns a dict with:
        - answer: model answer as string
        - sources: list of document filenames used
        """
        try:
            result = self.qa_chain.invoke({"query": question})

            # Collect source filenames
            sources: List[str] = []
            for doc in result.get("source_documents", []):
                if hasattr(doc, "metadata") and doc.metadata:
                    source = doc.metadata.get("source") or doc.metadata.get("filename") or ""
                    if source and (os.path.sep in source or "/" in source):
                        source = os.path.basename(source)
                    if source:
                        sources.append(source)

            # De-duplicate while preserving order
            seen = set()
            unique_sources: List[str] = []
            for src in sources:
                if src not in seen:
                    seen.add(src)
                    unique_sources.append(src)

            return {
                "answer": result.get("result", "No answer found"),
                "sources": unique_sources,
            }
        except Exception as exc:  # pragma: no cover - defensive
            print(f"Error in ask(): {exc}")
            return {
                "answer": f"Error processing question: {exc}",
                "sources": [],
            }

    def add_documents(self, texts: List[str], metadatas: List[Dict]) -> None:
        """
        Ingest a batch of text chunks into Chroma.
        """
        documents: List[Document] = [
            Document(page_content=text, metadata=meta)
            for text, meta in zip(texts, metadatas)
        ]

        self.vectorstore.add_documents(documents)
        self.vectorstore.persist()
        print(f"✅ Added {len(documents)} documents to ChromaDB")
