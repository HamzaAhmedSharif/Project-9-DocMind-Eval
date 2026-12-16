# E0 verified facts (2026-12-16, literal outputs)

- HOLD questions: 96 (answerable 84,
  unanswerable 12)
- HOLD key facts (answerable): 85
- Manifest papers: 24
- Control: 12 Transformer questions, 26 key facts, 4 absent
  (frozen P7 copy in evaluation/frozen/)
- E1 fetch probe 2026-12-06: paper 2601.00166 hash + pages match
  manifest exactly; extracted chars 40,880 vs manifest 40,859
  (pypdf drift; chars are a 1% tolerance cross-check, hash/pages
  exact). Full fetch gated behind this lock.
- Notion GitHub Tools Library checked 2026-12-02: RAG_Techniques
  is the technique reference; no RAGAS entry (docs checked live
  at E5).

## ollama list (verbatim)

```
NAME                    ID              SIZE      MODIFIED     
docmind-ft:latest       010fc291783c    3.4 GB    2 weeks ago     
docmind-ft-v2:latest    010fc291783c    3.4 GB    2 weeks ago     
qwen3:8b                500a1f067a9f    5.2 GB    8 weeks ago     
llama3.2:3b             a80c4f17acd5    2.0 GB    4 months ago
```
