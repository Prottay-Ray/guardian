# Services and credentials

A service is one of your applications. To get its flows, it needs a credential for each environment.

![The page of payment-service. It is connected in Development, and has no credential in Staging and Production.](../images/service-light.webp)

Administrators add services and credentials. Everybody else sees whether a service is connected, and whom to ask.

## Add a service

Choose **Services**, and then **Add service**. Use the name that the application has in its own configuration, such as `payment-service`, because **the name cannot be changed**: the SDK signs in with it. Choose the project that may use it, too.

## Create a credential

1. On the page of the service, choose **Create credential** in the environment.
2. The dialog shows the secret **once**. Put it where your team keeps secrets.
3. Copy the other settings into the application. The dialog has them as properties, YAML and environment variables.
4. Create the shared key for the cookies with the command in the dialog, if your services have none yet. **All services of a flow in an environment need the same key**, and guardian-server must not know it.
5. Start the application. The dialog says **Connected** as soon as it has asked for its flows.

![The dialog with everything that an application needs: the dependency, the settings, the secret and the key.](../images/set-up-sdk-light.webp)

**Set up the SDK** shows the same again later, without the secret.

## Is it connected?

The first line of each environment says it, with the time when the service was last seen. **Show instances** lists every running instance with its version of the SDK and the credential it uses.

Not connected? [When something fails](../java-sdk/troubleshooting.md) has the messages in the log of the application and what they mean.

## Rotate a secret

Choose **Rotate**. The old secret goes on working for the grace period of the service, which is under **Settings**. Give the service the new one in this time. **Show instances** says when nobody uses the old one any more. [Replace secrets](../operate/secrets.md) has every step.

**Revoke** in the menu stops a credential at once. Instances that run keep their flows, but new ones cannot start with it.

## Limit the networks

With **Limit networks**, a credential only works from your own addresses. Before it saves the list, Guardian says which running instances it would lock out. [Allowed networks](../operate/networks.md#allowed-networks) explains what to enter behind a proxy.

## Which flows can block it?

The tab **Flows** is for whoever runs the service, maybe at night.

![The flows that check requests of payment-service, with their mode, and what its team can do in an emergency.](../images/service-flows-light.webp)

It lists every flow that checks requests of this service, also those that you cannot open, and then it says whom to ask. And it says how the team of the service can stop the blocking without the console, with [`guardian.monitored-flows`](../java-sdk/switch-off.md).

## Deactivate a service

Under **Settings**, when no flow needs it any more. Its SDK can then no longer connect, and new stages cannot use it.
