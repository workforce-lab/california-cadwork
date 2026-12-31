---
name: lexocad-connect-mcp
description: The first two steps each time Lexocad is opened with Claude - connect Lexocad's MCP connector, then update Lexocad. Use it before any other work in Lexocad, whenever the user asks to open, start, connect or update Lexocad, asks which version it is, or uses a voice transcript of the name, such as "Alexa CAD". Use it also when a Lexocad tool answers "Dialogs exist only in the open Lexocad window, not headless", when run_cad_script cannot reach the open model, or when nothing listens on port 8765.
---

# Open Lexocad: connect the MCP, then update

v0.3, 31 December 2026. Tested once, on Windows 10 with Lexocad 31, build 28.0.0.50168. The connection worked. The update was seen as far as the download; see Limits.

Do these two steps each time Lexocad is opened, before other work:

1. **Connect** the MCP connector, so that Claude can reach the open window.
2. **Update** Lexocad. Do it before a model is open, because the update replaces the program. If Lexocad restarts, connect again.

## Step 1: connect

### By hand

1. Open Lexocad.
2. Click the **Ai** icon near the right end of the top toolbar, below the version number. To its right are the undo and redo arrows, the green **?** help icon and the red News bell. The name of the button is MCP Connector. It is not in the list of the Help menu.
3. In the window "Lexocad Python MCP Connector", click **Start**. The window closes, and the connector is on.

The same window has a row of AI apps under "Step 1: Select AI" and says to restart the AI app after selecting one. When the Lexocad tools are already in the chat, skip both: Start alone was enough. The Microsoft 365 Copilot sign-in is not needed for Claude.

### By the agent

If the agent can run commands on the user's computer, do the work instead of asking the user to find the button.

1. Check that Lexocad is open: `Get-Process Lexocad`. If it is not, start `Lexocad.exe` from the `lexocad.x64` folder of the cadwork installation, such as `C:\Program Files\cadwork.dir\EXE_31\lexocad.x64`.
2. Check the port: `Get-NetTCPConnection -LocalPort 8765 -State Listen`. If the Lexocad process owns it, the connector is on. If nothing listens, press the **Ai** icon, then **Start**. With Windows UI Automation, find the icon by its name, "MCP Connector".
3. Test the connection: call `lexocad_function` with the name `list_open_dialogs`. A list, even an empty one, means the window is connected. The error "Dialogs exist only in the open Lexocad window, not headless" means it is not.

Do step 3 even when the Lexocad tools are in the chat. They answer when the window is not connected, and even when Lexocad is closed, because the connector then runs a hidden, headless Lexocad.

When pressing the icon by UI Automation, expect the `Invoke` call to time out: it does not return while the connector window is open. The press has still worked. Look for the new window before pressing again. UI Automation listed no controls in that window, so a picture of the window was used to find Start.

## Step 2: update

1. Note the build: call `lexocad_function` with the name `lexocad_info`, and keep the `version`.
2. Save any open model and tell the user that Lexocad may close.
3. Choose **Help > Update cadwork...**. The agent can press it by UI Automation; it is not in the list that `list_dialogs` gives.
4. Windows asks for administrator permission. The user answers this at the computer, because an agent cannot and should not. Tell the user before step 3, so that someone is there. The program that starts is `ci_start.exe`, signed by Cadwork Informatik CI AG.
5. If the prompt waits too long, Lexocad shows "Update not possible. Do you want to use the internal update?" In the test, the details said that a file expected from `ci_start.exe` did not exist. The user clicked through the prompts, and Lexocad's own window "Update Lexocad" then opened and showed "Downloading files" with a percentage.
6. Let the download finish. Do not click Cancel. The agent can see that the window is still open with `list_open_dialogs`, where it is `UpdateDialog`.
7. Check the result: call `lexocad_info` again, or read the version of `Lexocad.exe` on disk. The update is done only when the build number has changed. A finished prompt or download does not show it. If the number is the same, say so.
8. If Lexocad restarted, do step 1 again.

## When the Lexocad tools are not in the chat

The AI app does not know the connector yet. Either select the app in the connector window and restart the app, or, for Claude Code, register the connector for every folder:

```powershell
claude mcp add --scope user lexocad -- "C:\Program Files\cadwork.dir\EXE_31\lexocad.x64\lexocad-python-mcp.exe" --port 8765
```

The registration this command is meant to make was in use in the test; the command itself was not run. The path holds the version folder, `EXE_31`, so check it after Lexocad moves to a new version. Start a new session afterward, because the tools load when a session starts.

## Limits

- The connector listened on 127.0.0.1, so it takes connections from the same computer only. A cloud session cannot reach it.
- Whether the connector starts by itself the next time Lexocad opens was not tested. Check the port each time.
- What Lexocad does after the download was not yet seen when this was written: whether it asks for permission again, closes, or restarts. Its updater holds a message asking to close programs that are still running, and `lexocad-python-mcp.exe`, the AI connection, may be one of them.
- What Lexocad shows when there is no newer build was not seen.
