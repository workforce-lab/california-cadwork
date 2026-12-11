---
name: long-chats
description: "Use whenever a chat may be getting long: many turns, long tool results (a whole web page, file or spreadsheet), or a notice that the chat will be compressed. It says how to estimate the chat's length from the amount of its text, against the point at which the app compresses the chat, and not by the number of turns or tool calls. It says when to tell the user that the chat is long and to recommend a new chat, and when to stop new work and write the prompt for the new chat. The root skill of the repository loads it. When a new chat is recommended, load the prompt-writing skill for the prompt that starts the new chat."
---

# Long chats

v0.10, 11 December 2026

This skill holds the rule for a chat that is getting long.

## What makes a chat long

- The app compresses a chat when the chat's context reaches the compression point. The context is everything the model reads on a request: the instructions (the system prompt, the tool list and the skill list), the user's messages, the agent's replies and tool calls, the tool results, and the agent's thinking. In a chat of 28 November 2026, the instructions alone held about 136,000 tokens before the user's first message.
- The context moves in both directions. A tool result adds as much as it holds: a whole web page, file or spreadsheet adds much, and a folder listing or a short answer adds little. The app can also clear old tool results: on 28 November 2026 a chat fell from 470,938 tokens to 367,071 after a pause of three hours.
- The agent has no token count in view, so its own estimate of a chat is a guess. On 28 November 2026 the agent's estimate of a chat's text, without the instructions, stood near 300,000 tokens when the app compressed that chat.
- The number of tool calls is not a test of closeness to compression, because we use tools by default. Do not judge a chat's length by counting tool calls.

## How long is long

- The window is the context window of the model in use, measured in tokens, the units in which a model counts text. The system prompt names the model, and Anthropic's Help Center gives the models' windows in chat.
- The compression point is the session's auto-compact window times its compaction percent. A cloud session sets the percent itself (Claude Code documentation, "Use Claude Code in the cloud," Manage context). Read both values from the shell with `printenv CLAUDE_AUTOCOMPACT_PCT_OVERRIDE CLAUDE_CODE_AUTO_COMPACT_WINDOW`; when the second is empty, the auto-compact window is the model's window. On 28 November 2026 the percent was 80 and the window 1,000,000 tokens, so the compression point was 800,000 tokens.
- Estimate at the start of each reply that calls tools, then every five requests, and in every request once the chat is long. On 28 November 2026 a chat grew by about 141,000 tokens in five requests and by at least 248,000 tokens in one reply, so one estimate a reply is not enough.
- A chat is long when its context passes 300,000 tokens. In one practitioner's sessions on Opus 5 and Opus 5.5, the share of cases in which one of five rules broke rose from 21 percent just below 300,000 tokens of context to 39 percent above it, while three rules showed no clear change (Moraru, 4 October 2026). Below 300,000 tokens, the chat is not long, however many turns or tool calls it has had.
- The stop line is 650,000 tokens on the numbers of 28 November 2026: it leaves room before compression to write the prompt for the new chat.
- The agent cannot count the context's tokens, so it estimates them at one token per 2.5 characters, counting the instructions it can see and the chat's text. The estimate is no measurement: a chat is long when the estimate passes 300,000 tokens.

## The rule

- When a chat is long, tell the user at once, in a message the user sees in full. In the middle of a reply, send the message with the tool for messages to the user (SendUserMessage in the Claude app), because the user sees only a summary of the text between tool calls. Give the estimate and its line, for example "This chat is long: the estimate puts it at 320,000 tokens, past the line of 300,000." Recommend a new chat for the next piece of work.
- After that message, give the estimate in one line in each reply.
- At the stop line, start no new work. Write the prompt that starts the new chat, and give it to the user.
- Call a chat long only by the estimate, and not on a guess. Below the estimate's line, go on with the work and do not mention the chat's length.
- The compressing pop-up comes too late, and another chat will not review a long chat in full, so a long chat is a record that can no longer be read whole.

## The new chat

- The skill prompt-writing, in the same repository, gives the rules for the prompt that starts the new chat. Load that skill when a new chat is recommended.

## Check before sending

Before sending a reply that called tools, check that the context was estimated at the start of the reply and every five requests after, and in every request once the chat was long. When the estimate has passed its line, check that the user has been told that the chat is long, with the estimate and its line, and that a new chat was recommended. When the context has passed the stop line, check that the reply starts no new work and gives the prompt for the new chat. A rule does not check the reply; this step does.

## The sources named above

- Anthropic, Claude Help Center, "How large is the context window on paid Claude plans?": https://support.claude.com/en/articles/8606394-how-large-is-the-context-window-on-paid-claude-plans
- Anthropic, Claude Help Center, "How do usage and length limits work?": https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work
- Anthropic, Claude Code documentation, "Use Claude Code in the cloud," section Manage context. Read on 28 November 2026. https://code.claude.com/docs/en/claude-code-on-the-web
- Anthropic, Claude Code documentation, "Environment variables," the rows CLAUDE_AUTOCOMPACT_PCT_OVERRIDE and CLAUDE_CODE_AUTO_COMPACT_WINDOW. Read on 28 November 2026. https://code.claude.com/docs/en/env-vars
- Gabriel Moraru, "Opus 5 and the 1M Promise: does Claude stay good over its whole context window?", his blog, 4 October 2026, on his own tests of Opus 5 and Opus 5.5. Read in a search excerpt on 11 December 2026. https://gabrielmoraru.com/opus-5-1m-context-window/
