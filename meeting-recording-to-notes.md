# Meeting recording to notes

**Solves:** a recorded meeting or webinar sits in the note-taker app, and the useful part (what was said, what to do with it) never reaches the place you actually work from.

## The problem

Meeting recorders and dictation apps with an MCP connector make the transcript one tool call away. The easy version, "summarise yesterday's meeting into my notes", goes wrong in quiet ways: the agent picks the wrong recording, shows the time in UTC, creates a new page next to an existing one about the same person, fills gaps in a cut-off transcript with what the speaker probably said, and turns every idea into a task on your list.

## The pattern

1. **Find the right recording, with times in your time zone.** Many connectors return UTC; check, and convert before you compare with "yesterday evening". If there are several candidates, or none, ask; do not pick.
2. **Empty is a connector problem first.** If the search returns nothing at all, not even with no filter, reconnect the connector before you say "nothing was recorded". A stale connection is a common cause, and it looks exactly like an empty account.
3. **Find where it belongs before writing.** Search the notes for an existing page about the speaker, the client or the topic and add a dated section there. A new page only when nothing fits, and not under pages you keep only as an archive.
4. **Facts only from the transcript.** Say where the transcript ends if it is cut off. Prices, dates and names that are not in it are left out, not filled in. Quotes short.
5. **Make it useful, not only shorter.** Key ideas, concrete techniques and tools, and "what this means for us" for the projects where it really fits, not for every one.
6. **Action items as a proposal.** List them on the page. They go to the task list only when the person says so.
7. **Link back.** The page gets the recording's link and date; the reply to the person gets the page's link.

## Why this beats the alternatives

- **Versus the recorder's own summary:** it lives in the recorder, in its format, and does not know your projects.
- **Versus pasting the whole transcript into notes:** a two-hour transcript is a page nobody reads twice.
- **Versus auto-creating tasks:** half the "action items" from a webinar are the speaker's sales pitch. A proposal list costs one look; ten unwanted tasks cost a cleanup.

## Where this breaks down

- Recordings with several speakers and no speaker labels: who said what is a guess, so say so or leave it out.
- Very long transcripts may exceed what fits in one pass. Read in parts and keep the parts' boundaries visible.
- It is only as good as the search in step 3. If your notes have three pages for the same client, fix that first.

## Minimal implementation

The recorder's connector (search and read), the notes tool's connector (search, read, update), and a short skill with the seven steps. No shipped code: this pattern is a design note.
