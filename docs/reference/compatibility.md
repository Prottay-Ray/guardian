# Compatibility

## The parts of Guardian

Server, console and SDK are released together, with the same version number.

| Combination | Works |
|---|---|
| Server and console | Only with the same version |
| SDK and server | With the same major version, and a server that is at least as new as the SDK |

So update [the server first](../operate/update.md), and the services whenever it suits them.

## Your services

| What | Works with |
|---|---|
| Java | 17 or later |
| Spring Boot | 4, and 3.5. We recommend 4, because 3.5 gets no free updates any more |
| Web framework | Spring MVC. **Not WebFlux** |
| Redis for runs | A single Redis, with or without replica and Sentinel. Not Redis Cluster. [What it needs](../java-sdk/server-side-storage.md#set-up-redis) |
| Native images of GraalVM | Yes, [tried by hand](../java-sdk/applications.md#native-image) |
| Other languages | Planned, and not there yet. [The API for SDKs](sdk-api.md) is described for whoever wants to write one |

[Applications of every kind](../java-sdk/applications.md) has Spring Security, proxies, CORS and more.

### What stays the same in 1.x

An application that works with 1.0 also works with every later 1.x, without a change to its code, its properties or its dashboards:

| Stays the same | Can change in every version |
|---|---|
| Public classes and methods | Everything in a package called `internal`, and all of `guardian-core` |
| Properties, their types and defaults | Names of beans |
| Status and `code` of blocked requests | Texts in the log and in exceptions |
| Names and labels of the metrics, and the health | The form of cookies and of keys in Redis. The versions of 1.x understand each other |
| [The flow file](flow-file.md) | |

**New values can come.** So a `switch` over the reasons of a refusal needs a `default`, and a dashboard should not list all of them. [Decision 37](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#37-what-stays-the-same-in-1x) has the details.

Each library is published with a list of what it contains (SBOM, in the format of CycloneDX). For Java modules, the names are `io.github.prottayray.guardian.core`, `io.github.prottayray.guardian.spring` and `io.github.prottayray.guardian.spring.test`.

## Where Guardian runs

| What | Works with |
|---|---|
| Images | Linux on amd64 and arm64 |
| PostgreSQL and Redis of the server | [The versions in this guide](../operate/production.md#what-you-need) |
| Kubernetes | 1.30 or later, with Helm 3 |
| Browsers for the console | Current versions of Chrome, Edge, Firefox and Safari. For Safari, only the engine was tested, and not the app itself |
| Identity providers | Everyone that speaks OpenID Connect. [Which ones we know](../operate/single-sign-on.md) |
