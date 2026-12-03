"""Carregamento declarativo de configuração e sanitização de saídas (KW-07)."""

from __future__ import annotations

import getpass
import re
import socket
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_REL = Path("projects/kw-07/config/pipeline.toml")


def find_repo_root(start: Path | None = None) -> Path:
    """Resolve a raiz do repositório local procurando AGENTS.md e .git."""
    cur = (start or Path(__file__)).resolve()
    if cur.is_file():
        cur = cur.parent
    for cand in (cur, *cur.parents):
        if (cand / "AGENTS.md").is_file() and (cand / ".git").exists():
            return cand
    raise FileNotFoundError("Raiz do repositorio Antigravity-Knowledge-Lab nao encontrada.")


def sanitize_text(text: str, root: Path) -> str:
    """Remove caminhos absolutos pessoais, usuário, hostname e possíveis e-mails."""
    out = text
    out = out.replace(str(root.resolve()), "<workspace-root>")
    out = out.replace(str(Path.home().resolve()), "<user-home>")
    os_user = getpass.getuser()
    if os_user:
        out = re.sub(rf"\b{re.escape(os_user)}\b", "<user>", out)
    host = socket.gethostname()
    if host:
        out = re.sub(rf"\b{re.escape(host)}\b", "<host>", out)
    out = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<redacted-email>", out)
    return out


def sanitize_obj(value: Any, root: Path) -> Any:
    """Aplica sanitização recursivamente em dicionários e listas para publicação."""
    if isinstance(value, str):
        return sanitize_text(value, root)
    if isinstance(value, Path):
        return sanitize_text(str(value), root)
    if isinstance(value, list):
        return [sanitize_obj(v, root) for v in value]
    if isinstance(value, dict):
        return {str(k): sanitize_obj(v, root) for k, v in value.items()}
    return value


@dataclass(frozen=True)
class PipelineConfig:
    """Configuração tipada resolvida do orquestrador IARA Data Hub."""

    root: Path
    config_path: Path
    name: str
    version: str
    default_offline: bool
    preserve_historical_outputs: bool
    timeout_seconds: int
    inmet_expected_files: int
    stages: tuple[str, ...]
    kw04_python: Path
    kw05_python: Path
    paths: dict[str, Path]
    relative_paths: dict[str, str]
    expected_hashes: dict[str, str]
    expected_counts: dict[str, int]

    def path(self, key: str) -> Path:
        """Retorna caminho absoluto resolvido no workspace para chave configurada."""
        return self.paths[key]


def load_config(root: Path | None = None, config_path: Path | None = None) -> PipelineConfig:
    """Carrega e valida config/pipeline.toml em uma estrutura imutável."""
    repo_root = find_repo_root(root)
    cfg_file = config_path if config_path is not None else (repo_root / DEFAULT_CONFIG_REL)
    if not cfg_file.is_absolute():
        cfg_file = (repo_root / cfg_file).resolve()
    if not cfg_file.is_file():
        raise FileNotFoundError(f"Arquivo de configuracao ausente: {cfg_file.relative_to(repo_root)}")

    raw = tomllib.loads(cfg_file.read_text(encoding="utf-8"))
    pipe = raw["pipeline"]
    inter = raw["interpreters"]
    raw_paths = raw["paths"]

    resolved_paths = {k: Path(repo_root / v) for k, v in raw_paths.items()}
    return PipelineConfig(
        root=repo_root,
        config_path=cfg_file,
        name=str(pipe["name"]),
        version=str(pipe["version"]),
        default_offline=bool(pipe["default_offline"]),
        preserve_historical_outputs=bool(pipe["preserve_historical_outputs"]),
        timeout_seconds=int(pipe["timeout_seconds"]),
        inmet_expected_files=int(pipe["inmet_expected_files"]),
        stages=tuple(str(s) for s in pipe["stages"]),
        kw04_python=Path(repo_root / str(inter["kw04_python"])),
        kw05_python=Path(repo_root / str(inter["kw05_python"])),
        paths=resolved_paths,
        relative_paths={k: str(v) for k, v in raw_paths.items()},
        expected_hashes={str(k): str(v) for k, v in raw["expected_hashes"].items()},
        expected_counts={str(k): int(v) for k, v in raw["expected_counts"].items()},
    )
