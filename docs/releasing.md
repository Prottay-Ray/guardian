# Releasing Guardian

This page is for the owner of the repositories. It has every step from the private repositories to version 1.0.0, in order. Nothing publishes by itself: each workflow is started by hand and asks before it publishes.

Server, console and SDK have one version number and are released together, the server first. A new console or SDK can need something that only the new server has.

## Before the first release

### 1. Look at what becomes public

The whole history of a repository becomes public with it, not only the newest files. Every commit also names its author with an email address. See which ones they are:

```bash
git log --all --format='%ae%n%ce' | sort | uniq -c
```

Changing an address later means rewriting the history, and every copy and every link to a commit breaks. So look at it before the next step. Pull requests also keep old commits forever, even when no branch has them any more.

### 2. Make the repositories public

Do it for all four, in any order:

```bash
gh repo edit Prottay-Ray/guardian --visibility public --accept-visibility-change-consequences
```

```bash
gh repo edit Prottay-Ray/guardian-server --visibility public --accept-visibility-change-consequences
```

```bash
gh repo edit Prottay-Ray/guardian-console --visibility public --accept-visibility-change-consequences
```

```bash
gh repo edit Prottay-Ray/guardian-java-sdk --visibility public --accept-visibility-change-consequences
```

Then, in the settings of each repository:

- Switch on **Private vulnerability reporting**. `SECURITY.md` tells people to use it.
- Protect `main`: no force pushes, no deletion, and the checks have to pass.
- Add a rule for tags `v*` that forbids to change and delete them.

If you want to wait with this, two secrets make the tests across repositories run in CI already. Both hold a fine-grained token that can only read the contents of the other repositories: `GUARDIAN_READ_TOKEN` in this repository, and `GUARDIAN_SERVER_TOKEN` in guardian-console.

### 3. Run what could not run before

These tests need all repositories, and skip themselves as long as they cannot read them:

```bash
gh workflow run together.yml --repo Prottay-Ray/guardian
```

```bash
gh workflow run e2e.yml --repo Prottay-Ray/guardian-console
```

Then follow the [quickstart](quickstart.md) and the [booking example](../examples/booking/README.md) on a computer that has never seen Guardian, exactly as they are written.

### 4. Prepare the places where releases go

| Where | What |
|---|---|
| guardian-server and guardian-console | In the settings, create the environment `images`. Allow only tags with the pattern `v*`, and add yourself below "Required reviewers". No secret is needed. Do it before the first release: GitHub creates a missing environment by itself, without a reviewer, and then the release publishes without asking you |
| Maven Central | [Account, signing key and token](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/releasing.md#before-the-first-release) |

## Every release

1. **Check:** CI of all four repositories is green for the newest commit on `main`, also *Everything together* and the end-to-end tests of the console.
2. **Changelogs:** in each repository, rename `[Unreleased]` to the version and the date, such as `## [1.0.0] - 2027-01-31`, and add an empty `[Unreleased]` above.
3. **guardian-server:** create the tag, signed with your key, and start the release. It runs all checks, asks you, and then publishes the image for amd64 and arm64:

   ```bash
   git tag -s v1.0.0 -m "Version 1.0.0" && git push origin v1.0.0
   ```

   ```bash
   gh workflow run release.yml --ref v1.0.0
   ```

   The very first time, add `-f first_release=true`. The registry may answer `403 Forbidden` for an image that was never published, and the release stops when it cannot tell whether the version exists.

4. **guardian-console:** the same two commands there.
5. **After the first release only:** GitHub creates both packages as private. Open them below *Packages* of your account and make them public. This cannot be undone.
6. **guardian-java-sdk:** follow [its own page](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/releasing.md#every-release), because a version on Maven Central stays there forever.
7. **This repository:** change the version in the places below, wait for CI, and create the signed tag `v1.0.0` here too.
8. **GitHub:** create a release from each tag, with the text of its changelog.

### Where this repository names a version

| File | Before the first release | From 1.0.0 on |
|---|---|---|
| [compose.yaml](../compose.yaml) | `${GUARDIAN_VERSION:-main}`, twice, which is built from the sources | The version, so that everybody starts the images of the release |
| [deploy/helm/guardian/Chart.yaml](../deploy/helm/guardian/Chart.yaml) | `1.0.0` is there already | `version` and `appVersion` |
| [The README of the chart](../deploy/helm/guardian/README.md) and [production.md](production.md#images) | Say how to build the images | Say where the images are |
| [quickstart.md](quickstart.md) | Says that the first start builds the images | Remove it |
| [connect-a-service.md](connect-a-service.md) | Step 2 builds the SDK | Only the dependency with its version is left |
| [SECURITY.md](../SECURITY.md) and [status.md](status.md) | Say that Guardian has not been released | Remove it |

## When a release is wrong

A published version never changes, and people may use it already. Release the next one, and say in the changelog what was wrong with the last. The images and the SDK of the old version stay, so that running installations can go back.
