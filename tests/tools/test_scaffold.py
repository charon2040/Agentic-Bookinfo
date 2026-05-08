from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

CORE_DIRECTORIES = [
    "tools/business",
    "tools/ops",
    "services/web-ui",
    "services/agent-harness",
    "services/mcp-business-gateway",
    "services/mcp-ops-gateway",
    "services/sre-agent",
    "services/productpage-agent",
    "services/reviews-agent",
    "deploy/chart",
    "deploy/chaos",
    "scripts",
    "tests/e2e",
    "tests/tools",
]

CORE_FILES = [
    "README.md",
    "Makefile",
    "docker-compose.dev.yml",
    "services/web-ui/README.md",
    "services/agent-harness/README.md",
    "services/mcp-business-gateway/README.md",
    "services/mcp-ops-gateway/README.md",
    "services/sre-agent/README.md",
    "services/productpage-agent/README.md",
    "services/reviews-agent/README.md",
]


def test_spec_chapter_2_scaffold_exists():
    missing = [
        path for path in CORE_DIRECTORIES
        if not (ROOT / path).is_dir()
    ]

    assert missing == []


def test_core_scaffold_files_exist():
    missing = [
        path for path in CORE_FILES
        if not (ROOT / path).is_file()
    ]

    assert missing == []
