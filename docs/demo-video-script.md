# Demo video script — RAG Document Intelligence (2–4 minutes)

Captions on throughout. Record the **deployed** app (live Render URL);
if recording before deploy, say so on screen — do not fake a live URL.
Shruti narrates; keep it conversational, not read word-for-word.

## 0:00–0:20 — Hook (show the UI)

> "This is RAG Document Intelligence. You upload a PDF, ask a question
> in plain English, and it answers by quoting the document — with the page
> number for every claim."

[On screen: the live app homepage, mode badge visible: "extractive
(free, no key needed)".]

## 0:20–1:00 — Upload (show the sample PDF)

> "I'll upload a short guide about RAG itself — three pages. The app
> extracts the text page by page, splits it into chunks of about 800
> characters with overlap, and builds a search index. Three chunks,
> three pages — indexed in seconds."

[On screen: choose `sample-rag-guide.pdf`, click Upload, show the
"Indexed 3 chunks from 3 pages" message.]

## 1:00–2:10 — Ask three questions (show citations)

> "First: what is retrieval-augmented generation?"

[Show the answer quoting the definition, and point at the citation:
"Page 1, relevance 0.425".]

> "Second: how does chunking work? That's answered from page 2."

[Show the page-2 citation.]

> "And the honest part — if I ask something that isn't in the document,
> like the capital of Mars, it says it couldn't find it, instead of
> making something up."

[Show the `found: false` refusal.]

## 2:10–3:00 — How it works (one diagram, no code on screen)

> "Under the hood it's FastAPI, with TF-IDF retrieval — the question and
> every chunk become word-weight vectors, and cosine similarity ranks
> them. By default the answer is extractive: it quotes the document, so
> it can't invent facts. If you add a free Gemini key, it can paraphrase
> the same retrieved context instead. I kept it light on purpose — no
> heavy embedding models — so it runs on Render's free tier."

[On screen: simple architecture diagram — Upload → Chunk → TF-IDF
Retrieve → Quote + Cite.]

## 3:00–3:30 — Close + attribution

> "I customised this from Shree Sharma's open-source RAG project under
> the MIT license, and rebuilt it as a deployable service with tests and
> validation. The code, the live demo and the test report are linked
> below."

[On screen: GitHub repo link + live URL. End card with both links.]

## Shot list (for the editor)

1. Full-screen UI, no browser chrome clutter.
2. Close-up of the citation list (page + score + excerpt).
3. The refusal answer — hold for 3 seconds so viewers can read it.
4. Architecture diagram (static image is fine; do not screen-record code
   scrolling).
5. End card: repo URL + live URL, both clickable in the description.
