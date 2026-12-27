# Contributing

Guardian is four repositories. This one has the documentation of the whole product, its deployment and its examples.

## Where a change belongs

| You want to change | Repository |
|---|---|
| Accounts, access, validation, publishing, or the delivery to SDKs | [guardian-server](https://github.com/Prottay-Ray/guardian-server) |
| A screen | [guardian-console](https://github.com/Prottay-Ray/guardian-console) |
| How requests are checked in an application | [guardian-java-sdk](https://github.com/Prottay-Ray/guardian-java-sdk) |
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

## Changes to a contract

The server goes first, then the console and the SDK. A contract between two repositories is tested on both sides with shared examples, such as `hmac-vectors.json` of guardian-server. Copy such a file, never edit the copy. With the variables from above, `python3 .github/check_shared_files.py` says whether all copies are the same.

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
