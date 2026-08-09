# Omni-Channel Presence Status Debug Prompt (for Agentforce Vibes)

**Context:** In PR1Org (AppleAirline SFDX project), the Omni-Channel widget only
shows "Busy" and "Offline" as presence status options — "Available" never
appears, even though every setting checked through the Setup UI looks
correct. This prompt is intended for Agentforce Vibes (IDE) to query the
underlying data model directly rather than relying on the Setup UI, since
the UI isn't surfacing the disconnect.

Saved on 2026-08-09 to fire once Vibes' rate limit resets.

---

I'm debugging why the Omni-Channel widget in Salesforce (org: PR1Org,
AppleAirline SFDX project) only shows "Busy" and "Offline" as presence
status options — "Available" never appears, even though every setting
checked through Setup UI looks correct. I need you to query the actual
data model directly, not the UI, to find the disconnect.

Please run these queries/checks against PR1Org:

1. Query `ServicePresenceStatus` — return all records with Id,
   DeveloperName, MasterLabel, IsOnline, IsActive (if that field exists)
   for statuses named "Available" and "Busy".
2. Query `ServicePresenceStatusChannel` — filtered by
   ServicePresenceStatusId matching the "Available" record from step 1.
   Confirm a record exists linking it to the "Case" ServiceChannel, and
   that its IsActive/Active field (if present) is true. Do the same for
   "Busy" as a comparison baseline.
3. Query `PresenceUserConfig` — return all records (there should be
   exactly 2: "Default Presence Configuration" and
   "PR2_Support_Agent_Config"). Return IsActive, and their Ids.
4. Query `PresenceConfigAssignment` or the relevant junction/assignment
   object linking `PresenceUserConfig` to Profile — confirm
   PR2_Support_Agent_Config is linked to the System Administrator
   ProfileId, and check whether Default Presence Configuration ALSO has
   an assignment record that might be silently taking precedence.
5. Check whether there's a required relationship between
   `PresenceUserConfig` and `ServicePresenceStatus` that I'm missing —
   i.e., does a Presence Configuration need to explicitly reference which
   Presence Statuses are allowed, separate from the Service Channel
   matching? Search Salesforce documentation/schema if needed.
6. Check my User record directly (username:
   pvanantha.3bd67aecd0cb@agentforce.com) for any Omni-Channel-related
   field or setting that could be suppressing status visibility — e.g.,
   `UserPreferencesOmniChannelDisabled__c`, disabled Service Presence
   Status Access at a Permission Set level even though Profile-level
   access is enabled, or any conflicting Permission Set.
7. Check the browser console network logs pattern — is there a known
   Apex/Aura/LWC controller (e.g., `PresenceStatusController` or similar)
   responsible for populating this dropdown? If so, is there any way to
   check for a thrown exception or empty query result server-side?

Give me the exact root cause based on what the queries return, and the
exact fix — a metadata change, a missing record I need to create, or a
reassignment.
