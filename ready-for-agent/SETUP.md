# Setup

One-time setup for [`ready-for-agent`](SKILL.md): the agent server, and each repo it watches.

## Server

1. **GitHub auth**: `gh auth login` as the account the server acts as, with `repo` and `workflow` scopes.
2. **Skills**: install this skill and the ones the worker chains into:

   ```bash
   npx skills@latest add captains-chest/skills -g --skill ready-for-agent -y
   npx skills@latest add t3dotgg/tstack -g --skill sol-loop file-pr babysit-pr leaving-pr-comments -y
   ```

3. **Projects**: clone each repo with `t3_project_clone` and register it with `t3_project_create`. Record each `projectId` in the config.
4. **Config**: write `~/.config/ready-for-agent/config.json` (below).
5. **Schedule**: create a T3 scheduled task, every 15 minutes, with the prompt `Use the ready-for-agent skill and follow DISPATCH.md.` and `freshSession: true`. `schedule_task` takes no model: its runs use the model of the thread that created the task, and every run reuses the one thread from the first run. To run the dispatcher on a cheap model, launch a thread on that model (`t3_thread_launch` with `modelSelection`) and have it create the task. To change the model later, delete the task and create it again from a thread on the new model. For faster pickup, point a GitHub repo webhook (`issues` and `pull_request` events) at the task's `webhookUrl`. The payload is only a nudge, since the dispatcher re-reads GitHub on every run.
6. **Uptime**: run T3 Code as a service that restarts on boot.

### Config

```json
{
  "model": "claude-opus-5.5",
  "providerInstanceId": "<from orchestrator_capabilities>",
  "maxConcurrent": 2,
  "maxJobHours": 6,
  "trustedLabelers": ["captainDuckay"],
  "repos": [
    { "repo": "captains-chest/skills", "projectId": "<t3 project id>", "mergeMode": "human" }
  ]
}
```

`mergeMode` is `human` or `auto` (see [Merge gate](SKILL.md#merge-gate)). Raise it to `auto` one repo at a time.

## Repo

1. **Labels**: create every label the contract uses (`--force` updates existing ones):

   ```bash
   gh label create ready-for-agent -R <repo> --force -c 5319E7 -d "Fully specified, ready for an AFK agent"
   gh label create agent:working   -R <repo> --force -c FBCA04 -d "Claimed by the agent server"
   gh label create agent:review    -R <repo> --force -c 0E8A16 -d "Agent PR waiting on a human merge"
   gh label create needs-info      -R <repo> --force -c D876E3 -d "Waiting on reporter for more information"
   gh label create ready-for-human -R <repo> --force -c 1D76DB -d "Requires human implementation"
   gh label create wontfix         -R <repo> --force -c FFFFFF -d "Will not be actioned"
   ```

2. **Agent docs**: `AGENTS.md` names the checks to run and any setup the server needs.
3. **Branch ruleset**: require PRs and the CI checks on the default branch. If the server uses a human's token, leave required approvals off: GitHub rejects self-approval, so the human-in-the-loop step is the human's merge. A separate machine account for the server removes this limit.
4. **Dependabot**: route majors to the agent and auto-merge the rest. In `.github/workflows/dependabot-auto-merge.yml`, after the `fetch-metadata` step (`id: meta`), use:

   ```yaml
         - name: Enable auto-merge for patch and minor
           if: steps.meta.outputs.update-type != 'version-update:semver-major'
           run: gh pr merge --auto --squash "$PR_URL"
           env:
             PR_URL: ${{ github.event.pull_request.html_url }}
             GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}

         - name: Queue majors for the agent
           if: steps.meta.outputs.update-type == 'version-update:semver-major' && github.event.action != 'synchronize'
           run: gh pr edit "$PR_URL" --add-label ready-for-agent
           env:
             PR_URL: ${{ github.event.pull_request.html_url }}
             GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
   ```

   `update-type` is the highest semver change in the PR, so a group containing one major goes to the agent. Skipping `synchronize` keeps a Dependabot rebase from queuing a job a second time.
5. **Server config**: add the repo to `repos` with `mergeMode: "human"`.
