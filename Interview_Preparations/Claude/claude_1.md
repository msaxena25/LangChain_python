## What is Claude AI? Who developed it, what are its different models, and how is it different from ChatGPT?

`Claude` is a family of large language models (LLMs) developed by `Anthropic`. Claude is also the name of the AI assistant powered by these models.

Understand the three major model families.

- Claude `Haiku`: Smaller, faster and generally more `cost-effective`. Suitable for simple tasks and high-volume requests.
- Claude `Sonnet`: `Balanced` performance, speed and cost. Suitable for coding, analysis and general-purpose tasks.
- Claude `Opus`: Designed for `complex reasoning`, advanced coding and challenging tasks.

**Compare Claude with ChatGPT**, both are powerful AI assistants. However, Claude is particularly popular among developers for coding-related workflows, understanding large codebases and working with project repositories.

Claude also provides developer-focused tools such as **Claude Code**, which can interact with project files, terminals and development workflows.

## What is Claude Code?

- `Agentic coding tool` that can work directly with your local project.
- Can explore the repository and understand relationships between files.
- Can modify code and create new files.
- Can execute terminal commands and run tests.
- Can identify bugs and help implement features.

The main difference between` Claude Code and Claude's web interface` is that the web interface is primarily conversational, can asl questions, analyze documents, whereas Claude Code can interact directly with the development environment and perform coding tasks.

## What is CLAUDE.md?

Think of `it as a project-specific instruction` manual for Claude Code.

It tells Claude how to understand and work with your project. Instead of explaining your project architecture, coding standards and development instructions every time, you can define them in this file.

### What information does it contain?

| Section          | Information                                |
| ---------------- | ------------------------------------------ |
| Project overview | What the application does                  |
| Tech stack       | React, Angular, Python, FastAPI, etc.      |
| Architecture     | Folder structure, design patterns, modules |
| Coding standards | Naming conventions, coding practices       |
| Commands         | How to run, build and test the application |
| Guidelines       | What to do and what to avoid               |
| Testing          | Testing framework and testing requirements |


**How does Claude use it?**

When Claude Code starts working in a project, it discovers applicable `CLAUDE.md` instruction files and uses their contents as context.

## Other important files in Claude Code

**CLAUDE.md** – Contains project-level instructions, architecture, coding standards and guidelines. Example: Angular 18, use standalone components, follow existing coding patterns.

**.mcp.json** – Contains MCP server configurations. Example: GitHub, Jira, database and external API integrations.

**.claude/settings.json** – Contains project-level settings, permissions and hooks. Example: Allow file reading, configure command permissions.

**.claude/settings.local.json** – Contains personal local settings. Example: Developer-specific permissions and preferences.

**.claude/rules/** – Contains additional project-specific rules. Example: frontend coding rules, backend guidelines, security rules and testing standards.

**.claude/skills/** – Contains reusable skills and workflows, generally defined through `SKILL.md`. Example: code review skill, unit test generation skill, bug investigation skill.

**.claude/agents/** – Contains custom AI subagent definitions. Example: frontend developer agent, backend developer agent, code reviewer agent and testing agent.

**.claude/commands/** – Contains custom slash commands (legacy approach). Example: `/review`, `/generate-tests`, `/analyze-code`.

**MEMORY.md** – Contains persistent project knowledge and useful information from previous sessions. Example: project architecture discoveries and recurring development preferences.

**.claudeignore** – Contains file and directory exclusion patterns where supported. Example: exclude build folders, generated files and large dependency directories.

---------------

### Claude Memory files

Claude Code has a `persistent memory feature` that can automatically save useful information about your project and reuse it in future sessions.

```
Path - ~/.claude/projects/<project-path>/memory/

MEMORY.md – Main memory file containing a short index of important information.
debugging.md – Common debugging solutions.
architecture.md – Project architecture knowledge.
coding-patterns.md – Common coding patterns discovered in the project.
```

-------------

## Claude Agent and Sub agent

An agent is an AI system that can understand a task, decide what actions to perform, use available tools and work towards completing the task.

In Claude Code, the `main agent is the primary Claude instance` that interacts with you.

There are two scenarios:

**Scenario A: No custom subagents**

- You ask Claude to implement a feature.
- The main agent understands the requirement.
- It reads files, writes code and executes commands using its tools.
- It completes the task itself.

**Scenario B: Custom subagents are defined**

- You define specialized agents in `.claude/agents/`.
- The main agent can delegate tasks to them.
- Each subagent has its own instructions and responsibilities.

One important clarification: Claude Code also has built-in subagent types, such as Explore and Plan, depending on the version and configuration. So subagents are not exclusively limited to ones you create yourself.

### Does a subagent execute in the same thread or a different thread?

A `subagent runs in a separate context` from the main agent. Main agent has its own conversation history. Subagent has its own conversation context.

### Does a subagent use the same context limit or a different context limit?

Each `subagent has its own context window`.

The subagents don't consume the main agent's conversation context with all their intermediate tool calls and file contents. Only their returned results are added to the main agent's context.

### Does a subagent use the same model or a different model?

By default, a subagent generally inherits the main agent's model, but you `can configure a different model`.

**You can configure the model in the subagent definition:**

```
---
name: security-reviewer
description: Reviews application security.
model: opus
---
Analyze security vulnerabilities.
```

The `model` field specifies which model the subagent should use.

---------

## Question

Suppose you have an application with 500 source files, and you ask Claude Code:

"Analyze the entire application, identify performance issues, security vulnerabilities and code-quality problems."

**Would you use one main agent to analyze everything, or would you delegate tasks to multiple subagents?**

I would use a `main agent with multiple specialized subagents` because the application has 500 source files and multiple independent areas need analysis.

### Proposed architecture

I would divide the work into three subagents:

- `Performance Agent`: Analyzes components, rendering performance, unnecessary API calls, bundle size and optimization opportunities.
- `Security Agent`: Identifies security vulnerabilities, authentication issues, authorization problems and exposed sensitive information.
- `Code Quality Agent`: Reviews code structure, coding standards, duplicate code, maintainability and best practices.

### Why multiple agents instead of one?

There are three major benefits:

- **Parallel execution**: Independent tasks can run simultaneously, reducing overall execution time.
- **Specialization**: Each agent focuses on a specific responsibility and can have dedicated instructions and tools.
- **Context management**: Each subagent maintains its own context window, avoiding unnecessary accumulation of all intermediate analysis in the main agent's context.

---------

## What happens when you use Command /btw (By the Way)?

`/btw` is designed to handle a side question without interrupting the ongoing task.

/btw is a side-question mechanism.
The original task retains its execution context and continues.

---------------

## Question

A client assigns you a development task with a strict deadline of two days. They provide Jira stories, Figma designs, requirement documents and access to the existing code repository.

You have Claude Code available as your AI coding assistant.

**How would you complete this using Claude Code within the deadline?**

I would use `AI-assisted development workflow using Claude Skills` where each stage produces a documented output that becomes the input for the next stage, rather than simply asking Claude to implement all Jira tickets.

First I will do - 

**MCP integration**: If the organization permits it, connect Jira and Figma and other relevant tools through MCP so Claude can access requirements and related information directly.

```
my-project/
│
├── CLAUDE.md
│
├── .claude/
│   ├── skills/
│   │   ├── jira-analysis/
│   │   │   └── SKILL.md
│   │   ├── figma-analysis/
│   │   │   └── SKILL.md
│   │   ├── codebase-analysis/
│   │   │   └── SKILL.md
│   │   ├── implementation-planning/
│   │   │   └── SKILL.md
│   │   ├── implementation/
│   │   │   └── SKILL.md
│   │   └── code-review/
│   │       └── SKILL.md
│   │
│   ├── agents/
│   │   ├── codebase-explorer.md
│   │   ├── implementation-agent.md
│   │   └── code-reviewer.md
│   │
│   ├── commands/
│   │   └── deliver-story.md
│   │
│   └── settings.json
│
├── docs/
│   └── jira/
│       └── Ticket-123/
│           ├── jira-analysis.md
│           ├── figma-analysis.md
│           ├── codebase-analysis.md
│           ├── implementation-plan.md
│           ├── implementation-report.md
│           └── code-review-report.md
```

------

## What Challenges did you face while working with above workflow and how you solved?

### Challenge: Complete workflow was unnecessary for smaller Jira stories

Even for small changes, defects or small tasks the complete workflow was executing. This increased execution time unnecessarily.

**Solution** - 

`I created a separate skill for short Jira stories.`

- I explicitly mention that the story is small when invoking the skill.
- The skill directly analyses the Jira requirements and relevant existing code.
- It prepares a lightweight implementation plan and saves it in a Markdown file.
- It skips unnecessary Figma analysis and other workflow stages when they aren't required.

This made the workflow more efficient.

### Challenge: High token consumption and execution latency

Initially, the workflow was repeatedly fetching Jira story details through the Jira MCP integration. This introduced additional tool calls, latency and unnecessary processing.

**Solution**:

I changed the workflow:

- I Copy the Jira story details manually.
- Save the complete description, acceptance criteria and other relevant information in a Markdown file, using the Jira story ID as its filename.
- I update the skill instructions to read the story details from that local file instead of fetching them from URL.

This reduced MCP calls and tool-response overhead, improving execution time and reducing unnecessary token consumption.

### Challenge: Implementation plan was not always aligned with existing architecture

Sometimes Claude suggested creating new components or services even when reusable implementations already existed.

**Solution**:
- Asked Claude to identify reusable components and existing design patterns.
- Added a manual implementation-plan approval step before coding.

--------------


## What are Hooks?

Hooks are `automated commands or scripts` that Claude Code automatically executes when a particular event happens.

For example:
- Whenever Claude modifies a file, automatically `run Prettier`.
- Whenever Claude finishes responding, `run a validation script`.
- Before executing a tool, check whether the operation is allowed.
- Whenever Claude completes a task, `run unit tests`.

Hooks are configured inside:

`.claude/settings.json`

You don't necessarily create a separate Hook file. `You define the event, condition and action in the settings file`.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "npx prettier --write ."
          }
        ]
      }
    ]
  }
}
```

----

## What is the difference between skills file and the agent file?

- Skill (.claude/skills/.../SKILL.md) – Defines what workflow or `instructions` Claude should follow to complete a particular task.

- Agent (.claude/agents/...md) – Defines a specialised `AI assistant` (subagent) that can independently handle a particular task.

Example from your Jira workflow

**1. Skill: jira-analysis/SKILL.md**

Contains instructions such as:
- Read the Jira story.
- Understand requirements and acceptance criteria.
- Identify edge cases.
- Generate jira-analysis.md.

**2. Agent: code-reviewer.md**

Defines a specialised reviewer:
- Focus on code quality and best practices.
- Identify bugs and security issues.
- Check performance and maintainability.
- Return review findings.

-----------

## How will you perform Code review of your changes?

I will create one `dedicated Code Review Agent` with clear instructions, and reuse that agent in both scenarios.

`.claude/agents/code-reviewer.md`

Inside this file, I would define the agent's role, responsibilities and review instructions.

### **Ten instructions for the Code Review Agent**

1. **Change identification:** Use Git commands such as `git diff` to identify all modified, added and deleted files.
2. **Requirement validation:** Understand the Jira story and verify whether the implementation satisfies its acceptance criteria.
3. **Functional correctness:** Identify logical errors, incorrect conditions and potential runtime issues.
4. **Code quality:** Check readability, maintainability, naming conventions and coding standards.
5. **Architecture:** Verify whether the implementation follows the existing project architecture and design patterns.
6. **Security:** Identify security vulnerabilities, exposed secrets and unsafe data handling.
7. **Performance:** Identify unnecessary API calls, redundant computations, memory issues and inefficient rendering.
8. **Error handling:** Verify proper exception handling, validation and edge-case handling.
9. **Testing:** Check whether appropriate unit and integration tests have been added or updated.
10. **Review report:** Generate a structured report containing findings, severity, affected files, line numbers and recommended fixes.

## Scenario A: Code review before pushing to GitHub

Once implementation is complete, I invoke the Code Review Agent.

The agent will:

1. Execute Git commands to identify all changes compared with the base branch. For example, `git diff main...HEAD`.
2. Trace the modified files and understand the changes.
3. Follow the ten review instructions defined in `code-reviewer.md`.
4. Identify issues and generate a structured code review report.
5. I review the findings and ask Claude to fix the valid issues.
6. Once everything is verified, I push the changes.

## Scenario B: Code review after pushing to GitHub

If the code has already been pushed and a Pull Request has been created, I would use **GitHub MCP integration**.

The workflow would be:

1. Configure and connect the GitHub MCP server with Claude Code.
2. Provide the Pull Request number to Claude Code.
3. The main Claude agent delegates the review to the Code Review Agent.
4. The agent uses GitHub MCP tools to fetch the PR details, changed files and code diff.
5. It analyses the changes using the same ten review instructions.
6. It generates a structured review report with findings, severity and recommended fixes.

-------