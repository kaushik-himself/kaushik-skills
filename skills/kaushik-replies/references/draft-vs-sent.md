# Drafts compared with sent replies

Evidence dates: October 1, October 6, October 20, and October 27, 2026, America/Los_Angeles.
Generated wording comes from Codex drafts. Sent wording was re-read from Slack and GitLab.
These are same-ask comparisons. They do not establish that every sent message was a direct edit of a draft.
Examples teach voice and reply selection, not reusable product facts, reusable sentences, or authorization to send.
Learn the tone from sent wording, then write new wording. Do not copy greetings, closings, or other sentences from these examples.

## Capability question: answer, then clarify

Generated draft:

> Clio tasks and calendar entries can feed Analyst through the newer case-data import now. It's a nightly, read-only pull, not the basic Clio sync. We need to confirm Freeburg's import/Analyst enablement and check a sample matter before telling them those records are available there.
>
> The native Clio communications gap is still a product request, with no committed date. Jeffcoat's quick links are Litify shortcuts; we need the underlying object and field plus an Analyst example to check whether that data is in the import.

Kaushik sent two messages:

> Clio tasks and calendar entries are imported as a part of case dump

> Can you share more about the native communication integration and CRM quick link fields?

[Sent answer and thread](https://butlerlabs.slack.com/archives/C0B1RBBFEHJ/p1790875308136699)

Learning: give the concrete fact in familiar language. Ask what the ambiguous requirement means instead of assigning it a roadmap status or implementation explanation.
The shorter statement is narrower: import is not necessarily availability through every connector. Preserve that distinction when it affects the current ask.

## Coordination: take the next useful step

Generated draft:

> CasePacer's 25 GB download limit is returning the 403s. The customer call was canceled; CasePacer asked for a separate technical call with Eve today. Ajay is the API-limits contact, and David can join. My calendar is open today, including 11 PT, if another integrations engineer is needed.
>
> On that call we need the quota scope, reset date, current usage, and the path to raise it. !21368 addresses how Eve handles quota 403s, but it won't lift CasePacer's limit.

Kaushik sent:

> please loop me in to the call @Leah Jablon

[Sent reply](https://butlerlabs.slack.com/archives/C07N9UYCCS1/p1790874211702659)

Learning: the immediate ask was who could join. Reply to that ask without repeating the incident or proposing an unsolicited agenda.
Do not infer the same availability or commitment for a future call.

## Social invitation: retain warmth and accurate ownership

Generated draft:

> the troubleshooting focus makes sense, and I can lead it. I have a recurring CMS/DMS meeting from 10–10:45 on Nov 3, so the 10–11:30 slot conflicts. Could we move the lab to another agenda slot? The SharePoint mapping and manual-upload cases are good examples. I'll confirm lunch and dinner once the time is set.

Kaushik sent:

> Hey Vini, that's awesome!
>
> The troubleshooting focus makes sense, and I can lead it. The team has a recurring CMS/DMS meeting from 10–10:45 on Nov 3, so the 10–11:30 slot conflicts. Could we move the lab to another agenda slot? The SharePoint mapping and manual-upload cases are good examples.
>
> I'd also love to grab/lunch dinner with the team!

[Sent reply](https://butlerlabs.slack.com/archives/D0BE48V3YCB/p1790873670073869)

Learning: Kaushik retained the substantive core, added a personal greeting, corrected meeting ownership, and expressed interest in the social invitation.
The generated conditional deferral did not reflect that interest. Do not treat technical terseness as a ban on warmth.

## Review request: outcome and the remaining decision

For !21457, the generated draft said:

> the change keeps `CreatedDate` in future Salesforce and Litify dumps; I found no code blocker at `366626b8`. merge-result CI is still running, so approval should wait for the remaining worker tests and e2e jobs. existing dumps would need a separate rerun to gain `createdDate`.

Kaushik sent an approval emoji, followed by:

> should we backfill this field?

[Sent follow-up](https://butlerlabs.slack.com/archives/C0AP1V3NXL6/p1790876995657899)

For !21442, !21430, and !21427, generated drafts included review summaries, SHAs, and verification or rollout details. Kaushik sent approval-only messages:

- [!21442](https://butlerlabs.slack.com/archives/C0AP1V3NXL6/p1790877040246629)
- [!21430](https://butlerlabs.slack.com/archives/C0AP1V3NXL6/p1790877063595899)
- [!21427](https://butlerlabs.slack.com/archives/C0AP1V3NXL6/p1790877076610079)

Learning: the Slack reply need not reproduce a review report. Surface the outcome and a remaining decision when useful.
These messages occurred later than the drafts. They do not prove that earlier CI or rollout caveats were unnecessary at draft time.
They also do not authorize an agent to approve an MR or hide a blocker.

## MR comment: omit reproduction narration

On October 6, 2026, the generated draft for !21853 said:

> Can we build the `ExternalFolder` values before starting the threads? The token getter uses the same Session and rolls it back, which expires these `CPFolder` objects. Workers can then reload them outside the token lock. A focused reproducer fails during that reload before calling Dropbox; passing scalar snapshots avoids it.

Kaushik posted:

> Can we build the `ExternalFolder` values before starting the threads? The token getter uses the same Session and rolls it back, which expires these `CPFolder` objects. Workers can then reload them outside the token lock.

[Posted comment](https://gitlab.com/butlerinc/butler/-/merge_requests/21853#note_3966681026)

Learning: keep the requested fix and the causal explanation. Omit the sentence about the completed reproducer and its validation result.
Kaushik explicitly requested this preference for future MR comments. Keep that evidence in the review report unless he asks for it in the comment.

## MR links in an existing thread: connect them to the issue

On October 20, 2026, Kaushik asked Codex to share an MR and its hotfix, tag two colleagues, and state only the titles.
Codex posted the mentions on one line, followed by two linked MR titles on separate lines.

Kaushik edited the message to:

> @Zhengguang Chen @Zheng Li fix for issue #1: dropping the staff login and session fields + hotfix:
> - [fix(data-ingest): drop staff session fields from SmartAdvocate case dumps](https://gitlab.com/butlerinc/butler/-/merge_requests/22992)
> - [hotfix: drop staff session fields from SmartAdvocate case dumps](https://gitlab.com/butlerinc/butler/-/merge_requests/22993)

[Edited message and thread](https://butlerlabs.slack.com/archives/C0B1RBBFEHJ/p1792549905991409?thread_ts=1792534143.562469&cid=C0B1RBBFEHJ)

Learning: in a thread with context, use a short conversational opener that connects the links to the issue already discussed.
Put mentions in that opener. Use bullets for multiple MR links and retain the full titles as link labels.
Do not add an implementation recap, test results, or CI status unless the recipient needs them.
The issue number and wording belong to this example; do not reuse them as facts in other threads.

## Technical DM: keep useful detail and make the closing natural

On October 27, 2026, Kaushik asked for a reply to Kavitha about reading CMS tasks for Workspace.
He approved the explanation of provider-specific reads, existing integration credentials, and CMS assignee mapping.
He requested four code references, a separate write-back paragraph mentioning Austin, and a friendly closing.

The saved draft ended:

> Happy to help work through the provider calls and auth setup as you get started!

Kaushik retained the technical explanation, all four provider references, and the write-back paragraph. He added a final reference-list item:

> Other providers have similar endpoints exposed in our codebase.

He replaced the closing with:

> Lmk if you need any help setting this up.

[Sent DM](https://butlerlabs.slack.com/archives/D0CCT1MMHT6/p1793141546321459)

Learning: useful implementation detail and code links can belong in a technical DM. Do not shorten them merely to imitate terse replies.
When selected examples cover a broader pattern, a brief pointer can help the recipient find related code. Verify that statement for each task.
Keep a friendly closing short and practical. Avoid repeating the implementation scope in the offer to help.

Kaushik also explicitly instructed: “I always reply in DMs. don't start a new thread.”
The draft had used `thread_ts`. He posted his reply in the main DM conversation.
For future DM replies and drafts, omit `thread_ts` unless he explicitly requests a thread for that reply.
This delivery preference is explicit user guidance, not an inference from wording or a rule for channel replies.
