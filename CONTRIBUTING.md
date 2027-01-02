# Contributing

Guardian is four repositories. This one has its deployment, its examples, and **all documentation for the people who use Guardian**. The other three only explain how to work on their own code.

## Where a change belongs

| You want to change | Repository |
|---|---|
| Accounts, access, validation, publishing, or the delivery to SDKs | [guardian-server](https://github.com/Prottay-Ray/guardian-server) |
| A screen | [guardian-console](https://github.com/Prottay-Ray/guardian-console) |
| How requests are checked in an application | [guardian-java-sdk](https://github.com/Prottay-Ray/guardian-java-sdk) |
| Anything that a user can notice, in any repository | The code there, **and the documentation in `docs/` here** |
| A concept or rule that several of them share | `docs/specification.md` here, and the code there |
| How to start, deploy, run or learn Guardian | Here |

Each of the others has a `CONTRIBUTING.md` with its own rules. The rules below about contracts, text and commits are for all four.

## Checks of this repository

```bash
python3 .github/check_links.py
python3 -m unittest discover --start-directory .github --pattern 'test_*.py'
docker run --rm --volume "$PWD:/mnt" koalaman/shellcheck:stable compose/setup.sh compose/smoke-test.sh examples/booking/test.sh deploy/helm/test.sh .github/can_read_repositories.sh .github/release-chart.sh
docker run --rm --volume "$PWD/deploy/monitoring:/rules" --workdir /rules --entrypoint promtool prom/prometheus:v3.17.0 test rules alerts.test.yaml
./compose/smoke-test.sh
./examples/booking/test.sh
./deploy/helm/test.sh
```

The smoke test starts all of Guardian from `compose.yaml` on ports 18403 and 18408, and removes it again. The test of the example adds two services on ports 18481 and 18482 and a Prometheus on port 18490, and sends requests through a flow. Run one after the other, because they use the same ports. The test of the Helm chart needs Helm, and starts a Kubernetes in Docker on ports 18443 and 18480. On GitHub, all three run against the newest sources of all repositories, after each push and every night. To test it with your own changes, clone the repositories next to each other and say where they are:

```bash
export GUARDIAN_SERVER_SOURCE="$PWD/../guardian-server"
export GUARDIAN_CONSOLE_SOURCE="$PWD/../guardian-console"
export GUARDIAN_JAVA_SDK_SOURCE="$PWD/../guardian-java-sdk"
docker compose --file examples/booking/compose.yaml build
./compose/smoke-test.sh
./examples/booking/test.sh
./deploy/helm/test.sh
```

## Documentation

Everything that users read is in the folders of `docs/`. Each folder is a section of the website, and [sidebar.ts](website/src/sidebar.ts) has the order. Files directly in `docs/`, such as the specification, are for people who work on Guardian, and not on the website.

- **Write plain Markdown** that begins with `# Title`. It has to look right on GitHub, on the website and for an agent. Link to other documents as files. Write notes as `> [!NOTE]`, and diagrams as `mermaid`.
- **The first paragraph** says what the page is about. Search engines and the list for agents show it.
- **A change is finished when its documentation is.** No version is released before both fit. After the release of 1.0.0, what users notice also goes to `CHANGELOG.md`, and not before.
- **The reference has to name what the code has.** `python3 .github/check_reference.py` compares settings, defaults, codes and metrics with the sources. It needs the variables from above, and runs on GitHub after each push and every night.
- **Java examples that are a whole class have to compile.** guardian-java-sdk tests this with `GUARDIAN_SOURCE="$PWD/../guardian" ./gradlew :guardian-spring-boot-starter-test:test --tests '*DocumentExamplesTest'`. It runs on GitHub at the same times.

Look at the website while you write. It needs Node and pnpm in the versions of [package.json](website/package.json):

```bash
cd website
pnpm install
pnpm dev
```

`pnpm build` also finds mistakes, such as a link that leads nowhere or a page that is missing in the menu.

After a change to a diagram, run `pnpm diagrams` too. It measures the diagrams, so that the text below them does not jump while they are drawn.

### Pictures

A script does what the tutorials say, in Google Chrome, and takes all pictures of the console in light and dark. So it also shows whether the tutorials still work. Run it before each release, and after a change of the console that a picture shows. It needs a new example with its usual ports free:

```bash
docker compose --file examples/booking/compose.yaml --profile monitoring up --detach --wait
cd website
node pictures/take.mjs
```

`node pictures/take.mjs customers showServices` only does the parts with these names. Afterwards, `docker compose --file examples/booking/compose.yaml --profile monitoring down --volumes` removes the example.

## Changes to a contract

The server goes first, then the console and the SDK, and then the documentation here. A contract between two repositories is tested on both sides with shared examples, such as `hmac-vectors.json` of guardian-server. Copy such a file, never edit the copy. With the variables from above, `python3 .github/check_shared_files.py` says whether all copies are the same.

The repositories also link to the documents of each other. Before you rename a file or a heading, or after it, `python3 .github/check_links_between_repositories.py` finds every link that no longer leads anywhere. It needs the same variables.

## Text

- Short, plain English, in documents, screens, errors, logs, emails and commit messages.
- The same word for the same thing everywhere. The [specification](docs/specification.md) defines the words.
- A document says what is true now, and changes together with what it describes.
- Every command in a guide has been run exactly as it is written.

## Banners

A script draws the banners at the top of all four READMEs. To change one, change [make_banners.py](.github/make_banners.py), draw them all again with [uv](https://docs.astral.sh/uv/), and copy each one to `docs/images/` of its repository:

```bash
uv run .github/make_banners.py /tmp/banners
```

It needs `GUARDIAN_CONSOLE_SOURCE` from above, with its packages installed.

## Commits

A commit does one thing. Its message says what changed for the reader and why.
