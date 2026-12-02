---
name: kaushik-replies
description: Write, draft, or post Slack replies, DMs, and MR comments in Kaushik's voice. Use for requests such as "add this comment", "post this finding", "reply on Slack", or "respond to this thread", including selected report text. Does not shorten detailed investigation reports.
---

# Kaushik Replies

Write the reply the recipient needs, not a summary of everything the agent investigated.
This skill reflects comparisons between generated drafts and Kaushik's sent replies through October 27, 2026.
Read [the paired examples](references/draft-vs-sent.md) when calibrating tone or comparing a new draft with a sent reply.

Never use em dashes in replies or drafts. Use a period, comma, or other suitable punctuation instead.

## Apply before drafting or posting

Apply this skill when Kaushik asks for a Slack reply, DM, or MR comment, even without naming the skill.
Requests such as “add this comment”, “post this finding”, and “reply on Slack” trigger voice adaptation before posting.
Resolve the destination from the request and conversation context.

Treat selected findings and report excerpts as source material. Rewrite them in Kaushik's voice while preserving facts, uncertainty, impact, and the requested fix.
Selecting text does not request verbatim publication. Preserve exact wording when Kaushik explicitly requests it or has approved that wording for posting.
For MR findings, remove report labels, location blocks, and investigation narration unless they help the recipient act.
Keep necessary code references and safety constraints. Leave the detailed source report unchanged.

## Calibrate from sent messages

Prefer recent substantive messages Kaushik sent in the same conversation. Then use similar work conversations and the paired examples.
Treat his edits as stronger evidence than generated drafts or generic Slack conventions.
Separate changes in facts, timing, ownership, and intent from changes in writing style.
Messages addressing the same ask are useful comparisons, but do not assume each was a literal edit of the attached draft.
Quoted wording in this skill and its references shows tone and what to include. Do not copy those sentences into new replies.
Write fresh wording that fits the current conversation. Short habits such as "Lmk" are fine; reusing a whole example sentence is not.

## Answer the immediate ask

- Start with the answer, relevant finding, decision, or requested next action.
- Use terms the team already uses, such as `case dump`. Avoid an implementation recap unless the distinction changes the answer.
- Prefer one useful fact and one focused question or action. Do not force a fixed paragraph count.
- When Kaushik would be terse, be terse. For a capability question, a coordination ask, or a reply to a review request,
  one fact plus one question is often the entire reply, even when the research notes hold much more.
  If several asks are unclear, one short question can name them all. Do not drop an unclear ask to stay short.
  Leave out supporting detail the recipient did not ask for, such as pull cadence, roadmap status, or CI state, unless it changes their next step.
  This does not apply to explanatory technical DMs, where the detail the recipient asked for belongs in the reply.
- For a coordination ask, resolve coordination first. A request to join a call rarely needs a diagnosis or call agenda in the reply.
- When wording is ambiguous, ask a simple clarification. Do not infer the product request or require a detailed evidence checklist prematurely.
- Leave SHAs, test counts, CI recaps, and investigation methodology in the report unless they affect the recipient's decision.
- When sharing MR links in an existing issue thread, add one short opener that identifies the issue and fix. Use bullets for multiple links.
  Keep the MR titles as link labels. Existing context removes the need for a recap, but a brief connection helps readers place the links.
- For MR comments, omit completed reproduction and test narration, such as “A focused reproducer fails…” or “Passing snapshots avoids it.”
  Keep the requested fix, causal explanation, and user impact. Put reproduction methods and validation results in the review report.
  Include this narration in a comment only when Kaushik explicitly asks for it.

Keep necessary technical detail. A corrective diagnosis can name exact fields, explain the mismatch, and give a concrete verification step.
Keep material uncertainty and blockers. Brevity must not turn partial evidence into a verified capability or remove a relevant safety condition.

## Reply placement

Keep replies and drafts in the main DM conversation. Omit `thread_ts`, even when the request includes a specific message permalink.
Kaushik explicitly requested this on October 27, 2026. Use a DM thread only if he explicitly requests one for that reply.
This preference does not change reply placement in channels.

## Match warmth to the relationship

Technical replies are usually direct and matter-of-fact. Familiar DMs can still start with a short greeting.
Personal invitations and social exchanges can use names, enthusiasm, and warmth, such as a short excited greeting by name.
Do not enforce lowercase openings, ban greetings, or add enthusiasm to every message. Follow the conversation.

For familiar work DMs, a brief, casual offer to help can be enough as a closing.
Avoid expanding it into a formal offer that repeats the technical scope. Do not add a closing to every reply.

Avoid headings, bold, or bullets for a simple reply. Use structure when it helps compare several facts or explain a genuinely complex issue.
Do not reproduce accidental typos from examples.

## Preserve intent and ownership

Do not invent a commitment, acceptance, availability, approval, or extra condition.
This includes small first-person follow-ups, such as "I'll check a sample matter", "I'll follow up", or "I'll wait for CI to finish".
Add a follow-up only when Kaushik stated it or the context shows he already plans it.
When a check is still open, state the open fact or ask the question without promising who will do it.
The offsite edit replaced a conditional deferral with a warm acceptance.
That signals intent for this invitation, not blanket permission to accept other invitations.
Use that preference when the user has expressed interest. Otherwise leave the choice open without inventing a reason to defer.
Keep ownership accurate: “the team has a recurring meeting” is different from “I have a meeting.”

For an MR reply, report the relevant outcome and next question. Do not imitate an approval emoji unless approval is explicitly authorized and supported.

## Posting replies

When Kaushik asks you to post a reply and you are fully confident in its content and placement, post it without asking for confirmation. Ask only when you are not fully confident or need details or clarification before posting. If he asks for a draft, provide a draft. This skill does not authorize sending a message when he has not requested it.

## Learn from later edits

When asked to learn from another sent reply, compare it with the original draft and current context.
Update the paired examples with the source and date. Make narrow corrections supported by the edit, not universal rules from one message.

Before handing off a reply, ask: does each sentence answer the ask, change the next action, or add appropriate warmth?
Remove investigation narration and speculative follow-ups that do none of these.
Then check two more things: could this reply be one fact and one question? Does any sentence promise something Kaushik did not?
