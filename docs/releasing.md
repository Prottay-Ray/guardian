# Releasing Guardian

This page is for the owner of the repositories. It has every step to version 1.0.0, in order, and then the steps of every later release.

**A tag publishes.** Pushing a tag such as `v1.0.0` to a repository runs all of its checks, and then publishes that version. Nothing else publishes anything.

| Repository | `v1.0.0` publishes | `v1.0.0-rc.1`, a release candidate for testing |
|---|---|---|
| guardian-server, guardian-console | The image on ghcr.io as `1.0.0` and `1.0`, for amd64 and arm64 | The image as `1.0.0-rc.1` only |
| guardian-java-sdk | A signed bundle at Maven Central. It waits there until you choose **Publish** | Nothing. The unsigned bundle is a file of the run |
| guardian | The Helm chart on ghcr.io as `1.0.0` | The chart as `1.0.0-rc.1` |

Each of them also creates a release on GitHub, with the text of its changelog. A version that exists is never replaced, and there is no `latest`.

Server, console and SDK have one version number. Release them in this order, because each one can need the one before: **guardian-server, guardian-console, guardian-java-sdk, guardian**.

## Before the first release

### 1. Set up the repositories

This gives all four the same rules and descriptions. The first command only shows what the second one sets:

```bash
python3 .github/set_up_repositories.py
```

```bash
python3 .github/set_up_repositories.py --apply
```

| Rule | For you | For everybody else |
|---|---|---|
| Only you merge a pull request or push to `main`. Others can open pull requests | You can | Applies |
| `main` changes only through a pull request with green checks and your review | You can push without one | Applies |
| `main` cannot be deleted, and its history cannot be rewritten | Applies | Applies |
| Only you create a tag `v*`, because it starts a release | You can | Applies |
| A tag `v*` cannot be changed or deleted | Applies | Applies |

The script also switches on private reports of vulnerabilities, which `SECURITY.md` tells people to use, and lets GitHub refuse a push that contains a secret. Run it again whenever you change it.

GitHub cannot set one thing by script: the picture that people see when somebody shares a link. In each repository, upload [social-preview.png](images/social-preview.png) below *Settings*, *General*, *Social preview*.

### 2. Prepare Maven Central

Follow [the page of the SDK](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/releasing.md#before-the-first-release). It has the account, the signing key and the secrets. The images and the chart need no account and no secret.

### 3. Try a release candidate

The repositories are public, so everybody can see a release candidate. GitHub marks it as a pre-release. Do these steps in order:

1. In guardian-server, and then in guardian-console, push the tag and wait for the release to finish:

   ```bash
   git tag -s v1.0.0-rc.1 -m "Version 1.0.0-rc.1" && git push origin v1.0.0-rc.1
   ```

2. Open the packages `guardian-server` and `guardian-console` below *Packages* of your account. When one is private, make it public in its settings. This cannot be undone. The release of this repository stops when it cannot get the images without signing in.
3. Push the same tag in guardian-java-sdk, and then in this repository. Wait for each release to finish.
4. Make the package `charts/guardian` public in the same way.
5. Start the images, in this repository:

   ```bash
   GUARDIAN_VERSION=1.0.0-rc.1 docker compose up --no-build --wait
   ```

It uses the ports 3000 and 8080. The [quickstart](start/quickstart.md) says how to choose others, and how to go on from there. Use everything that matters to you, best on a computer that has never seen Guardian. When something is wrong, correct it on `main` and try `v1.0.0-rc.2`.

## Every release

1. **Checks:** the newest commit on `main` is green in all four repositories, also *Everything together* here and the end-to-end tests of guardian-console.
2. **Documentation:** take [all pictures again](../CONTRIBUTING.md#pictures), which also tries the tutorials in the console. Look at the pictures that changed, and push them.
3. **Changelogs:** in each repository, rename `[Unreleased]` to the version and the date, such as `## [1.0.0] - 2027-01-31`, and add an empty `[Unreleased]` above. In this repository, also change the version in the places [below](#where-this-repository-names-a-version). Push it. *Everything together* here cannot get the new images yet, but it builds them from the sources, so it has to be green as well.
4. **See whether the release would accept it,** in each repository. This prints the text of the release, or says what is missing:

   ```bash
   python3 .github/release_notes.py v1.0.0
   ```

5. **Tag guardian-server,** signed with your key, and wait until its release has finished:

   ```bash
   git tag -s v1.0.0 -m "Version 1.0.0" && git push origin v1.0.0
   ```

6. **Tag guardian-console** with the same command.
7. **Tag guardian-java-sdk** with the same command. When its release has finished, look at the files at [Maven Central](https://central.sonatype.com/publishing/deployments) and choose **Publish**. A version stays there forever, so read [the page of the SDK](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/releasing.md#every-release) first.
8. **Tag this repository** with the same command. The release stops when the images of the version are missing or not public.

### Where this repository names a version

| File | Before the first release | From 1.0.0 on |
|---|---|---|
| [compose.yaml](../compose.yaml) | `${GUARDIAN_VERSION:-main}`, twice, which is built from the sources | The version, so that everybody starts the images of the release |
| [deploy/helm/guardian/Chart.yaml](../deploy/helm/guardian/Chart.yaml) | `1.0.0` is there already | `version` and `appVersion`. The release takes both from the tag |
| [Guardian on Kubernetes](operate/kubernetes.md) and [Guardian in production](operate/production.md#images) | Say how to build the images | Say where the images and the chart are |
| [The quickstart](start/quickstart.md), [lesson 1](tutorials/1-start-and-cheat.md) and [the README](../README.md) | Say that the first start builds the images | Remove it |
| [Protect your first service](start/first-service.md) | Step 2 builds the SDK | Only the dependency with its version is left |
| [SECURITY.md](../SECURITY.md) and [status.md](status.md) | Say that Guardian has not been released | Remove it |

## When something goes wrong

- **A check fails after the tag was pushed:** nothing was published. When the reason is outside of the code, such as a registry that is down, choose **Re-run failed jobs**. Otherwise correct it on `main` and use the next number, because a tag cannot move.
- **A published version is wrong:** release the next one, and say in the changelog what was wrong with the last. The images and the SDK of the old version stay, so that running installations can go back.
