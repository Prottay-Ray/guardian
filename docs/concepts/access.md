# Who can do what

Every person has an **account role**. Members also get an **access level** for each project or flow they work on.

## Account roles

| Role | Can do |
|---|---|
| **Member** | Sees only the projects and flows that they are added to |
| **Administrator** | Has full access to every project, and manages users, services, credentials and environments |

An administrator chooses the role when they [add the user](../console/people.md#add-a-user).

## Access levels

You give a member a level for a project, or for a single flow. Access to a project covers all of its flows. When somebody has both, the higher level counts. So the same person can be a Manager in one project and a Viewer in another.

| Can do | Viewer | Editor | Manager | Administrator |
|---|---|---|---|---|
| See flows, versions and history | ✓ | ✓ | ✓ | ✓ |
| Create and edit flows, finalize, delete drafts | | ✓ | ✓ | ✓ |
| Publish, start or cancel a version that waits, except in protected environments | | ✓ | ✓ | ✓ |
| The same in protected environments such as Production, archive and move flows, manage people | | | ✓ | ✓ |
| Create, change and delete projects | | | ✓ | ✓ |
| Assign services to projects | | | | ✓ |
| Manage accounts, services, credentials and environments, read the audit log | | | | ✓ |

A new member sees nothing until somebody adds them to a project or a flow.

## What is behind it

- **A flow can block every request of its services,** so only administrators decide which services a project may use.
- **Whoever sees a service also sees which flows check its requests,** also flows that they cannot open: the name, the project, where it runs in which mode, and whom to ask. So whoever is on call finds out who can block their service. What is in these flows stays hidden.
- **A service cannot be switched off or taken away from a project while a running flow needs it.** Guardian names the flows first.
- **A [coding agent](../agents/connect.md) always has less than the rights of its person.** It never changes what runs in Production.
- **What you cannot see looks as if it did not exist.** What you can see but not change is not offered, and the console says who can do it.
