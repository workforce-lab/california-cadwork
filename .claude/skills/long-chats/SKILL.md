---
name: long-chats
description: "Use in every chat in which an agent works with a user, from the first reply that calls tools, and whenever a chat may be getting long: many turns, long tool results (a whole web page, file or spreadsheet), or a notice that the chat will be compressed. It says how to measure the chat's context with the meter, the skill explain-usage, against the point at which the app compresses the chat, and not by the number of turns or tool calls or by the agent's estimate of the text. It says when to tell the user that the chat is long and to recommend a new chat, and when to stop new work and write the prompt for the new chat. The working-with-a-user skill depends on it, so load it when that skill is loaded. When a new chat is recommended, load the prompt-writing skill for the prompt that starts the new chat."
---

# Long chats

v0.6, 28 November 2026

This copy of long-chats v0.6 of workforce-lab/cife-research-method-skills writes "the user" where that skill writes "the author".

This skill holds the rule for a chat that is getting long.

## What makes a chat long

- The app compresses a chat when the chat's context reaches the compression point. The context is everything the model reads on a request: the instructions (the system prompt, the tool list and the skill list), the user's messages, the agent's replies and tool calls, the tool results, and the agent's thinking. In a chat of 28 November 2026, the instructions alone held about 136,000 tokens before the user's first message.
- The context moves in both directions. A tool result adds as much as it holds: a whole web page, file or spreadsheet adds much, and a folder listing or a short answer adds little. The app can also clear old tool results: on 28 November 2026 a chat fell from 470,938 tokens to 367,071 after a pause of three hours.
- The agent has no token count in view, so its own estimate of a chat is a guess. On 28 November 2026 the agent's estimate of a chat's text stood near 300,000 tokens when the app compressed that chat.
- The number of tool calls is not a test of closeness to compression, because we use tools by default. Do not judge a chat's length by counting tool calls.

## How long is long

- The window is the context window of the model in use, measured in tokens, the units in which a model counts text. The system prompt names the model, and Anthropic's Help Center gives the models' windows in chat.
- The compression point is the session's auto-compact window times its compaction percent. A cloud session sets the percent itself (Claude Code documentation, "Use Claude Code in the cloud," Manage context). Read both values from the shell with `printenv CLAUDE_AUTOCOMPACT_PCT_OVERRIDE CLAUDE_CODE_AUTO_COMPACT_WINDOW`; when the second is empty, the auto-compact window is the model's window. On 28 November 2026 the percent was 80 and the window 1,000,000 tokens, so the compression point was 800,000 tokens.
- The meter is the skill explain-usage. It returns the session's metered tokens as JSON, counted from the chat's last summary. Call it in two requests in a row, and check that its "requests" count rose by exactly one between the two calls. The context of the second request is the rise, from the first call to the second, in input, cache-write and cache-read tokens, added together. A call of the meter can share a batch with other tool calls. Use the JSON only, and make no chart. Two calls add about 2,000 tokens.
- Measure at the start of each reply that calls tools, then every five requests. Once the chat is long, call the meter in every request, so that each call and the one before it give a measurement. On 28 November 2026 a chat grew by about 141,000 tokens in five requests and by at least 248,000 tokens in one reply, so one measurement a reply is not enough.
- A chat is long when its context passes half the window: 500,000 tokens on a model with a 1M-token window. Half the window leaves 300,000 tokens before a compression point of 800,000, which covers the growth between two measurements. Below half the window, the chat is not long, however many turns or tool calls it has had.
- The stop line is the compression point less 150,000 tokens: 650,000 tokens on the numbers of 28 November 2026. The 150,000 tokens leave room to write the prompt for the new chat.
- Without a meter, estimate the chat's text at one token per 2.5 characters. The estimate is no measurement, so its line is half the estimate that stood when the app compressed a chat on 28 November 2026: without a meter, a chat is long when the estimate passes 150,000 tokens.

## The rule

- When a chat is long, tell the user at once, in a message the user sees in full. In the middle of a reply, send the message with the tool for messages to the user (SendUserMessage in the Claude app), because the user sees only a summary of the text between tool calls. Give the measurement and the compression point, for example "This chat is long: the meter puts it at 520,000 tokens, and the app compresses at 800,000." Recommend a new chat for the next piece of work.
- After that message, give the measurement in one line in each reply.
- At the stop line, start no new work. Write the prompt that starts the new chat, and give it to the user.
- Call a chat long only by the measurement, or, without a meter, by the estimate, and not on a guess. Below half the window, go on with the work and do not mention the chat's length.
- The compressing pop-up comes too late, and another chat will not review a long chat in full, so a long chat is a record that can no longer be read whole.

## The new chat

- The skill prompt-writing, in the same repository, gives the rules for the prompt that starts the new chat. Load that skill when a new chat is recommended.

## Check before sending

Before sending a reply that called tools, check that the meter measured the context in the reply's first two requests and every five requests after them, and in every request once the chat was long. When the context has passed half the window, check that the user has been told that the chat is long, with the measurement and the compression point, and that a new chat was recommended. When the context has passed the stop line, check that the reply starts no new work and gives the prompt for the new chat. A rule does not check the reply; this step does.

## The sources named above

- Anthropic, Claude Help Center, "How large is the context window on paid Claude plans?": https://support.claude.com/en/articles/8606394-how-large-is-the-context-window-on-paid-claude-plans
- Anthropic, Claude Help Center, "How do usage and length limits work?": https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work
- Anthropic, Claude Code documentation, "Use Claude Code in the cloud," section Manage context. Read on 28 November 2026. https://code.claude.com/docs/en/claude-code-on-the-web
- Anthropic, Claude Code documentation, "Environment variables," the rows CLAUDE_AUTOCOMPACT_PCT_OVERRIDE and CLAUDE_CODE_AUTO_COMPACT_WINDOW. Read on 28 November 2026. https://code.claude.com/docs/en/env-vars
