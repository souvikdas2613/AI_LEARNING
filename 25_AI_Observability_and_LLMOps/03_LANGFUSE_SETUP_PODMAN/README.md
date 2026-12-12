# 03 – Langfuse setup (Podman)

Hands-on helpers for **25.3**.

**Langfuse on GitHub:** [github.com/langfuse](https://github.com/langfuse)  
**Repo to clone for self-host:** [github.com/langfuse/langfuse](https://github.com/langfuse/langfuse)

```bash
git clone https://github.com/langfuse/langfuse.git
```

| Guide | Purpose |
|-------|---------|
| [`../3_langfuse_setup_with_podman.md`](../3_langfuse_setup_with_podman.md) | **Part 25.3** — why Langfuse for RAG + Podman setup + troubleshooting |

| Script | Purpose |
|--------|---------|
| [`create_langfuse_env.sh`](./create_langfuse_env.sh) | Write `.env` secrets (run with cwd = langfuse clone root) |
| [`patch_compose_for_podman_compose.sh`](./patch_compose_for_podman_compose.sh) | Fix `docker-compose.yml` for **podman-compose** 1.x |
| [`set_compose_manual_restart.sh`](./set_compose_manual_restart.sh) | Set `restart: "no"` so Langfuse does not respawn with Podman; start with `podman compose up -d` only when you want it |

We do not vendor Langfuse’s `docker-compose.yml` in `AI_LEARNING` — use the upstream [langfuse/langfuse](https://github.com/langfuse/langfuse) repository.