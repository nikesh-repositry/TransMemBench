import os

# Privacy: Mem0 reports usage to PostHog unless this is set BEFORE mem0 is imported.
os.environ["MEM0_TELEMETRY"] = "False"
os.environ["ANONYMIZED_TELEMETRY"] = "False"
