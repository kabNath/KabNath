#!/usr/bin/env python3
"""Emit the Tech Stack table for README.md.

Every entry here was verified against the repositories before it was added: the
`why` field names the evidence — a manifest that declares it, source that
imports it, or a file that is written in it. Nothing is listed because it is
expected of the role.

Icons are the Simple Icons glyphs that shields.io serves, drawn in white on one
accent per domain rather than in brand colours. Brand colours cannot work here:
OpenTelemetry, Next.js, Ollama and MCP are all #000000 and vanish on GitHub's
dark theme, while JavaScript #F7DF1E, DuckDB #FFF000 and Vitest #00FF74 wash out
on the light one. A slug with no Simple Icons entry gets a text-only badge, which
is why OpenAI, PowerShell and Matplotlib carry no glyph.

    python3 scripts/build_tech_stack.py > /tmp/stack.md
"""

import sys
import urllib.parse

# (label, simple-icons slug or None, why it is here)
STACK = [
    ("LLM Engineering", "0EA5E9", [
        ("PyTorch", "pytorch", "torch in 4 repos"),
        ("Transformers", "huggingface", "25 files in Boussole"),
        ("PEFT / LoRA", None, "41 source files in Boussole"),
        ("QLoRA · NF4", None, "bitsandbytes in 39 files"),
        ("TRL / GRPO", None, "26 source files in Boussole"),
        ("GGUF · llama.cpp", None, "9 source files in Boussole"),
        ("ONNX", "onnx", "Camoe and Federated CSI export"),
        ("ONNX Runtime Web", None, "browser demos, 6 files"),
        ("Ollama", "ollama", "declared in Boussole"),
        ("Gradio", "gradio", "3 Hugging Face Spaces"),
        ("Streamlit", "streamlit", "declared in Boussole"),
    ]),
    ("Agentic AI", "7C3AED", [
        ("LangGraph", "langchain", "13 files in Spec Conformance"),
        ("LangChain", "langchain", "@langchain/core"),
        ("MCP", "modelcontextprotocol", "@modelcontextprotocol/sdk"),
        ("Anthropic SDK", "anthropic", "Vidimus and FRIX"),
        ("OpenAI SDK", None, "Vidimus judges"),
        ("Neo4j", "neo4j", "30 files in Spec Conformance"),
        ("Qdrant", "qdrant", "30 files in Spec Conformance"),
        ("Chroma", None, "declared in Boussole"),
    ]),
    ("Deep Learning", "4F46E5", [
        ("PyTorch", "pytorch", "Camoe, Federated CSI, FRIX, Sionna DRL"),
        ("Gymnasium", None, "FRIX and Sionna DRL"),
        ("Stable-Baselines3", None, "Sionna DRL"),
        ("NumPy", "numpy", "9 repos"),
        ("SciPy", "scipy", "declared"),
    ]),
    ("GPU Computing", "22C55E", [
        ("CUDA C++", "nvidia", "hand-written .cu kernels"),
        ("cuBLAS", "nvidia", "5 source files"),
        ("cuSolver", "nvidia", "5 source files"),
        ("Nsight Compute", "nvidia", "profiling/collect.sh"),
        ("CuPy", None, "cupy-cuda12x declared"),
        ("C++", "cplusplus", "csrc/ in two repos"),
    ]),
    ("MLOps", "0D9488", [
        ("Docker", "docker", "6 Dockerfiles"),
        ("Compose", "docker", "5 compose files"),
        ("Kubernetes", "kubernetes", "8 manifests in Boussole"),
        ("Helm", "helm", "chart in Boussole"),
        ("Terraform", "terraform", "infra/terraform, 3 .tf"),
        ("GitHub Actions", "githubactions", "20 workflows, 10 repos"),
        ("MLflow", "mlflow", "deploy/mlflow/log_runs.py"),
        ("pytest", "pytest", "6 repos"),
        ("Ruff", "ruff", "declared"),
        ("mypy", None, "declared"),
        ("pre-commit", "precommit", "declared"),
    ]),
    ("Observability", "D97706", [
        ("OpenTelemetry", "opentelemetry", "collector config, Vidimus API"),
        ("Prometheus", "prometheus", "15 files in Boussole"),
        ("Grafana", "grafana", "dashboard JSON in Boussole"),
    ]),
    ("Software Engineering", "2563EB", [
        ("Python", "python", "1.9 MB of source"),
        ("TypeScript", "typescript", "380 KB of source"),
        ("React", "react", "Spec Conformance app"),
        ("Next.js", "nextdotjs", "Spec Conformance app"),
        ("Node.js", "nodedotjs", "Spec Conformance app"),
        ("FastAPI", "fastapi", "Boussole, Vidimus, sidecar"),
        ("PostgreSQL", "postgresql", "26 files in Spec Conformance"),
        ("Prisma", "prisma", "@prisma/client"),
        ("DuckDB", "duckdb", "16 files in Vidimus"),
        ("Pydantic", "pydantic", "Boussole and Vidimus"),
        ("Tailwind CSS", "tailwindcss", "Spec Conformance app"),
        ("Vitest", "vitest", "Spec Conformance tests"),
        ("Bash", "gnubash", "23 shell scripts"),
        ("PowerShell", None, "3 deployment scripts"),
    ]),
    ("Scientific Computing", "0891B2", [
        ("Sionna", None, "GPU AI-RAN and Sionna DRL"),
        ("NumPy", "numpy", "9 repos"),
        ("SciPy", "scipy", "declared"),
        ("pandas", "pandas", "Boussole and Market Regime"),
        ("Matplotlib", None, "7 repos"),
    ]),
]


# ----------------------------------------------------------------- the banner
#
# A row of icon-only tiles: a fixed slate tile with the technology's own brand
# colour on it. A fixed tile is what makes brand colours usable at all — the
# problem in the grid below is that the page behind a badge changes with the
# theme, and here it does not.
#
# Brand colours that would not read on that tile are lightened towards white
# until they do, rather than replaced by white, so the colour still belongs to
# the technology. OpenTelemetry's #000000 has no hue to lighten and ends up
# near-white, which is what its own dark-background logo does too.

TILE_BG = "334155"
MIN_CONTRAST = 2.6

BANNER = [
    ("Python", "python", "3776AB"),
    ("PyTorch", "pytorch", "EE4C2C"),
    ("Hugging Face", "huggingface", "FFD21E"),
    ("NVIDIA CUDA", "nvidia", "76B900"),
    ("ONNX", "onnx", "005CED"),
    ("LangChain", "langchain", "7FC8FF"),
    ("Neo4j", "neo4j", "4581C3"),
    ("Qdrant", "qdrant", "DC244C"),
    ("FastAPI", "fastapi", "009688"),
    ("TypeScript", "typescript", "3178C6"),
    ("React", "react", "61DAFB"),
    ("PostgreSQL", "postgresql", "4169E1"),
    ("Docker", "docker", "6172FF"),
    ("Kubernetes", "kubernetes", "326CE5"),
    ("OpenTelemetry", "opentelemetry", "000000"),
    ("GitHub Actions", "githubactions", "2088FF"),
]


def _rgb(h: str) -> tuple[int, int, int]:
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _luminance(rgb: tuple[int, int, int]) -> float:
    def ch(v: float) -> float:
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a: str, b: str) -> float:
    la, lb = _luminance(_rgb(a)), _luminance(_rgb(b))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def readable(brand: str, on: str = TILE_BG) -> str:
    """Brand colour, lightened just enough to be legible on the tile."""
    r, g, b = _rgb(brand)
    for _ in range(24):
        if _contrast(f"{r:02X}{g:02X}{b:02X}", on) >= MIN_CONTRAST:
            break
        r, g, b = (min(255, int(c + (255 - c) * 0.16 + 4)) for c in (r, g, b))
    return f"{r:02X}{g:02X}{b:02X}"


def banner(width: int = 56) -> str:
    """A row of icon tiles.

    Sized with `width`, not `height`: GitHub's own stylesheet resolves a
    rendered image's height itself, so `height="40"` is ignored and the tile
    stays at its natural 35x28. Measured on the live page, `width="56"` gives a
    56x40 tile — which is the shape this row wants.
    """
    tiles = []
    for label, slug, brand in BANNER:
        url = (f"https://img.shields.io/badge/%20-{TILE_BG}?style=for-the-badge"
               f"&logo={slug}&logoColor={readable(brand)}")
        tiles.append(f'<img src="{url}" width="{width}" alt="{label}">')
    # One source line, not sixteen: GitHub wraps each standalone <img> line in a
    # paragraph of its own, which stacks the tiles vertically. On one line they
    # land in a single paragraph and flow, wrapping when the column runs out.
    return " ".join(tiles)


def badge(label: str, slug: str | None, colour: str) -> str:
    # safe="" matters: an unencoded "/" would open a new path segment and the
    # shields URL would stop being a badge.
    text = urllib.parse.quote(label.replace("-", "--").replace("_", "__"), safe="")
    url = f"https://img.shields.io/badge/-{text}-{colour}?style=flat-square"
    if slug:
        url += f"&logo={slug}&logoColor=white"
    return f"![{label}]({url})"


def main() -> int:
    # No <p> wrapper: markdown makes one HTML block of the contiguous <img>
    # lines by itself, and <p> is not in the README's allowed-element list.
    out = [banner(), ""]
    out += ['<table width="100%">']
    for i in range(0, len(STACK), 2):
        out.append("<tr>")
        for domain, colour, items in STACK[i:i + 2]:
            badges = " ".join(badge(l, s, colour) for l, s, _ in items)
            out.append(f'<td width="50%" valign="top">')
            out.append("")
            out.append(f"**{domain}**")
            out.append("")
            out.append(badges)
            out.append("")
            out.append("</td>")
        out.append("</tr>")
    out.append("</table>")
    print("\n".join(out))

    total = sum(len(i) for _, _, i in STACK)
    print(f"\n<!-- {total} entries, every one verified against the repositories;"
          f" see docs/PROFILE_CLAIMS.md -->", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
