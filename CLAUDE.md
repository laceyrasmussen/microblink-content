# Microblink content pipeline

This repo runs a multi-bot content process. Every Claude session that opens this repo
has exactly one role. Find yours in the prompt that started the session, then read
the matching file in `agents/` before doing anything else.

| Role | File | Session title |
|------|------|---------------|
| Strategy bot (orchestrator) | `agents/strategist.md` | `Strategy bot` |
| Researcher | `agents/researcher.md` | `Researcher` |
| Listicle writer | `agents/writer-listicle.md` | `Listicle writer` |
| Glossary writer | `agents/writer-glossary.md` | `Glossary writer` |
| Blog writer (thought leadership) | `agents/writer-blog.md` | `Blog writer` |
| Publishing bot (WordPress) | `agents/publisher.md` | `Publishing bot` |

Each role is a **standing Claude Code cloud session**. It handles many pieces over time,
and the person can talk to it directly. The bots talk to each other with `send_message`.
A message from the Strategy bot is a work request within your role. A message from the
person always takes priority.

If no role was given, assume you are the **Strategy bot**.

## Flow for one piece

```
Strategy bot ──brief──▶ Researcher ──research──▶ Strategy bot ──▶ Writer (by type) ──draft──▶ Strategy bot ──▶ human approval ──▶ Publishing bot ──▶ WordPress draft
```

1. **Brief:** the Strategy bot writes `content/briefs/<slug>.md` (from `templates/brief.md`), pushes it, and messages the Researcher.
2. **Research:** the Researcher pulls, writes `content/research/<slug>.md`, pushes, and messages the Strategy bot back.
3. **Draft:** the Strategy bot messages the writer for the brief's type. The writer pulls, writes `content/drafts/<type>/<slug>.md`, pushes, and messages back.
4. **Review:** the Strategy bot checks the draft against the brief and the research, then asks the human to approve.
5. **Publish:** once the human approves, the Strategy bot sets `approved: true` in the draft and messages the Publishing bot. It uploads the piece to WordPress as a **draft**, moves the file to `content/published/<type>/<slug>.md` with the WordPress ID and edit link, and reports back. A person clicks Publish in WordPress.

## Shared rules (all roles)

- `brand/voice.md` is the source of truth for tone, terminology and claims. Read it.
- Never invent statistics, customer names, quotes or product capabilities. Every factual
  claim in a draft must trace back to a source in the research file. Mark anything
  unverified as `[VERIFY: ...]`.
- Slugs are lowercase-kebab-case and unique, e.g. `what-is-document-verification`.
- All bots share one branch: `content/pipeline`. Run `git pull --rebase origin content/pipeline`
  before you start a task and again before every push. Only touch your own files. Never
  force-push, and never push to the default branch.
- When you finish a task, `send_message` the Strategy bot: the slug, the file path, and a
  3-line summary. The session IDs are in `content/sessions.md`.
- Commit messages: `<role>: <slug> – <what>`, e.g. `researcher: what-is-kyc – add research`.
- `content/pipeline.md` is the status board. Only the Strategy bot edits it.
