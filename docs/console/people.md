# People and access

An account lets somebody sign in, and nothing more. Then they get an access level for projects or single flows. [Who can do what](../concepts/access.md) has all roles and levels.

## Add a user

Administrators choose **Users**, and then **Add user**.

![The dialog with name, email address, and the roles Member and Administrator.](../images/add-user-light.webp)

The new user needs a link to choose a password:

- **With [email](../operate/email.md)**, Guardian sends it, together with a code.
- **Without email**, choose **Create setup link** and pass it on yourself. It works once, for 24 hours. A new link replaces the one before.

With [single sign-on](../operate/single-sign-on.md), people sign in with the account of your company and need no password.

## Give access

Managers open the tab **People** of a project or of a flow, and choose **Add people**.

![Adding Sam as an Editor of a project.](../images/add-people-light.webp)

- **In a project:** for all of its flows, also for new ones.
- **In a flow:** for this flow only. The person finds it under **Shared with me** and does not see the rest of the project.

It applies at once. The second list on the page shows who else has access, and why.

## Change an account

Under **Users**, select a person to change their name, role or email address.

- **Only administrators can change an email address,** because links for passwords go there. The sessions, the open links and the agents of the person end, and the password stays.
- **Did an invitation go to a wrong address, and a stranger accepted it?** Then a new address does not help, because the stranger knows the password. Deactivate the account, and invite the person again.

## When somebody leaves

Deactivate the account. All sessions and [coding agents](../agents/connect.md) of the person end at once, and their name stays in the history. Also [rotate the secrets](services.md#rotate-a-secret) that they knew.

One administrator always stays. If nobody can sign in any more, there is an [emergency account](../operate/single-sign-on.md).
