(() => {
  const path = window.location.pathname;
  const isSystemDesign = /\/pages\/systemdesign\//.test(path);
  const isAiPage = /\/pages\/AI\//.test(path);
  const guides = isSystemDesign
    ? [
        ["System Design Hub", "index.html"],
        ["Kafka", "kafka-zero-to-hero.html"],
        ["Kafka vs RabbitMQ vs SQS", "kafka-vs-rabbitmq-vs-sqs.html"],
        ["E-Commerce Architecture", "e_commerce_system_architecture.html"],
        ["Microservices Patterns", "microservices-patterns.html"],
        ["OpenSearch", "opensearch-zero-to-hero.html"],
        ["Micro-Frontends", "micro-frontends-zero-to-hero.html"],
        ["MFE Communication", "micro-frontend-communication.html"],
        ["React Architecture", "react-architecture-performance.html"],
        ["Security Flows", "security-identity-flows.html"],
        ["OAuth + PKCE", "oauth-pkce-zero-to-hero.html"],
      ]
    : [
        ["Applied AI Hub", isAiPage ? "../../index.html" : "index.html"],
        ...[
          ["RAG", "rag-zero-to-hero.html"],
          ["Knowledge Graphs", "knowledge-graph.html"],
          ["Agentic AI", "AgenticAI.html"],
          ["Agentic RAG", "agentic-rag-zero-to-hero.html"],
          ["MCP", "MCP-zero-to-hero.html"],
          ["Context Engineering", "context-engineering-zero-to-hero.html"],
          ["Harness Engineering", "harness-engineering-zero-to-hero.html"],
          ["Loop Engineering", "loop-engineering-zero-to-hero.html"],
          ["Agent Skills & Harness", "Agent-skill-harness.html"],
          ["AI-Native SDLC", "ai-native-sdlc-zero-to-hero.html"],
          ["Agent Skills Learning Path", "agent-skills-learning-path.html"],
        ].map(([label, href]) => [label, isAiPage ? href : `pages/AI/${href}`]),
      ];

  const nav = document.querySelector("nav .nav-links");
  if (!nav) return;

  nav.querySelector(".guide-menu")?.remove();

  const menu = document.createElement("li");
  menu.className = "guide-menu";
  const button = document.createElement("button");
  const dropdown = document.createElement("div");
  const id = "all-guides-menu";

  button.type = "button";
  button.textContent = isSystemDesign ? "System Design Guides ▾" : "All Guides ▾";
  button.setAttribute("aria-expanded", "false");
  button.setAttribute("aria-controls", id);
  dropdown.className = "guide-dropdown";
  dropdown.id = id;
  dropdown.setAttribute("role", "navigation");
  dropdown.setAttribute("aria-label", "All guides");

  for (const [label, href] of guides) {
    const link = document.createElement("a");
    link.href = href;
    link.textContent = label;
    dropdown.append(link);
  }
  menu.append(button, dropdown);

  nav.prepend(menu);
  document.body.append(dropdown);

  const closeMenu = () => {
    menu.classList.remove("open");
    dropdown.classList.remove("open");
    button.setAttribute("aria-expanded", "false");
  };

  const positionDropdown = () => {
    if (window.innerWidth <= 768) {
      dropdown.style.removeProperty("left");
      return;
    }
    const rect = button.getBoundingClientRect();
    dropdown.style.left = `${Math.max(12, Math.min(rect.left, window.innerWidth - 272))}px`;
  };

  button.addEventListener("click", () => {
    const isOpen = menu.classList.toggle("open");
    dropdown.classList.toggle("open", isOpen);
    button.setAttribute("aria-expanded", String(isOpen));
    if (isOpen) positionDropdown();
  });

  document.addEventListener("click", (event) => {
    if (!menu.contains(event.target) && !dropdown.contains(event.target)) closeMenu();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menu.classList.contains("open")) {
      closeMenu();
      button.focus();
    }
  });

  dropdown.addEventListener("click", (event) => {
    if (event.target.closest("a")) closeMenu();
  });
  window.addEventListener("resize", () => {
    if (menu.classList.contains("open")) positionDropdown();
  });
  nav.addEventListener("scroll", () => {
    if (menu.classList.contains("open")) positionDropdown();
  });
})();
