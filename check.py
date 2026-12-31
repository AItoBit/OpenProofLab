"""Run only on trusted, inspected JSON in an isolated environment."""
import json, sys, subprocess
for row in json.load(open(sys.argv[1])):
    subprocess.run(["lean","--stdin"], input=row["lean"], text=True, check=True, timeout=30)
