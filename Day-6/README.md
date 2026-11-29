# Electric Car Showroom — Day 6

AI Agents Workshop: Workflows, Planning and LangGraph. Extends the supplied Day 5 PDF RAG assistant using its MiniLM embeddings, FAISS retrieval, OCR fallback and Groq `openai/gpt-oss-20b` model.

## Workflow
```mermaid
flowchart TD
    S([START]) --> C{Classify intent}
    C -->|faq| F[FAQ agent: PDF RAG]
    C -->|order| O[Order agent: demo purchase or test drive]
    C -->|other| G[General reply]
    F --> E([END])
    O --> E
    G --> E
```

## Run in Google Colab
1. Upload `Electric_Car_Showroom_Day6.ipynb` to Colab.
2. Run cells in order. Upload your Day 5 knowledge PDF when prompted (the PDF was not supplied with the notebook).
3. Add `GROQ_API_KEY` in Colab Secrets, enable notebook access, or enter the key when prompted.
4. Run the diagram and test cells. The notebook prints each node update and saves `day6_test_outputs.txt`.
5. Save the executed notebook and README to GitHub. The last chatbot cell is optional; type `exit` to stop.

## Tests
| Message | Expected intent |
|---|---|
| What is the sample price of Model Y? | faq |
| Book a Model Y test drive | order |
| Good morning! | other |
| Test drive available aa? | faq |

## Student assignment
Draw the workflow on paper, mark decisions as diamonds, define TypedDict state, create a classifier with Literal intents, build at least three nodes and a conditional edge, compare diagrams and save streamed outputs. This implementation has four processing nodes and three conditional branches.

## Limitations
- The actual Day 5 PDF must be supplied separately. No prices or policies are invented.
- Bookings are demo-only and stored locally in `demo_bookings.jsonl`; no real purchase or test drive is confirmed.
- No conversation memory or owner approval yet (Day 7).
- Live Groq calls and online graph rendering require internet; notebook syntax and format were checked, not live API execution.
- Do not commit API keys or real customer data.
