---
name: lexocad-connect-mcp
description: Connects Claude to an open Lexocad window through Lexocad's own MCP connector, and finds what is wrong when the connection fails. Use it whenever the user asks to connect, open or start Lexocad with MCP, when a Lexocad tool answers "Dialogs exist only in the open Lexocad window, not headless", when run_cad_script cannot reach the open model, or when nothing listens on port 8765, even if the user only says "open Lexocad" or a voice transcript of the name, such as "Alexa CAD".
---

# Connect Lexocad's MCP

v0.2, 31 December 2026. The steps worked once, on Windows 10 with Lexocad 31, build 28.0.0.50168.

Two things have to be true, and they fail separately:

1. **The AI app knows the connector.** The Lexocad tools then appear in the chat. They answer even when Lexocad is closed, because the connector runs a hidden, headless Lexocad.
2. **The connector is started in the Lexocad window.** Only then do the tools reach the model the user sees. Opening Lexocad did not start it.

So Lexocad tools in the chat do not show that the open window is connected. Test for that in step 3.

## Steps for the user

1. Open Lexocad.
2. Click the **Ai** icon near the right end of the top toolbar, below the version number. To its right are the undo and redo arrows, the green **?** help icon and the red News bell. The name of the button is MCP Connector. It is not in the list of the Help menu.
3. In the window "Lexocad Python MCP Connector", click **Start**. The window closes, and the connector is on.

The same window has a row of AI apps under "Step 1: Select AI" and says to restart the AI app after selecting one. When the Lexocad tools are already in the chat, skip both: Start alone was enough. The Microsoft 365 Copilot sign-in is not needed for Claude.

## Steps for the agent

If the agent can run commands on the user's computer, do the work instead of asking the user to find the button.

1. Check that Lexocad is open: `Get-Process Lexocad`. If it is not, start `Lexocad.exe` from the `lexocad.x64` folder of the cadwork installation, such as `C:\Program Files\cadwork.dir\EXE_31\lexocad.x64`.
2. Check the port: `Get-NetTCPConnection -LocalPort 8765 -State Listen`. If the Lexocad process owns it, the connector is on. If nothing listens, press the **Ai** icon (MCP Connector), then **Start**. With Windows UI Automation, find the button by its name, "MCP Connector".
3. Test the connection: call `lexocad_function` with the name `list_open_dialogs`. A list, even an empty one, means the window is connected. The error "Dialogs exist only in the open Lexocad window, not headless" means it is not.

When pressing the button by UI Automation, expect the `Invoke` call to time out: it does not return while the connector window is open. The press has still worked. Look for the new window before pressing again. UI Automation listed no controls in that window, so a picture of the window was used to find Start.

## When the Lexocad tools are not in the chat

The AI app does not know the connector yet. Either select the app in the connector window and restart the app, or, for Claude Code, register the connector for every folder:

```powershell
claude mcp add --scope user lexocad -- "C:\Program Files\cadwork.dir\EXE_31\lexocad.x64\lexocad-python-mcp.exe" --port 8765
```

The registration this command is meant to make was in use in the test; the command itself was not run. The path holds the version folder, `EXE_31`, so check it after Lexocad moves to a new version. Start a new session afterward, because the tools load when a session starts.

## Limits

- The connector listened on 127.0.0.1, so it takes connections from the same computer only. A cloud session cannot reach it.
- Whether the connector starts by itself the next time Lexocad opens was not tested. Check the port each time.
