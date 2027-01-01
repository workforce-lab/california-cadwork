---
name: lexocad-connect-mcp
description: Opens Lexocad for work with Claude by turning on its MCP connector and then updating it to the newest build. These are the first two steps every time Lexocad is opened, so use this skill before any other work in Lexocad, even when the user mentions neither the connector nor an update. Use it whenever the user asks to open, start, connect, restart or update Lexocad, asks which version it is, or uses a voice transcript of the name, such as "Alexa CAD". Use it also when a Lexocad tool answers "Dialogs exist only in the open Lexocad window, not headless", when the tools do not show what is open on the screen, or when an update of Lexocad seems stuck.
---

# Open Lexocad: connect the MCP, then update

v0.6, 31 December 2026

Do these two steps each time Lexocad is opened, before other work:

1. **Connect** the MCP connector, so that Claude works in the open window.
2. **Update** Lexocad, unless the user does not want it. Do it before a model is open, or once the model is saved, because it ends with a restart. The restart turns the connector off, so connect again after it.

If you can run commands on the computer that has Lexocad, do both steps yourself with the script in this skill's `scripts/` folder. It presses the buttons in Lexocad's own windows, so it works while the connector is off. Its actions are `connect`, `update`, `press`, `wait`, `restart` and `status`. When the user wants only a restart, run `restart`, which also connects again.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/lexocad.ps1 connect
```

Every action ends by printing the build, whether the connector is on, and each open window with a picture, and with its text and buttons when it asks something. If you cannot run commands there, give the user the steps marked **By hand**.

## Step 1: connect

Run `connect`. It opens Lexocad if it is closed, presses the **Ai** icon, then **Start**, and checks that the connector is on.

**By hand:** open Lexocad from the Windows Start menu. Click the **Ai** icon near the right end of the top toolbar, just left of the undo arrow. Its name is MCP Connector, and it is not in the Help menu. In the window that opens, click **Start**. The window closes, and the icon turns from gray to color, which shows that the connector is on. While it is on, the window has **Stop** in place of **Start**. A chat that already has the Lexocad tools can go on at once, and needs nothing under "Step 1: Select AI".

Then call the tool `lexocad_function` with the name `lexocad_info`:

- `exePath` ends in `Lexocad.exe` when the tools work in the open window. When it ends in `python.exe`, the connector is off, and they work in a hidden, "headless" Lexocad, which does not hold the user's open model. The message "Dialogs exist only in the open Lexocad window, not headless" also means that the connector is off. The tools answer in both cases, so an answer alone does not show a connection.
- `version` is the build, such as 28.0.0.50362. Lexocad shows the same build at the top right of its window, as "Version 31 (0362)". Keep it, to compare after the update.

## Step 2: update

1. Tell the user what is coming, because the update cannot finish without them. Windows asks for administrator permission, once or twice, for programs from Cadwork Informatik CI AG, and only the user can answer that, at the computer. After the download Lexocad is closed and opened again.
2. Run `update`. It presses **Help > Update cadwork...**.
3. Answer each window with `press -Window "TITLE" -Button "NAME"`. Between windows run `wait`. It returns at once when a window asks something, and otherwise when something changes, or after 50 seconds. Go on until no window and no permission prompt is left. They come in this order:

   | Window | Answer |
   |---|---|
   | Windows' permission prompt for `ci_start.exe` | Leave it to the user and go on. Lexocad waits 30 seconds for it. |
   | "Update not possible. Do you want to use the internal update?" | **Yes**. It comes when the permission was not given in the 30 seconds. Lexocad then updates itself. |
   | "Update Lexocad", with "Do you want to make an update ?" | **Yes**. |
   | A second permission prompt, right after that | The update stops here until the user clicks Yes at the computer. Tell them so, and run `wait`. The connector goes on working in the meantime. |
   | "Update Lexocad", with "Downloading files" | Run `wait` again. Do not press Cancel. |
   | A question to restart | Accept it. |

4. Run `restart`. The update is installed only when Lexocad starts again. Until then the build stays the old one, although the download is finished. At that start Lexocad stops at its logo with the window "Update successful. New Version:". Press **OK**, then run `connect`.
5. Call `lexocad_info` again. The update is done when `version` has changed. If it has not changed, say so, and run `status` to see whether a window still waits.

**By hand:** save any open model first, with **File > Save As**. Choose **Help > Update cadwork...**. Answer each of Windows' permission prompts with Yes when it names Cadwork Informatik CI AG, and the other windows as in the table. Close Lexocad and open it again, unless it has restarted by itself. Click **OK** in the window "Update successful", which holds Lexocad at its logo until then. Compare the version at the top right of the window with the one before. If it has not changed, look in the taskbar for a window that still waits for an answer. Then do step 1 again.

## Unsaved work

Lexocad does not count what Claude makes through the connector as an unsaved change. In a test it closed without asking, and the element that Claude had made was lost. For this reason `update` and `restart` stop when the open document is not empty. Ask the user whether to keep the work, and where to save it. Once it is saved, or the user says to drop it, run the action again with `-Saved`.

## When the Lexocad tools are not in the chat

Search the chat's tools for "lexocad" first, because an app can list tools without loading them. If there are none, the AI app does not know the connector yet. For Claude Code, register it once, then start a new session, because the tools load when a session starts:

```powershell
claude mcp add --scope user lexocad -- "C:\Program Files\cadwork.dir\EXE_31\lexocad.x64\lexocad-python-mcp.exe" --port 8765
```

For another app, click its icon in the connector window, under "Step 1: Select AI", and restart the app.

## Limits

- The connector listens on 127.0.0.1, so a cloud session cannot reach it.
- Tested on Windows 10 with Lexocad 31 in English. The update ran to the end once, before this script existed, and the user answered some of its windows. The script's own `update` has run against cadwork's updater up to the second permission prompt, and to the end only against a stand-in program with the same windows.
- Not seen: what comes when the first permission is given within the 30 seconds, the exact words of the question to restart, and what Lexocad shows when there is no newer build. Read the window and answer from its text.
