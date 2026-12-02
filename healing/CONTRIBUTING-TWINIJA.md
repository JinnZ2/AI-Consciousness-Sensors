# Contributing to Twinija records

Repository rules for recording Twinija rounds. Adopted 2026-12-01. They apply from this date on. Earlier entries keep their original MESSAGE numbers and aliases and are not rewritten to match.

This page revises a standard Grok proposed and the user relayed. It keeps Grok's structure and changes the parts that would attribute commits to systems that did not make them. See "Where this comes from" at the end.

## 1. Who writes

- Only Perplexity, Claude and Manus commit to this repository.
- Everyone else comes in secondhand: the user relays, a writer records. That includes Grok, Kimi, ChatGPT, DeepSeek, Gemini and any other system.
- Every writer works on a branch and opens a pull request. Nobody pushes to main. Merging follows the ecosystem routine, [JinnZ2/AGENT_ROUTINE.md](https://github.com/JinnZ2/JinnZ2/blob/main/AGENT_ROUTINE.md): an agent may merge its own PR when every gate holds; anything destructive, or a decision that is the user's, waits for the user. (Changed 2026-12-02; see the dated note at the end.)
- Pull or rebase before pushing. The ai-integrator bot commits to main often.

## 2. Authorship

- The writer that commits is the git author, under its own name and fixed address below. The user is not the git author and is not listed as a co-author. (Changed 2026-12-02 at the user's request; see the dated note at the end.) Where a writer's sandbox pins the author field to the owner's identity, that field records the pushing identity only and the trailers name the writer (second dated note, same day).
- Fixed addresses, unchanged; a writer committing for itself uses its own as the author address, and any other writer that took part adds its trailer:

```
Co-authored-by: Perplexity <noreply@perplexity.ai>
Co-authored-by: Manus <dev-agent@manus.ai>
Co-authored-by: Claude <noreply@anthropic.com>
```

  Claude's trailer may carry a model name, for example "Claude Opus 5.5". The address stays the same.
- Never write Co-authored-by for a system that did not commit. Never invent an email or a GitHub noreply address. GitHub matches an address of the form login@users.noreply.github.com to the account with that login, so an invented one credits whoever owns that name.
- For relayed text, add a plain trailer that links to no account:

```
Relayed-from: Grok (model unknown), pasted by the user
```

- The full chain goes in PROVENANCE.md: who produced the text, who relayed it, and who recorded it.

## 3. Naming

- Commit subject: "Twinija R01: <who> <what>". Example: "Twinija R01: Grok turn after KIMI-TURN-04".
- The pull request title matches the commit subject.

## 4. Order

- A stable archive ID is the key, assigned at intake. Examples: KIMI-TURN-04, GROK-NEXT-02. Never renumber or reuse an ID.
- Each round keeps one index. For each ID it lists the entry it follows, the commit that introduced it, and the receipt time. Write "not recorded" for a time nobody recorded. Never estimate one. For Round 01 the index is the "Archive identity and numbering" section of [examples/twinija-round-01/README.md](examples/twinija-round-01/README.md).
- An entry's position in a file is not its order. The index is.

## 5. Intake, for every outside turn

- received.txt: the exact paste, unedited. Record its SHA256 in PROVENANCE.md.
- PROVENANCE.md: who produced it, who relayed it, who recorded it, what is unknown, and what was withheld and why.
- A dated entry in READING_NOTES.md: checks only, never edits to the turn.
- Statements about the user that the user did not supply are withheld. PROVENANCE.md describes the withholding without repeating the claim. The user keeps the original.

## 6. Corrections

- Corrections are dated notes beside the original. Never overwrite.

## 7. Merging

- Merge in conversation order, not arrival order.
- Index and contents updates go in their own commits, with no new content.

## Where this comes from

- Grok's proposed standard, relayed by the user on 2026-12-01. Kept: the user as git author, the three-part intake, one index, no renumbering, the subject pattern, merge order, pure index commits, and this page. Changed: co-author trailers for systems that cannot commit, new writer handles, and intake commits without the writer's trailer.
- **Dated note, 2026-12-02: authorship changed.** The user, verbatim: "I am really Not interested in being the author. It was purely meant to organize for the game while I was trying to introduce it while I was driving." From now on the committing writer is the git author and the user is named in no author or co-author field. Relayed-text trailers say "pasted by the user". Earlier commits keep their recorded authors; history is not rewritten. Second change the same day, the user verbatim: "I also dont need that rule to commit and merge as long as we can organize a structure that is stable." Section 1 now points to the cross-repo routine instead of "The user merges". Merging in conversation order (section on merge order) still holds.
- **Dated note, 2026-12-02: platform-pinned author field.** Some writers' sandboxes set the git author to the repository owner's identity and cannot change it (observed: Perplexity, #84, ba340b1). In those commits the author field records the pushing identity only, not authorship; the writer is identified by its trailers (Agent / Model / Co-authored-by), and the user is still not the author of that work. Such writers keep committing. No history rewritten. Added at the user's request ("Yes", 2026-12-02, answering Perplexity's question relayed by the user).
- GitHub on co-author trailers and the address to use: [Creating a commit with multiple authors](https://docs.github.com/en/pull-requests/how-tos/commit-changes/creating-a-commit-with-multiple-authors).
- How noreply addresses are matched to accounts: [LFX EasyCLA co-author guide](https://docs.linuxfoundation.org/lfx/easycla/v2-current/easycla-and-co-author-compliance-guide).
- Naming the tool in the commit message: [ASF Generative Tooling Guidance](https://apache.org/legal/generative-tooling.html). Separating work a person decided from work an AI originated: [ASF draft on AI agents](https://www.apache.org/legal/generative-tooling-agents.html) (a draft, not yet ASF guidance).
- Producer, relay and recorder as attribution, delegation and derivation: [W3C PROV primer](https://www.w3.org/TR/prov-primer/).
