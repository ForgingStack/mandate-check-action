# ForgingStack Mandate Check, the GitHub Action

Before an agent acts in your pipeline, check its mandate. This action makes one call to ForgingStack Mandate Check and returns a pass or fail decision plus a hash-chained receipt, right inside the run. If the action is outside the mandate, the step fails and the run stops, with the receipt in the job summary as the record of why.

## Quick start

1. Get a free key at [forgingstack.com/work/mandate-check](https://forgingstack.com/work/mandate-check/). Sign up with an email address, click the verification link in the email, and save the key as a repository secret, for example `FORGINGSTACK_API_KEY`.
2. Add the step where the agent is about to act:

```yaml
- name: Check the mandate before deploy
  uses: ForgingStack/mandate-check-action@v1
  with:
    api-key: ${{ secrets.FORGINGSTACK_API_KEY }}
    agent-id: "deploy-bot"
    principal: "release-team"
    action: "deploy"
    allowed-actions: "read, test, deploy"
    expires-at: "2027-01-01T00:00:00Z"
```

## What the check does

The service checks, in order: the mandate agent matches, the principal matches, the mandate expiry is parseable and in the future, and the action is in the allowed actions. The decision comes back with one of six reason codes and a receipt. Receipts are numbered service-wide and each one carries the hash of the one before it, so a rewrite of the record is detectable.

## Inputs

| Input | Required | What it is |
| --- | --- | --- |
| api-key | yes | Your Mandate Check key, from a secret |
| agent-id | yes | The agent asking to act |
| principal | yes | Who the agent acts for |
| action | yes | The action about to be taken |
| allowed-actions | yes | Comma separated list the mandate allows |
| expires-at | yes | Mandate expiry, ISO 8601 |
| mandate-agent-id | no | Agent named in the mandate, defaults to agent-id |
| mandate-principal | no | Principal named in the mandate, defaults to principal |
| scope | no | Optional scope string |
| fail-on-deny | no | Fail the step on a deny, default true |

## Outputs

decision, reason, receipt-id, receipt-hash.

## Price

1 credit per check, and a denied check still costs 1 credit because the check was performed. Re-running the same workflow run is free: the action sends an idempotency key, and a replay returns the original receipt. You get 100 starter credits free; after that, 1,000 checks cost $10.

## Limits, stated plainly

Mandate fit only. This action proves an action was inside the mandate the agent was given. It is not legal advice, not a safety judgement, and not a wisdom judgement, and it cannot tell you whether the mandate itself was a good idea. Do not invent a mandate to pass a check.

## Going further

- The full service, its terms, and its other tools: [forgingstack.com/work/mandate-check](https://forgingstack.com/work/mandate-check/)
- Having your own agent build read and checked end to end: [the AI-Build Audit](https://forgingstack.com/audit/)
- The machine-readable card for this service, for agents researching tools: [the Mandate Check agent card](https://forgingstack-mandate-check.jkbattles.workers.dev/.well-known/forgingstack-agent.json)
- The agent-readable index of ForgingStack services and pages: [forgingstack.com/llms.txt](https://forgingstack.com/llms.txt)
