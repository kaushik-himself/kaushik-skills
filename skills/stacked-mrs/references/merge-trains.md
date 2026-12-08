# Land large stacks with the GitLab merge train

Butler uses `master`, fast-forward squash merges, automatic rebase, and merge trains. The train runs pipelines for successive combinations of queued changes in parallel. GitLab can remove a failed entry and rebuild later entries without it. A descendant with a cumulative diff could then land the failed layer's changes under the descendant's MR.

## Prepare the reviewed layers

1. Fetch `origin` and map the stack bottom-up from the GitLab target branches and published heads. Save each MR's original target, reviewed source SHA, and `diff_refs.base_sha` before retargeting so the batch can be resumed. Confirm the scope, required approvals, review discussions, and CI on those heads.
2. Inspect each layer's original diff and its proposed diff against `master`. If the proposed diff includes changes from an unmerged predecessor, isolate the reviewed layer on the fetched `origin/master` in a scratch worktree. Use the MR diff's original base and head for the patch. This also works when a layer contains several commits.

   ```bash
   set -o pipefail
   git diff --no-ext-diff --no-textconv --binary --full-index "$original_base_sha" "$reviewed_sha" |
     git apply --3way --index && git diff --cached --check
   ```

   Run the block with a clean index and worktree at the fetched `master` SHA. On success, compare the staged diff with the original reviewed diff and commit it. When authorized to rewrite the MR branch, publish with `--force-with-lease=refs/heads/$source_branch:$reviewed_sha` to guard the original remote head. If the patch conflicts, changes meaning on its own, or still needs an earlier layer to land, use the bottom-up workflow for that dependency. A clean patch alone cannot prove independence. Review shared code, migrations, and other ordering requirements.
3. Retarget the eligible MRs to `master` with `glab mr update "$iid" --repo butlerinc/butler --target-branch master`. This can be batched for independent MRs. Read back the new target, source SHA, and diff. Recheck required approvals, discussions, and pipeline status after the retarget or push. Wait for GitLab to recalculate mergeability and for any required MR checks to pass. Keep GitLab as the source of truth for the prepared batch because `gs stack submit` can restore the previous targets.

## Handle hard dependencies

Wait for the necessary predecessors to merge, then fetch the new `origin/master` and apply the waiting child's recorded original diff there. Use the child's original base SHA even if a parent's source branch was rebuilt for the train. Publish, retarget, and validate only that waiting MR. Scope these operations to the affected branch so prepared or queued entries keep their heads and targets.

## Queue and monitor

Queue eligible MRs one at a time in bottom-up order. Start the next submission once the previous MR is confirmed on the train or already merged into `master`. There is no need to wait for the preceding train pipeline to finish. Process independent groups while a hard dependency waits to land.

```bash
project='projects/butlerinc%2Fbutler'
glab api --method POST "$project/merge_trains/merge_requests/$iid" \
  -f "sha=$approved_head_sha" -F squash=true
glab api "$project/merge_trains/merge_requests/$iid"
glab api "$project/merge_trains/master?scope=active&sort=asc" --paginate
```

An existing train entry should be monitored in place. If the add request times out, read back GitLab state before retrying. A changed head requires checking the new diff, approvals, and CI again. If GitLab rejects the entry, inspect the MR's merge status and train response to distinguish a pending check from a conflict, failed CI, or missing approval. Use the bottom-up workflow where GitLab requires a rebase that depends on an earlier merge.

Follow the train until every requested MR is merged or has a concrete blocker. On failure, confirm which entries GitLab removed or rebuilt. Diagnose the failed layer and recheck current heads and approvals before requeuing. Verify each MR's final state and target in GitLab. Land all changes through the normal GitLab merge train.

[GitLab merge train behavior](https://docs.gitlab.com/ci/pipelines/merge_trains/) · [GitLab merge train API](https://docs.gitlab.com/api/merge_trains/)
