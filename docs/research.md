# Research — candidate repos evaluated (1 Dec 2026)

Goal: the best **existing, functional, advanced, recruiter-impressive**
RAG / document-intelligence project to adopt and customise — not a basic
tutorial — that can go live quickly on a free tier, under a permissive
license (MIT / Apache-2.0 / BSD, with a real LICENSE file).

Method: web search + reading each repo's GitHub page (file tree, README,
license, stars/commits, stack, deployment). No repo's code was executed
except the chosen base, which was cloned for reference; its notebook was
never run.

## Decision

**Chosen base: Shree Sharma — PDF Knowledge Assistant**
(`Shree-64bits/PDF-RAG-Chatbot`, MIT, commit
`532c6496493b57fccaf3335b14d7fed8fa9f163f`, created 28 Jul 2026, 19 commits).
Closest pipeline match to the Galaxy JD brief (PDF upload → chunking with
overlap → retrieval → Gemini → answers with page citations), permissive
license with a real LICENSE file, and small enough to understand fully.

**Honest caveat, recorded here and in the README:** the original is a
Jupyter notebook, not a deployable app. There was no app code to reuse
verbatim, so the "customisation" necessarily meant rebuilding its pipeline
as a FastAPI service (see ATTRIBUTION.md). That is the necessary adaptation
of this base — not a from-scratch invention of the RAG design, which is
Shree Sharma's.

## Why no fuller repo was adopted instead

Every fuller candidate failed at least one hard constraint:

| Repo | License file? | Stars / commits | Why not adopted |
|---|---|---|---|
| datvodinh/rag-chatbot | Apache-2.0 ✓ | 691 / 147 | Most mature, but local-only: Ollama + Hugging Face models + Ngrok, Gradio, no FastAPI, no page citations. Needs an Ollama daemon and GB-sized model downloads — cannot deploy as one Render free service or go live quickly. |
| shibing624/ChatPDF | Apache-2.0 ✓ | 862 / 131 | Local LLM, CUDA, GraphRAG, Gradio, README largely in Chinese, no FastAPI. Same deploy blocker as above. |
| Ayuxh09/RAG-systems (AdaptiveRAG) | MIT ✓ | 1 / 3 | Advanced on paper (hybrid FAISS+BM25, cross-encoder reranker, Self-RAG, Ollama, FastAPI+Streamlit) but 3 commits, README clone URL is a placeholder (`yourusername`), mixed Next.js files, and sentence-transformers + FAISS + cross-encoder + Ollama cannot fit Render free 512 MB. Not verifiably working. |
| rishi255/askthedocs | Apache-2.0 ✓ | 1 / 12 | CLI only, needs a Weaviate server, no web UI, no deploy path as one service. |
| SUCHET28/rag-chatbot | **No LICENSE file** (MIT badge in README only) | 0 / 15 | Closest functional match (FastAPI + Streamlit + Chroma + Gemini, page citations) — **rejected on license**: a badge is not a license file, so reuse is not safely permitted. Also Gemini-key-required for embeddings (no free offline mode), two services, and a `.env` file is listed in its backend tree. |
| ammara0911/Rag_task | **No LICENSE file** | 0 / 9 | Strong (context-aware memory, multi-doc, FAISS + Gemini + LangChain, Docker) — **rejected on license**. Also two services and Gemini-key-required. |
| ayushagarwal13/research-intelligence-rag | **No license — README says "No license is specified yet"** | 0 / 14 | Hybrid retrieval + reranking + React + FastAPI, but needs Qdrant Cloud + PostgreSQL + Node, LLM provider unclear (Gemini/Groq note). **Rejected on license and on deploy complexity.** |
| ShakilPendhari/rag-pdf-assistant | **No LICENSE file** | 0 / 4 | Streamlit + LangChain + Chroma, Gemini/Ollama/OpenAI. 4 commits, README truncated. **Rejected on license.** |
| bkric15/mychatbot | MIT in README only, **no LICENSE file** | 0 / 8 | Single `app.py`, Streamlit-only, Gemini-only. Too thin to be "advanced/recruiter-impressive". |
| lupinsosecy/RAG-Chat-Bot | **No LICENSE file** | 0 / 2 | FastAPI + Inngest + Qdrant + LlamaIndex + Gemini, 3 terminals to run. **Rejected on license and infra.** |
| Nibras-10/enterprise-hybrid-rag | Not verified | — | Next.js + FastAPI + Pinecone + Cohere rerank + Supabase + Redis. Enterprise-grade but paid services throughout — fails the ₹0 / free-tier constraint. |
| LibreChat-AI/rag-api | MIT ✓ | 928 | A backend library for LibreChat, not a document Q&A app: needs PostgreSQL + pgvector, Voyage + Claude (paid). Not a standalone demo. |

**Bottom line:** no examined repo satisfied *all* of (a) real permissive
LICENSE file, (b) functional advanced app, (c) one Render free service,
(d) works with no paid key, (e) page citations. The licensed advanced repos
are local-LLM systems that cannot go live quickly; the deployable-shaped
repos have no license file. Adopting either group would have violated the
brief. The Shree base + a deployable rebuild is the best compliant option,
and the trade-off is stated here rather than hidden.
