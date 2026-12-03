@AGENTS.md

## Claude Code specifics
- Use the Write/Edit tools for code; shell heredocs have mangled quotes and backslashes in this project.
- Long checks (Playwright, Pages build polling) can take minutes; give Bash a long timeout.
- The web-fetch agent can't read Fandom wikis (HTTP 402) and won't follow a redirect to another host (pandius.com →
  pandius.ix.iq.pl, the same site); use the built-in browser's `get_page_text` for those.
