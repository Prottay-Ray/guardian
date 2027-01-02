# 9. Work together

You invite a colleague, give them only as much access as they need, and see who did what.

**You need** the running example, and you are [signed in](2-read-a-flow.md#sign-in) as its administrator.

## Add a user

1. Choose **Users**, and then **Add user**.
2. Enter a name and an email address. An invented one such as `sam@example.com` is fine here.
3. Leave the role on **Member**, and choose **Add user**.

![The dialog Add a user, with the roles Member and Administrator.](../images/add-user-light.webp)

The example sends no emails. So choose **Create setup link**, and copy the link. In a real installation, you would pass it on to your colleague. Here, open it in a private window of your browser, choose a password, and sign in as Sam.

**You should see** that Sam sees no project and no flow. An account alone gives access to nothing.

## Give access

In your first window, go to **Projects**, then **Booking example**, and open the tab **People**.

1. Choose **Add people**.
2. Search for `Sam`, and choose the access **Editor**.

![The dialog Add people, with the access levels Viewer, Editor and Manager.](../images/add-people-light.webp)

Reload the window of Sam.

**You should see** the project with its flows. Sam can change flows and publish them to Development. At **Production**, the page says that only managers can publish there.

[Who can do what](../concepts/access.md) has all levels. To give somebody a single flow and not the whole project, use the tab **People** of that flow.

## See who did what

Choose **Audit log** on the left. Only administrators see it.

![The audit log: who published which version where, with the mode before and after.](../images/audit-log-light.webp)

**You should see** everything from the last lessons: the versions, the changes of the mode, and the new user. You can filter by person, action, environment and time. Nobody can change or delete an entry, not even an administrator.

Every flow also has a tab **History** for everybody who can see it. It only has what was published.

**Next:** [Let a coding agent prepare a flow](10-coding-agent.md)
