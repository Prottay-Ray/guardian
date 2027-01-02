# Environments, services and projects

These words say where a flow runs, which requests it can check, and who looks after it.

```mermaid
flowchart TB
    subgraph organisation["Your installation"]
        direction TB
        subgraph project["Project: Shop"]
            flow["Flow: Booking"]
        end
        booking["booking-service"]
        payment["payment-service"]
    end
    flow -->|"has stages of"| booking
    flow -->|"has stages of"| payment
    flow -->|"version 3, Enforce"| dev["Development"]
    flow -->|"version 2, Monitor"| prod["Production<br/>protected"]
```

## Environments

An environment is a place where your services run. Every installation has **Development** and **Production**, which keep their names. An administrator can add staging environments between them, and rename or remove them.

The credential of a service decides which environment it is in. A run of one environment never works in another.

**An environment can be protected.** Then only managers and administrators change what runs there, [coding agents](../agents/connect.md) never do, and it has no audiences. Production is always protected, and Development never. Protect every other environment that has real users, such as a second region.

## Services

A service is one of your applications, such as `payment-service`. It has the same name in Guardian and in its own configuration. For each environment, it has [credentials](../console/services.md#create-a-credential) of its own, and can be limited to [allowed networks](../operate/networks.md#allowed-networks).

## Projects

A project has flows, the people who work on them, and the services that these flows may use. Use one for each team. The first project is called *Main*, and you can rename it.

Only administrators assign services to a project, because **a flow can block every request of its services**. Several projects can use the same service.

## Settings

When you publish a version, you create a setting. It says for one environment:

- Which **version** new runs use
- In which **[mode](modes.md)** the flow works there: *Monitor*, *Enforce* or *No checks*
- Whether the flow is **on or off**

Every environment has its own settings. So the same version can block requests in Staging, and only report them in Production.

## Audiences

Audiences separate teams that share an environment, such as several branches of the same application in Development. Outside protected environments, a setting can be limited to a list of audience IDs. An application that has one of them as `guardian.audience-id` uses this setting. Every other one uses the setting for the whole environment.

A flow across several services needs an instance of each with the same audience.
