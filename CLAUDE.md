# MCP Blockchain Scanner

Multi-chain MCP server for whale detection and blockchain analysis via Etherscan V2 API.
Supports Ethereum and BSC, extensible to Polygon, Arbitrum, Base, and any EVM chain.

## Quick Commands
```bash
# Setup
make setup

# Run server
make run

# Test installation
make test

# Lint (requires flake8)
make lint

# Clean
make clean
```

## Domain Contexts
@.claude/context/api.md
@.claude/context/analysis.md

## Architecture
```
src/core/
  main.py               # Entry point
  server.py             # MCP tools (13 total)
  blockchain_service.py # Multi-chain API client (httpx, timeout=30s)
  whale_detector.py     # Whale analysis engine
  chains.py             # Chain registry + known addresses
  validators.py         # Input validation (address, positive, chain)
```

## MCP Tools
| Tool | Purpose |
|------|---------|
| check_balance | Get ETH balance |
| get_transactions | Transaction history |
| get_token_transfers | ERC20 transfers |
| get_contract_abi | Contract ABI |
| get_gas_prices | Current gas oracle |
| analyze_whale | Full whale analysis |
| detect_whale_class | Quick classification |
| compare_whales | Compare multiple addresses |
| discover_whale_movements | Recent large movements |
| discover_top_whales | Find whales via tx analysis |
| track_exchange_whales | Exchange deposit/withdrawal tracking |

## Critical Rules
<critical_rules>
- Never commit .env or API keys
- Maintain rate limiting (default 5 req/sec to Etherscan)
- All async functions use httpx client
- Wei to ETH conversion: `value / 10**18`
- Return formatted strings from MCP tools, not raw data
</critical_rules>

## Workflows
- Feature: `/project:feature {description}`
- Debug: `/project:debug {issue}`
- Review: `/project:review {scope}`
