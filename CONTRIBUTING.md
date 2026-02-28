# Developer Guide

Quick reference for contributing to MCP Multi-Chain Blockchain Scanner.

## Architecture

```
src/core/
├── server.py           # MCP tools (entry point)
├── blockchain_service.py # API client (Etherscan/BscScan)
├── whale_detector.py   # Analysis logic
├── chains.py           # Chain registry (extend here)
└── __init__.py         # Exports
```

## Quick Start

```bash
make setup              # Create venv, install deps
cp .env.example .env    # Configure API keys
make test               # Verify setup
make run                # Start server
```

## Adding a New Chain

1. Add to `chains.py`:
```python
CHAIN_REGISTRY["polygon"] = ChainConfig(
    name="Polygon",
    symbol="MATIC",
    api_url="https://api.polygonscan.com/api",
    api_key_env="POLYGONSCAN_API_KEY",
    explorer_url="https://polygonscan.com",
    chain_id=137,
)
```

2. Add known addresses (optional):
```python
KNOWN_WHALES["polygon"] = {"0x...": "Label"}
EXCHANGE_ADDRESSES["polygon"] = {"0x...": "Exchange"}
```

3. Update `.env.example` with new API key.

## Adding a New Tool

In `server.py`:
```python
@mcp.tool()
async def my_tool(address: str, chain: str = "ethereum") -> str:
    """Tool description.

    Args:
        address: ...
        chain: Blockchain network (ethereum, bsc)
    """
    service = _get_service(chain)
    # ... implementation
    return f"{_format_chain_header(chain)} Result"
```

## Code Style

```bash
make lint     # Check with ruff
make format   # Auto-fix
```

Rules:
- Type hints required
- No emojis in code (use text: `[!]`, `[OK]`)
- Docstrings on public functions
- Keep functions under 50 lines

## Testing

```bash
make test     # Basic import test
# Manual: run server, test via MCP client
```

## MCP Client Config

```bash
make config-claude  # Claude Desktop snippet
make config-codex   # GPT Codex snippet
```

## API Rate Limits

- Free tier: 5 req/sec (default)
- Adjust via `RATE_LIMIT` env var
- Service handles rate limiting internally

## Common Issues

| Issue | Fix |
|-------|-----|
| Module not found | `make setup` |
| API key error | Check `.env`, get key from etherscan.io/bscscan.com |
| Rate limit | Lower `RATE_LIMIT` in `.env` |
| Unknown chain | Add to `chains.py` |

## PR Checklist

- [ ] `make lint` passes
- [ ] `make test` passes
- [ ] Docstrings added
- [ ] No emojis in code
- [ ] Updated `.env.example` if new env vars
