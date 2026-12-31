---
name: lexocad-connect-mcp
description: The first two steps each time Lexocad is opened with Claude - connect Lexocad's MCP connector, then update Lexocad. Use it before any other work in Lexocad, whenever the user asks to open, start, connect or update Lexocad, asks which version it is, or uses a voice transcript of the name, such as "Alexa CAD". Use it also when a Lexocad tool answers "Dialogs exist only in the open Lexocad window, not headless", when run_cad_script cannot reach the open model, or when nothing listens on port 8765.
---

# Open Lexocad: connect the MCP, then update

v0.4, 31 December 2026. Tested once, on Windows 10 with Lexocad 31: connected, updated from build 28.0.0.50168 to 28.0.0.50362, and connected again.

Do these two steps each time Lexocad is opened, before other work:

1. **Connect** the MCP connector, so that Claude can reach the open window.
2. **Update** Lexocad. Do it before a model is open, because the update ends with a restart. The restart turns the connector off, so connect again after it.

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
6. Stay with the download. Do not click Cancel. Check every minute or so with `list_open_dialogs`, where the window is `UpdateDialog`, and read each new window that appears. Do not watch only the build number: it does not change until Lexocad restarts, so an agent that watches only the number waits forever while Lexocad waits for an answer.
7. When the download is finished, Lexocad asks to accept the update and then to restart. Accept, after any open model is saved.
8. Restart Lexocad: close it, then start it again. Closing alone installs nothing. The update installs at the next start, and in the test that took a few seconds.
9. At that start, Lexocad stops at its logo with a small window, "Update successful. New Version:". Click **OK**. Until then Lexocad does not finish opening, and the Ai icon cannot be pressed. The connector is off at this point, so the agent has to look at the window with a picture, not with the Lexocad tools.
10. Do step 1 again. The restart turns the connector off.
11. Check the result: call `lexocad_info` again. The update is done only when the build number has changed. If the number is the same, say so.

## When the Lexocad tools are not in the chat

The AI app does not know the connector yet. Either select the app in the connector window and restart the app, or, for Claude Code, register the connector for every folder:

```powershell
claude mcp add --scope user lexocad -- "C:\Program Files\cadwork.dir\EXE_31\lexocad.x64\lexocad-python-mcp.exe" --port 8765
```

The registration this command is meant to make was in use in the test; the command itself was not run. The path holds the version folder, `EXE_31`, so check it after Lexocad moves to a new version. Start a new session afterward, because the tools load when a session starts.

## Limits

- The connector listened on 127.0.0.1, so it takes connections from the same computer only. A cloud session cannot reach it.
- The connector did not start by itself when Lexocad was opened again. Turn it on each time.
- The user, not the agent, clicked through the first prompts and accepted the update, so their exact wording is not recorded here.
- The updater holds a message asking to close programs that are still running. It did not appear in the test, although `lexocad-python-mcp.exe` was running.
- What Lexocad shows when there is no newer build was not seen.
