#!/usr/bin/env python3
"""Install a local personal plugin without changing another repository."""
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

source = Path(__file__).resolve().parents[1]
home = Path.home()
destination = home / ".codex/plugins/kausen-sonar"
marketplace = home / ".agents/plugins/marketplace.json"
destination.parent.mkdir(parents=True, exist_ok=True)
if destination.exists():
    if "--upgrade" not in sys.argv[1:]:
        raise SystemExit(f"Existing installation preserved: {destination}; use --upgrade for a recoverable replacement")
    backup = destination.with_name(destination.name + ".backup-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"))
    destination.rename(backup)
shutil.copytree(source, destination, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".venv"))
marketplace.parent.mkdir(parents=True, exist_ok=True)
data = json.loads(marketplace.read_text()) if marketplace.exists() else {"name": "personal", "plugins": []}
entry = {"name": "kausen-sonar", "source": {"source": "local", "path": "./.codex/plugins/kausen-sonar"}, "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}, "category": "Productivity"}
data["plugins"] = [item for item in data["plugins"] if item.get("name") != "kausen-sonar"] + [entry]
marketplace.write_text(json.dumps(data, indent=2) + "\n")
print(json.dumps({"plugin": str(destination), "marketplace": str(marketplace), "note": "Restart desktop app and install from Personal source to activate in new chats"}))
