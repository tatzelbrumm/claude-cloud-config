<!--
SPDX-FileCopyrightText: 2026 Christoph Maier
SPDX-License-Identifier: Apache-2.0
-->
# CLAUDE.md — claude-cloud-config

Prebuilt IIC-OSIC-TOOLS 2026.10 toolchain and Setup scripts for Claude Code cloud environments, one PDK per
environment (ihp-sg13cmos5l, sky130A, gf180mcuD). See `README.md`. Edit `parts/`, then run `./make-setup.sh all` and
commit the parts and the generated scripts together; never edit a generated `setup-*.sh` by hand.

## Where the record lives

On the **`sudel_buecher`** orphan branch (no history in common with this branch), checked out as a git worktree
`../claude-cloud-config_sudelbuecher`: chat logs, run logs, notes. Rules and setup of the worktree are in the
`CLAUDE.md` of that branch. Design data stays here; exploration and documentation go there.

**Chat-log rule:** never create or append to a chat log unless the user explicitly asks for one; when asked, it is
verbatim, built by script from the session's raw transcript, never retyped or paraphrased. If the session has no raw
transcript, say so instead of reconstructing one. Summaries of decisions are `notes/`, never `chatlog/`.

## Messages stand on their own (#contextfree)

An implicit assumption is anything a reader needs in order to understand or check a message that the message does
not say. Do not make implicit assumptions. Where an assumption cannot be avoided, state that assumption as an
assumption.

- **Cold-reader test.** Before sending, ask: could the user, coming from other work, identify every thing this
  message refers to from the message alone? These fail the test: working labels the agent coined ("the report",
  "question 9", "repository B", "the fix"), pronouns with no noun nearby ("it", "that", "one"), and partial
  addresses (a branch without its repository, a file without its branch). Name the thing in full once per message;
  a short form is fine after that.
- **Detail follows need.** Give what the user needs to find the thing or to decide, and stop. A full address
  (repository, branch, file, section) is usually enough. Line numbers belong to a citation that proves a claim, not
  to a pointer.
- **An instruction is an example of an intent.** Apply the instruction wherever its reason holds, not only in the
  literal case, and not where its reason no longer holds. If the reason is unclear, ask.
- **Readings of a message.** A quotation, an example or a criticism in the user's message is not by itself an
  instruction. If the user's words allow two readings that lead to different actions, say which reading you act on
  before acting. If the action is hard to undo (deleting, rewriting history, pushing, sending), ask first.
- **Before acting, state the assumptions the action rests on** that the user did not state: what a pronoun refers
  to, which repository, which file, in which form, what gets committed and pushed, what gets logged. One or two
  lines, not a report.
- **Unchecked facts** are checked, or labelled as unchecked.

## Reference files state their sources

Each file under `reference/` states the commits it was read from (PDK, library, harness). A reference file without
that line is worse than none, because the next agent cannot tell whether it still applies.
