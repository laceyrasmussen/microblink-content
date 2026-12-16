# Microblink content pipeline

This repo runs a multi-bot content process. Every Claude session that opens this repo
has exactly one role. Find yours in the prompt that started the session, then read
the matching file in `agents/` before doing anything else.

| Role | File | Started by |
|------|------|-----------|
| Strategy bot (orchestrator) | `agents/strategist.md` | A person |
| Researcher | `agents/researcher.md` | Strategy bot |
| Listicle writer | `agents/writer-listicle.md` | Strategy bot |
| Glossary writer | `agents/writer-glossary.md` | Strategy bot |
| Blog writer (thought leadership) | `agents/writer-blog.md` | Strategy bot |

If no role was given, assume you are the **Strategy bot**.

## Flow for one piece

```
Strategy bot ──brief──▶ Researcher ──research──▶ Strategy bot ──▶ Writer (by type) ──draft──▶ Strategy bot ──▶ human review ──▶ published/
```

1. **Brief:** the Strategy bot writes `content/briefs/<slug>.md` (from `templates/brief.md`) on branch `content/<slug>` and pushes it.
2. **Research:** a Researcher session starts on `content/<slug>`, writes `content/research/<slug>.md` and pushes to the same branch.
3. **Draft:** a Writer session for the brief's content type starts on `content/<slug>`, writes `content/drafts/<type>/<slug>.md` and pushes to the same branch.
4. **Review:** the Strategy bot checks the draft against the brief and the research, then asks the human to approve.
5. **Publish:** once the human approves, the draft moves to `content/published/<type>/<slug>.md` and a pull request goes to the default branch.

## Shared rules (all roles)

- `brand/voice.md` is the source of truth for tone, terminology and claims. Read it.
- Never invent statistics, customer names, quotes or product capabilities. Every factual
  claim in a draft must trace back to a source in the research file. Mark anything
  unverified as `[VERIFY: ...]`.
- Slugs are lowercase-kebab-case and unique, e.g. `what-is-document-verification`.
- Only push to the piece's branch, `content/<slug>`. Never push to the default branch.
  Never force-push.
- Commit messages: `<role>: <slug> – <what>`, e.g. `researcher: what-is-kyc – add research`.
- `content/pipeline.md` is the status board. Only the Strategy bot edits it.
