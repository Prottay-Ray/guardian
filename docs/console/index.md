# The console

In the console, people draw flows, try them out, and decide where they apply. Your users never touch it, and no request of theirs goes through it.

![The page of a project with its flows, and where each of them runs.](../images/project-light.webp)

| In the menu | What you do there | Who sees it |
|---|---|---|
| [**Projects**](projects.md) | Keep flows, services and people of a team together | Everybody, their own |
| [**Flows**](build-a-flow.md) | Build, [try out](try-out.md) and [publish](publish.md) flows, and see [whether they protect](flow-health.md) | Everybody, their own |
| [**Services**](services.md) | Connect an application, and see which flows can block it | Everybody, those of their projects |
| [**Environments**](environments.md) | Add staging environments, and protect them | Administrators |
| [**Users**](people.md) | Accounts and roles | Administrators |
| [**Audit log**](audit-log.md) | Who did what | Administrators |
| Your name | Your password, [coding agents](../agents/connect.md) and the theme | Everybody |

## The first flow

A new installation shows four steps under **Projects**: add a service, connect it, build a flow, publish it. [Protect your first service](../start/first-service.md) goes through them.

## Good to know

- **What you cannot do is not there.** Where you would look for it, a short text says who can do it.
- **Nothing is lost while you edit.** Your work is kept every time you pause. See [saving and conflicts](build-a-flow.md#saving).
- **You are signed out after 30 minutes without use,** and after 24 hours at the latest. Two minutes before the 30 minutes are over, the console asks whether you are still there.
- **Some actions ask again who you are,** such as creating a credential. With single sign-on, this opens a new tab, and what you entered stays.
- **Times are in the time zone of your browser.** Point at one to see it in UTC, as in the logs of a server.
- **Light, dark, or as the system:** choose under your name. It applies to this browser.
- **Everything works with the keyboard alone, and on a phone.** On a small window, the editor shows the flow as a list. [Accessibility](https://github.com/Prottay-Ray/guardian-console/blob/main/docs/accessibility.md) has our review with WCAG 2.2 AA.
- It works in current versions of Chrome, Edge, Firefox and Safari. For Safari, we only tested the engine, and not the app itself.
