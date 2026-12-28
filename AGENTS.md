# Agent instructions

## Before the first reply

Before the first reply in any session, load the skill working-with-a-user in `.claude/skills/working-with-a-user/` and follow it. It is for working with the user, the person in the chat, and it loads the skills that hold the rules for that work from PA-DATA-GP/core-skills: california-grammar before the first reply, and ooda-loop, making-it-explicit and long-chats, each when its work comes up. In Claude Code, the next line imports it at the start of the session.

@.claude/skills/working-with-a-user/SKILL.md

## Skills for the task

The skills for this repository are in `.claude/skills/`. Each skill is a folder with a `SKILL.md` file. Before a task, read the `SKILL.md` of each skill whose description matches the task, and follow it. For a technical report, load the skill technical-report, in the repository workforce-lab/scientist-skills.

## Plan level

A plan is built in three levels, given in full by the skill plan-levels in `.claude/skills/plan-levels/`. Level 1, Bluesky, is the project with no constraints. Level 2, Constraints, adds the constraints on how the project is built, such as weather, traffic, birds and the community, but does not solve them. Level 3, Baseline, is the plan that solves the constraints to meet the owner's objectives, and it goes with the bid. The students have completed levels 1 and 2, so they receive this model at level 2. From it they build their own level 3, which is their objective. Before writing this file, the README or other text that students read, load the skill plan-levels. Describe the model at level 2: the existing site, the proposed work and the constraints, shown but not solved. Leave out level 3, such as the traffic control at a retaining wall or the wall formwork. The skills for that work stay in `.claude/skills/`, and it is for the students to start them.

Before writing or revising a skill, load Anthropic's skill-creator skill and follow it. It gives Anthropic's method for writing a skill and testing it. In Claude Code it is a skill named skill-creator, such as `skill-creator:skill-creator` or `anthropic-skills:skill-creator`; in claude.ai it is a skill from Anthropic, turned on under Customize > Skills. Its source is https://github.com/anthropics/skills/tree/main/skills/skill-creator.

## Where files go

The author set these rules on 1 December 2026, and on 2 December 2026 put the record folders in `records/`.

- Two IFC files of the model are at the root of the repository: the main model, which is the light version of the export of the Lexocad model, and its lightweight version. The main model is the repository's index. Its name changes as the model is revised, so the README and this file call it the main model and do not name it. Other IFC files go in `other_ifc/`. Other outputs, records made from a model such as a design note or a figure, go in `records/`. A record goes in the folder `records/`, in a folder named for its output, such as `records/rw3_wall_forms/` or `records/light/`.
- Each new export of the Lexocad model goes to this repository twice, so that a student can pick which one to work with in Claude: the main model, the export's light version, under the export's file name; and its lightweight version, under the same file name with "lightweight" added. Both are made from the export with the skill `ifc-lighter`. In the light version, coordinates are rounded to 0.1 mm and triangle meshes are written as IfcTriangulatedFaceSet, and every element and shape of the export is kept. In the lightweight version, the hawk and the tree are also replaced by a pole named "tree" with a ball named "hawk" above it. The Lexocad model keeps the hawk and the tree.
- Scripts go only in a skill, in its `scripts/` folder. A skill holds its `SKILL.md`, its scripts, and where needed `references/`, `assets/` and `tests/`. It holds no output.
- A skill holds the general method, written so that it serves any project. The specifics of the MER99 corridor model, such as its file names, entity numbers and the design values of a worked design, stay with the outputs: in the root `README.md` or in the output's folder in `records/`. Anthropic's skill-creator says to "make the skill general and not super-narrow to specific examples".
- A skill's version changes when its method or one of its rules changes. A fix of wording, an example, a typo or a moved fact keeps the version.

## Changing a file in this repository

A change reaches the main branch this way. The user logs the agent in to GitHub. The agent pushes the change to a new branch of this repository, workforce-lab/california-cadwork, and opens a request for review (a pull request) from that branch. An admin of this repository reviews the change and accepts it. Do not make a fork of this repository: students read only the main branch of this repository, and work on a fork does not reach them. Do not ask the user for a token.

The `*.ifc` files in this repository are large text files, and they will change. The login through MCP carries small files only, so a large `*.ifc` file cannot go up through it whole. How an edit to an `*.ifc` file goes up is under test. Two facts are measured on a test file: git merges two edits to different single lines of the file by itself, and a save of the file through the software library ifcopenshell, with no edit, changes every line of the file.

A third fact was measured on November 25, 2026, on the main model, then a 13.6 MB file. In Claude Code, an edit of one line with `sed`, pushed with `git push`, went up as a diff of one line (1 insertion, 1 deletion). The pack that git builds for that push measures 984 bytes, not the 13.6 MB of the file.

A file over 25 MB cannot go up through GitHub's web upload (the instructor, November 26, 2026). The main model, then 30.7 MB, went up through git.

### Give the agent access before the work

An agent pushes to this repository through the Claude GitHub App, not through the user's own GitHub account. So a user can be an admin of this repository and the agent can still be refused. On November 25, 2026, while the user's account was an admin of this repository, a push from Claude Code was refused with error 403 and the message "Claude doesn't have GitHub access to workforce-lab/california-cadwork for your organization", and a write through GitHub's connector was refused with "403 Resource not accessible by integration". Both messages mean that the Claude GitHub App has no access to this repository. Neither is about the user's account.

Since that day, the Claude GitHub App has access to this repository. So a refusal now most often means that the user's GitHub account is not connected to Claude, or has no write access to this repository.

Before the work, the agent checks that it can push, with `git push --dry-run origin HEAD:refs/heads/BRANCH`. A dry run sends nothing. If the check is refused, the agent stops, gives the user these steps in one message, and waits. It does not try another way to push first.

1. If the user's GitHub account has no write access to this repository, the user asks for it with the issue form "Request write access", and accepts the invitation that GitHub sends after a repo admin approves it.
2. The user connects GitHub to Claude, or connects it again, at https://claude.ai/connect-github, and signs in with that GitHub account.
3. If the check is still refused, an owner of workforce-lab gives the Claude GitHub App access to this repository: open https://github.com/apps/claude/installations/select_target, choose workforce-lab, and under "Repository access" choose california-cadwork, or all repositories. Then click Install, or Save if the app is already installed.
4. The user tells the agent that access is given, and the agent runs the check again before it starts the work.

When another session started the task, the agent asks the user to approve the push in the chat before it pushes. On November 25, 2026, Claude Code's auto mode refused a push that only another session had asked for, and allowed it after the user approved it in the chat.

If the agent writes a file through the GitHub tools of the SU MCP Gateway, it creates the branch first and checks that the branch exists. By its own description, the gateway's tool that writes a file commits to the default branch, main, when the branch it is given does not exist. On November 25, 2026, the gateway's Cloudflare filter also blocked a write of AGENTS.md, a file that quotes shell commands such as `sed` and `curl`.

## Where to do the work

Do an edit to an `*.ifc` file in Claude Code. When the work is an edit to an `*.ifc` file and the agent is in a chat on claude.ai, ask the user to open this repository in Claude Code, at https://claude.ai/code, and to start the task there. In Claude Code, read this file and follow the steps below.

### Why a chat on claude.ai cannot edit an `*.ifc` file

A chat reaches this repository only through the GitHub connection. The chat's code sandbox has no git login to GitHub, so it cannot clone the repository or push a branch. The GitHub connection moves a file whole: a read returns the whole file in one tool result, and a write sends the whole file in one tool call. Every character of that file passes through the agent's context.

An `*.ifc` file is too large for that path:

- The main model held 30,332,724 characters on 26 November 2026. At about 2.5 characters per token, that is about 12.1 million tokens. The connection carries a file as Base64, which is a third longer, so about 16.2 million tokens. The largest context window of a Claude model in a chat is 1 million tokens.
- A tool result has its own limit, far below the context window. A tool result of 60,782 characters, three skill files from the lab's skills repository in Base64, was too large for one result in Claude Code on November 25, 2026.
- GitHub's REST API, in the endpoint "Get repository contents," returns the content of a file of up to 1 MB. A file between 1 MB and 100 MB comes back without its content unless it is asked for in the raw format. The three `*.ifc` files here are 1.1 MB, 30.3 MB and 49.1 MB.

Claude Code works on a clone of the repository instead. It reads and edits the file on disk with `grep` and `sed`, so only the lines it reads enter its context. git then sends only the change: the push of a one-line edit to a 13.6 MB file measured 984 bytes.

## How to edit one line of an `*.ifc` file

1. Clone the repository and make a new branch from main.
2. Find the line by its entity number, for example `grep -n '^#125987=' FILE.ifc`.
3. Edit the line as text, with `sed` or the edit tool, and limit the edit to that line, for example `sed -i "LINE{/^#125987=/s/'OLD'/'NEW'/}" FILE.ifc`. Do not open and save the file through ifcopenshell or another IFC library, because that rewrites every line.
4. Check with `git diff --stat main` that one file changed, with one insertion and one deletion for each line edited.
5. Commit and push the branch with `git push -u origin BRANCH`. Then open a pull request, as the section above says.

## Pushing and merging with the GitHub CLI

- On a computer where git's credential manager holds another GitHub account than the GitHub CLI, gh, push through gh's login: `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push origin HEAD:refs/heads/BRANCH`. Run it first with `--dry-run`.
- Open the pull request with `gh pr create --repo workforce-lab/california-cadwork --head BRANCH`.
- Pull requests were squash-merged with `gh pr merge NUMBER --squash`. Fetch main just before a merge, because main can move while a pull request is open: on 24 November 2026 a pull request conflicted until main was merged into its branch. Merge main into the branch rather than rebase it, because a rebase needs a force push, which Claude Code's auto mode blocked that day.
- In Git Bash, `git show origin/main:PATH` needs `MSYS_NO_PATHCONV=1`, and with it set, git takes Windows paths, such as `C:/...`.
- GitHub deletes a pull request's branch when the pull request is merged, and a later push to that branch name makes a new branch with no pull request.Check the pull request's state with `gh pr view NUMBER` before pushing to its branch, and start each new change on a new branch from main.
- The lab keeps a working copy of the main model, the lab draft, in its Lexocad_lab folder, in the subfolder roundtriptest. The draft has the same content as main's file, with CRLF line endings where git stores LF. Make an edit to the file in both.

## Reading the lab skills

The lab's skills are kept in this repository, as copies in `.claude/skills/`. Read them there.
