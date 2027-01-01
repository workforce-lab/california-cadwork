---
name: lexocad-connect-mcp
description: Opens Lexocad for work with Claude by turning on its MCP connector, and gives the user the steps to update it. Claude never updates the installed Lexocad. Only the user does, in person at the computer. Use this skill before any other work in Lexocad, even when the user mentions neither the connector nor an update. Use it whenever the user asks to open, start, connect, restart or update Lexocad, asks which version it is, or uses a voice transcript of the name, such as "Alexa CAD". Use it also when a Lexocad tool answers "Dialogs exist only in the open Lexocad window, not headless", when the tools do not show what is open on the screen, or when an update of Lexocad seems stuck.
---

# Open Lexocad: connect the MCP, then the user updates

v0.7, 31 December 2026

These are the first two steps each time Lexocad is opened, before other work:

1. **Connect** the MCP connector, so that Claude works in the open window. Claude does this.
2. **Update** Lexocad. Only the user does this, in person at the computer. Claude never updates the installed program.

## Step 1: connect

If you can run commands on the computer that has Lexocad, connect it yourself with the script in this skill's `scripts/` folder. It presses the buttons in Lexocad's own windows, so it works while the connector is off. If you cannot, give the user the steps marked **By hand**.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/lexocad.ps1 connect
```

`connect` opens Lexocad if it is closed, presses the **Ai** icon, then **Start**, and checks that the connector is on. `restart` closes Lexocad, opens it again and connects. `status` only looks. Each of them ends by printing the build, whether the connector is on, and each open window with a picture, and with its text and buttons when it asks something.

**By hand:** open Lexocad from the Windows Start menu. Click the **Ai** icon near the right end of the top toolbar, just left of the undo arrow. Its name is MCP Connector, and it is not in the Help menu. In the window that opens, click **Start**. The window closes, and the icon turns from gray to color, which shows that the connector is on. While it is on, the window has **Stop** in place of **Start**. A chat that already has the Lexocad tools can go on at once, and needs nothing under "Step 1: Select AI".

Then call the tool `lexocad_function` with the name `lexocad_info`:

- `exePath` ends in `Lexocad.exe` when the tools work in the open window. When it ends in `python.exe`, the connector is off, and they work in a hidden, "headless" Lexocad, which does not hold the user's open model. The message "Dialogs exist only in the open Lexocad window, not headless" also means that the connector is off. The tools answer in both cases, so an answer alone does not show a connection.
- `version` is the build, such as 28.0.0.50362. Lexocad shows its last four digits at the top right of its window, as "Version 31 (0362)". Keep it, to compare after an update.

## Step 2: the user updates, in person

Do not start an update, and do not answer its windows, not even when the user asks for it. An update changes the program that is installed on the computer, and Windows asks for an administrator's permission in the middle of it, so it needs a person who sits there. An update that Claude had started stopped at that point, because nobody gave the permission.

Tell the user which build is open, and that the update is theirs to do at the computer. While they are away, go on with the work in that build. When they are at the computer, give them these steps, before a model is open or once it is saved:

1. Note the version at the top right of the window. Save any open model with **File > Save As**, because Lexocad closes without asking about what Claude made in it.
2. Choose **Help > Update cadwork...**.
3. Windows asks for permission. Click **Yes** when it names Cadwork Informatik CI AG. It can ask a second time, right after step 4.
4. Click **Yes** at "Update not possible. Do you want to use the internal update?" and at "Do you want to make an update ?". The first one comes when the permission was not given within 30 seconds.
5. Wait while the window says "Downloading files". Do not click Cancel.
6. When the download is finished, accept what Lexocad asks, such as a restart. If it asks nothing, close Lexocad and open it again. The update is installed only at that start. Until then the build stays the old one, although the download is finished.
7. Click **OK** at "Update successful. New Version:". Lexocad stays at its logo until then. The update is installed by that time, so `connect` may press this OK too.

When a window comes that is not named here, have them leave it open and tell you what it says.

While the user updates, run neither `connect` nor `restart`. The start after the download installs the update, so that start is theirs too. When they say that Lexocad is open again, do step 1 again, because the restart turned the connector off. The update is done when `version` has changed. If it has not changed, have the user look in the taskbar for a window that still waits for an answer. If none waits, tell them that the build stayed the same, and go on with the work in it.

## Unsaved work

Lexocad does not count what Claude makes through the connector as an unsaved change. In a test it closed without asking, and the element that Claude had made was lost. For this reason `restart` stops when the open document is not empty. Ask the user whether to keep the work, and where to save it. Once it is saved, or the user says to drop it, run `restart -Saved`.

## When the Lexocad tools are not in the chat

Search the chat's tools for "lexocad" first, because an app can list tools without loading them. If there are none, the AI app does not know the connector yet. For Claude Code, register it once, then start a new session, because the tools load when a session starts:

```powershell
claude mcp add --scope user lexocad -- "C:\Program Files\cadwork.dir\EXE_31\lexocad.x64\lexocad-python-mcp.exe" --port 8765
```

For another app, click its icon in the connector window, under "Step 1: Select AI", and restart the app.

## Limits

- The connector listens on 127.0.0.1, so a cloud session cannot reach it.
- A permission prompt that nobody answers stays on the computer's screen, and only a person there can answer it. Lexocad can then go on running after its window has closed. `restart` ends that Lexocad and opens a new one. The prompt that is left needs the answer No.
- While the computer's display was off, `connect`, `restart` and the tools worked. Only Lexocad's window stayed white, and its picture too. With a locked screen this is not tested.
- Tested on Windows 10 with Lexocad 31 in English. The update ran to the end once, and the user answered some of its windows.
- Not seen: what comes when the first permission is given within the 30 seconds, the exact words of the question to restart, what Lexocad shows when there is no newer build, how to tell that without starting an update, and whether the update also brings a newer yearly version.
