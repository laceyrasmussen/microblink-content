# Microblink content

A multi-bot content pipeline run with Claude Code cloud sessions.

- **Strategy bot**: plans topics, writes briefs, starts and manages the sub-bots, reviews their work, and asks you for sign-off.
- **Researcher**: one per piece. Gathers sourced facts and works out what the current top results miss.
- **Writers**: one per content type: listicle, glossary, thought-leadership blog.

See `CLAUDE.md` for the flow and `agents/` for each role's instructions.

## Getting started
1. Fill in `brand/voice.md`.
2. Start a Claude Code cloud session on this repo and say, for example:
   *"You're the Strategy bot. Plan 3 pieces (one of each type) about identity document verification, then run them through the pipeline."*
3. Watch the sub-sessions (tagged `content-pipeline`) in your session list. Approve drafts when the Strategy bot asks.

## Layout
```
agents/      role instructions
templates/   brief, research and per-type draft templates
brand/       voice and approved facts
content/
  pipeline.md   status board
  briefs/  research/  drafts/{listicles,glossary,blog}/  published/
```
