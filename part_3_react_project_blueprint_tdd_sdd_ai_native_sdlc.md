# Part 3: Designing a React Project for First-Prompt Accuracy (TDD, SDD & AI-Native SDLC)

> **Goal:** Learn how a well-designed software repository combines **House Rules**, **Scoped Instructions**, **Skills**, **Sub-Agents**, and **Hooks** so that every developer—Junior, Senior, or Expert—gets the **same high-quality, test-verified React code on the first prompt**, with minimal manual edits.

---

## 1. Why First-Prompt Accuracy Happens by Design (Not Luck)

Fast AI coding is not about typing faster prompts. It is about **eliminating guesswork**. When your React repository encodes its architecture, styling, component interaction rules, and test standards into the harness, the agent doesn't have to guess:
* **Same CSS / Styling every time:** Scoped rules + a skill reference (`mui-theme-tokens.md`) force the agent to use your exact MUI `sx` tokens and spacing—never random inline CSS or Tailwind classes.
* **Same Component Interaction every time:** Rules enforce a clean separation: presentational components accept typed props (`value`, `onChange`), while container components/hooks manage API state.
* **Same Tests (TDD) every time:** `test.instructions.md` + `SKILL.md` force colocated Jest/React Testing Library tests using accessible `getByRole` queries, verified automatically by hooks.

---

## 2. Real-World Case Study: Enterprise React/Nx Monorepo Setup

Here is how a production React/Nx monorepo organizes its `.github/` folder to achieve consistent output:

```text
my-react-monorepo/
├── .github/
│   ├── copilot-instructions.md          # House Rules: pnpm, Nx, micro-frontend boundaries
│   ├── instructions/
│   │   ├── ts-react.instructions.md     # applyTo: "apps/**/src/**/*.ts[x]" (Props, MUI, hooks)
│   │   └── test.instructions.md         # applyTo: "**/*.spec.ts[x]" (RTL, getByRole, TDD)
│   ├── skills/
│   │   ├── new-react-component/SKILL.md # Recipe: Component layout, MUI styling, colocated tests
│   │   └── verify-ui/SKILL.md           # Recipe: Fixing test, lint, and build failures
│   └── agents/
│       ├── discover-story.agent.md      # Phase 1: Read Jira story, map code, propose approach
│       ├── plan-story.agent.md          # Phase 2: Save durable agent_artifacts/plan_<id>.md
│       ├── implement-story.agent.md     # Phase 3: Execute plan in order, check off tasks
│       ├── review-story.agent.md        # Phase 4: Compare Git diff against plan & criteria
│       └── test-analyzer.agent.md       # Specialist: Read-only audit of test quality
└── agent_artifacts/
    └── plan_ORD-402.md                  # Durable SDD plan surviving across sessions
```

---

## 3. How SDD, TDD, and AI-Native SDLC Work Together

```mermaid
flowchart LR
    classDef sdd fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#000
    classDef tdd fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px,color:#000
    classDef sdlc fill:#f3e5f5,stroke:#4a148c,stroke-width:2px,color:#000

    subgraph SDD["1. SDD (Spec-Driven Development)"]
        Discover["discover-story Agent<br/>Reads Ticket & Codebase"]:::sdd
        Plan["plan-story Agent<br/>Writes plan_ORD-402.md<br/>(Props Contract + Edge Cases)"]:::sdd
    end

    subgraph TDD["2. TDD (Test-Driven Development)"]
        Red["Write Failing RTL Tests First<br/>(Omitted, Valid, Invalid Status)"]:::tdd
        Green["Implement React Component<br/>(MUI sx + Typed Props)"]:::tdd
        Hook["Post-Edit Hook / Sensor<br/>Runs Prettier + ESLint + Jest"]:::tdd
    end

    subgraph SDLC["3. AI-Native SDLC Review"]
        Review["review-story & test-analyzer<br/>Audits Diff vs. Plan"]:::sdlc
        Human["Human Reviewer<br/>Checks Intent & Trade-offs"]:::sdlc
    end

    Discover --> Plan --> Red --> Green --> Hook
    Hook -->|Test Fails -> Auto-Fix| Green
    Hook -->|All Green| Review --> Human
```

### Why Each Methodology Multiplies AI Accuracy
1. **SDD (Spec-Driven Development):** Instead of jumping straight into code, `plan-story` writes `agent_artifacts/plan_ORD-402.md` listing the exact files to touch, the component props interface, and the acceptance criteria. This stops the AI from hallucinating requirements.
2. **TDD (Test-Driven Development):** The `new-react-component` skill instructs the agent to write failing React Testing Library tests *first* (e.g., testing that selecting `"SHIPPED"` calls `onChange("SHIPPED")`). The harness loop runs Jest automatically until every test passes.
3. **AI-Native SDLC (Shifting Quality Left):**
   * **While editing:** Hooks run Prettier, TypeScript, ESLint, and affected Jest tests.
   * **In CI:** Integration tests, dependency boundary checks, and build verification run.
   * **Human PR Review:** Because formatting, styling, types, and unit tests are already verified, human reviewers stop nitpicking syntax and focus on **architecture, UX, and business intent**.

---

## 4. Team Impact: Junior vs. Senior vs. Expert Engineers

When three engineers with different experience levels implement the same React story (*"Add `StatusFilter` to Orders"*), look at how a shared harness equalizes baseline quality:

| Engineering Decision | Without Shared Harness (Junior / Senior / Expert) | With Shared Harness (All Three Engineers) |
| :--- | :--- | :--- |
| **Package Manager** | `npm` (guessed) / `pnpm` / `pnpm + Nx` | `pnpm nx affected` (`copilot-instructions.md`) |
| **Component Styling** | Inline CSS / MUI `makeStyles` / MUI `sx` | MUI `sx` + theme tokens (`new-react-component/SKILL.md`) |
| **Props & Types** | Inline `any` / `type Props` / `interface Props` | Named `export interface` (`ts-react.instructions.md`) |
| **State & Interaction** | Fetches API inside dropdown / Controlled / Controlled + Memo | Controlled via `value` & `onChange` (`SKILL.md` step 3) |
| **Unit Tests (TDD)** | 1 snapshot test / RTL click test / RTL + a11y tests | Accessible `getByRole` tests for all cases (`test.instructions.md`) |
| **PR Handoff Evidence** | *"Works on my machine"* / PR notes / Detailed ADR | Diff + test cases checked + command output (`review-story`) |

> **Be Realistic About "Same Code":** Identical character-for-character code only happens where a formatter or template decides it. The real goal is **equivalent structure, behavior, styling, and test evidence**—so any teammate can maintain the code effortlessly.

---

## 5. How to Measure Your Harness ROI

Track these 4 metrics before and after setting up your skills, instructions, and hooks:
1. **First-Pass Check Rate:** Percentage of AI-generated changes that pass `tsc`, ESLint, and Jest on the first run.
2. **Manual Edit Ratio:** How many lines a developer has to manually fix after the AI's first prompt.
3. **Review Rework Cycles:** Number of PR comment rounds required before approval.
4. **Time to Accepted Change:** Total time from Jira story pickup to merged PR.