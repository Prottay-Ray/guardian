# Replace the key

Replace the key that protects the cookies in three steps, so that no user notices. Each step is a deployment of **all services of the flows**, and the metric `guardian_keys` says when it is complete everywhere. The examples replace `k1` with `k2`. `job` stands for the label that your instances have in Prometheus.

1. **Add the new key.** Create it with `openssl rand -base64 32`, put it into `GUARDIAN_KEYS_K2`, and set `guardian.active-key-id=k1`, so that the old one is still used. The step is complete when every instance accepts the new key. This shows instances that do not have it yet:

   ```text
   guardian_keys{key_id="k1"} unless on (job, instance) guardian_keys{key_id="k2"}
   ```

   Also check that it is the same key everywhere. This has to be 1:

   ```text
   count(count by (fingerprint) (guardian_keys{key_id="k2"}))
   ```

2. **Use the new key.** Set `guardian.active-key-id=k2`. The step is complete when this shows nothing:

   ```text
   guardian_keys{key_id="k1",active="true"}
   ```

3. **Remove the old key,** but not before the last run that has it has ended: 24 hours after step 2 was complete when all flows only use `CLIENT` storage, otherwise after the longest time that a run can stay in Redis, which is never more than 30 days. The step is complete when this shows nothing:

   ```text
   guardian_keys{key_id="k1"}
   ```

**Do not begin step 2 early.** An instance without the new key cannot read the cookies that the others write, so its users would have to start again. The queries only see instances that Prometheus asks, so compare their number with the number that should be running.

The fingerprint is the one in the log at the start. It says nothing about the key. When you replace the key because somebody else has it, do not wait in step 3: remove the old one at once. All users in the middle of a flow then start again.
