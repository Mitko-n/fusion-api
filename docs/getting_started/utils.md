# Utilities & Helpers Guide

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](../../LICENSE)
[![Development Status: Beta 0.9.5](https://img.shields.io/badge/Status-Beta%200.9.5-orange.svg)](https://pypi.org/project/fusion-api/)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Helper routines and utilities for handling CSV files, pretty printing, and credentials configuration.

---

## 1. Pretty Printing (`examples.common`)

The SDK provides `examples.common` for lightweight output formatting, while credentials are passed as a simple path (e.g., `".credentials/config.ini"`):

```python
from fusion_api import FusionClient
from examples.common import print_data

client = FusionClient(config_path=".credentials/config.ini", profile="tenant")

# Pretty-print data structures with intelligent truncation
print_data(endpoints, title="Active Endpoints", max_items=5)
```

---

## 2. Using `utils_api` (Optional Companion Package)

If you have `utils-api` installed, you can leverage advanced CSV and XML formatters:

```python
from utils_api import read_csv_to_list_of_dict, write_dict_to_csv

# Read CSV input
rows = read_csv_to_list_of_dict("endpoints_to_tag.csv")

# Export API results to CSV
write_dict_to_csv(endpoints["items"], "exported_inventory.csv")
```
