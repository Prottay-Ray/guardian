# Environments

*Development* and *Production* always exist. Between them, administrators can add as many staging environments as your company has.

## Add a staging environment

Choose **Environments**, and then **Add staging environment**. Afterwards, every service that runs there needs [a credential for it](services.md#create-a-credential), and your services need [a key of their own](../java-sdk/replace-the-key.md) in it. So a cookie from Staging never works in Production.

## Protect an environment

Protect every environment that has real users, such as a second region. *Production* always is. In a protected environment:

- Only managers and administrators change what runs there
- [Coding agents](../agents/connect.md) never change anything
- There are no settings for [audiences](../concepts/environments.md#audiences)

## Share Development between teams

When several teams use one environment, each can have its own version of a flow. Give the applications of a team the property `guardian.audience-id=team-a`, and [publish](publish.md) to **Only some audiences** with `team-a`. Everybody else uses the setting for the whole environment.

Every service in the flow needs an instance with this audience.
