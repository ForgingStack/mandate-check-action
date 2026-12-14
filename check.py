#!/usr/bin/env python3
"""ForgingStack Mandate Check, GitHub Action wrapper.

Calls the public Mandate Check service with the user's own API key and
reports the decision and receipt. Standard library only. This wrapper
contains no part of the service itself; it speaks only the public API
documented at https://forgingstack.com/work/mandate-check/
"""
import json
import os
import sys
import urllib.request
import urllib.error

API_URL = os.environ.get("MC_API_URL", "https://forgingstack-mandate-check.jkbattles.workers.dev")
USER_AGENT = "ForgingStack-Mandate-Check-Action/1.0"


def env(name, default=""):
    return os.environ.get(name, default).strip()


def fail_step(message):
    print(f"::error::{message}")
    sys.exit(1)


def main():
    api_key = env("MC_API_KEY")
    if not api_key:
        fail_step("Missing input: api-key. Add your ForgingStack Mandate Check key as a repository secret and pass it as api-key. Get a free key (100 starter credits) at https://forgingstack.com/work/mandate-check/")

    agent_id = env("MC_AGENT_ID")
    principal = env("MC_PRINCIPAL")
    action = env("MC_ACTION")
    allowed_raw = env("MC_ALLOWED_ACTIONS")
    expires_at = env("MC_EXPIRES_AT")
    missing = [n for n, v in [("agent-id", agent_id), ("principal", principal), ("action", action), ("allowed-actions", allowed_raw), ("expires-at", expires_at)] if not v]
    if missing:
        fail_step(f"Missing required input(s): {', '.join(missing)}")

    allowed = [a.strip() for a in allowed_raw.split(",") if a.strip()]
    body = {
        "agent_id": agent_id,
        "principal": principal,
        "action": action,
        "mandate": {
            "agent_id": env("MC_MANDATE_AGENT_ID", agent_id) or agent_id,
            "principal": env("MC_MANDATE_PRINCIPAL", principal) or principal,
            "allowed_actions": allowed,
            "expires_at": expires_at,
        },
    }
    scope = env("MC_SCOPE")
    if scope:
        body["mandate"]["scope"] = scope

    headers = {
        "X-API-Key": api_key,
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
    }
    run_id = env("GITHUB_RUN_ID")
    if run_id:
        headers["Idempotency-Key"] = f"gha-{run_id}-{env('GITHUB_RUN_ATTEMPT', '1')}"

    req = urllib.request.Request(
        API_URL.rstrip("/") + "/v1/check-mandate",
        data=json.dumps(body).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            receipt = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:300]
        if e.code == 401:
            fail_step(f"Mandate Check refused the key (401): {detail}. Check that the key is correct and that its verification email link was clicked.")
        if e.code == 402:
            fail_step(f"Mandate Check reports no credits left (402): {detail}. Top up at https://forgingstack.com/work/mandate-check/")
        fail_step(f"Mandate Check call failed ({e.code}): {detail}")
    except urllib.error.URLError as e:
        fail_step(f"Could not reach Mandate Check: {e.reason}")

    decision = receipt.get("decision", "")
    reason = receipt.get("reason", "")
    receipt_id = receipt.get("receipt_id", "")
    receipt_hash = receipt.get("receipt_hash", "")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    lines = [
        "## ForgingStack Mandate Check",
        "",
        f"- Decision: **{decision}** ({reason})",
        f"- Agent: {agent_id} · Principal: {principal} · Action: {action}",
        f"- Receipt: {receipt_id} · Hash: {receipt_hash}",
    ]
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(f"decision={decision}\nreason={reason}\nreceipt-id={receipt_id}\nreceipt-hash={receipt_hash}\n")

    print(f"Mandate Check decision: {decision} ({reason}), receipt {receipt_id}")
    if decision != "pass" and env("MC_FAIL_ON_DENY", "true").lower() == "true":
        fail_step(f"Mandate Check denied this action: {reason}. Receipt {receipt_id}.")
    sys.exit(0)


if __name__ == "__main__":
    main()
