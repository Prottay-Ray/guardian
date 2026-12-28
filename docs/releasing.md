# Releasing Guardian

This page is for the owner of the repositories. It has every step from the private repositories to version 1.0.0, in order, and then the steps of every later release.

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

On some plans, GitHub has no rules for private repositories. The script then says which ones are missing. Run it again as soon as the repositories are public.

### 2. Prepare Maven Central

Follow [the page of the SDK](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/releasing.md#before-the-first-release). It has the account, the signing key and the secrets. The images and the chart need no account and no secret.

### 3. Try a release candidate

The repositories can still be private. Do this in each repository, in the order from above, and wait for each release to finish:

```bash
git tag -s v1.0.0-rc.1 -m "Version 1.0.0-rc.1" && git push origin v1.0.0-rc.1
```

The images are private at first, so sign in to get them:

```bash
gh auth refresh --scopes read:packages
```

```bash
gh auth token | docker login ghcr.io --username Prottay-Ray --password-stdin
```

Then start them, in this repository:

```bash
GUARDIAN_VERSION=1.0.0-rc.1 docker compose up --no-build --wait
```

It uses the ports 3000 and 8080. The [quickstart](quickstart.md) says how to choose others, and how to go on from there. Use everything that matters to you, best on a computer that has never seen Guardian. When something is wrong, correct it on `main` and try `v1.0.0-rc.2`.

### 4. Look at what becomes public

The whole history of a repository becomes public with it, not only the newest files. Every commit also names its author with an email address. See which ones they are:

```bash
git log --all --format='%ae%n%ce' | sort | uniq -c
```

Changing an address later means rewriting the history, and every copy and every link to a commit breaks. So look at it before the next step. Pull requests also keep old commits forever, even when no branch has them any more. The runs of the workflows and their logs become public too.

### 5. Make the repositories public

```bash
gh repo edit Prottay-Ray/guardian-server --visibility public --accept-visibility-change-consequences
```

```bash
gh repo edit Prottay-Ray/guardian-console --visibility public --accept-visibility-change-consequences
```

```bash
gh repo edit Prottay-Ray/guardian-java-sdk --visibility public --accept-visibility-change-consequences
```

```bash
gh repo edit Prottay-Ray/guardian --visibility public --accept-visibility-change-consequences
```

Then:

1. Run the script of step 1 again. It now also switches on private reports of vulnerabilities, which `SECURITY.md` tells people to use.
2. Open the packages `guardian-server`, `guardian-console` and `charts/guardian` below *Packages* of your account. In the settings of each, make it public. This cannot be undone. You can delete the release candidates there.
3. Delete the secrets `GUARDIAN_READ_TOKEN` of guardian and `GUARDIAN_SERVER_TOKEN` of guardian-console, and both tokens in the settings of your account. They only let the tests read the private repositories.
4. Look at the first results of *Code scanning*, which does not run in a private repository.

## Every release

1. **Checks:** the newest commit on `main` is green in all four repositories, also *Everything together* here and the end-to-end tests of guardian-console.
2. **Changelogs:** in each repository, rename `[Unreleased]` to the version and the date, such as `## [1.0.0] - 2027-01-31`, and add an empty `[Unreleased]` above. In this repository, also change the version in the places [below](#where-this-repository-names-a-version). Push it. *Everything together* here cannot get the new images yet, but it builds them from the sources, so it has to be green as well.
3. **See whether the release would accept it,** in each repository. This prints the text of the release, or says what is missing:

   ```bash
   python3 .github/release_notes.py v1.0.0
   ```

4. **Tag guardian-server,** signed with your key, and wait until its release has finished:

   ```bash
   git tag -s v1.0.0 -m "Version 1.0.0" && git push origin v1.0.0
   ```

5. **Tag guardian-console** with the same command.
6. **Tag guardian-java-sdk** with the same command. When its release has finished, look at the files at [Maven Central](https://central.sonatype.com/publishing/deployments) and choose **Publish**. A version stays there forever, so read [the page of the SDK](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/releasing.md#every-release) first.
7. **Tag this repository** with the same command. The release stops when the images of the version are missing or not public.

### Where this repository names a version

| File | Before the first release | From 1.0.0 on |
|---|---|---|
| [compose.yaml](../compose.yaml) | `${GUARDIAN_VERSION:-main}`, twice, which is built from the sources | The version, so that everybody starts the images of the release |
| [deploy/helm/guardian/Chart.yaml](../deploy/helm/guardian/Chart.yaml) | `1.0.0` is there already | `version` and `appVersion`. The release takes both from the tag |
| [The README of the chart](../deploy/helm/guardian/README.md) and [production.md](production.md#images) | Say how to build the images | Say where the images and the chart are |
| [quickstart.md](quickstart.md) and [the README](../README.md) | Say that the first start builds the images | Remove it |
| [connect-a-service.md](connect-a-service.md) | Step 2 builds the SDK | Only the dependency with its version is left |
| [SECURITY.md](../SECURITY.md) and [status.md](status.md) | Say that Guardian has not been released | Remove it |

## When something goes wrong

- **A check fails after the tag was pushed:** nothing was published. When the reason is outside of the code, such as a registry that is down, choose **Re-run failed jobs**. Otherwise correct it on `main` and use the next number, because a tag cannot move.
- **A published version is wrong:** release the next one, and say in the changelog what was wrong with the last. The images and the SDK of the old version stay, so that running installations can go back.
