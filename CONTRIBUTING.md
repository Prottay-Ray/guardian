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
docker run --rm --volume "$PWD:/mnt" koalaman/shellcheck:stable compose/setup.sh compose/smoke-test.sh
./compose/smoke-test.sh
```

The smoke test starts all of Guardian from `compose.yaml` on ports 18403 and 18408, and removes it again. To test it with your own changes, clone the repositories next to each other and say where they are:

```bash
export GUARDIAN_SERVER_SOURCE=../guardian-server GUARDIAN_CONSOLE_SOURCE=../guardian-console
docker compose build
./compose/smoke-test.sh
```

## Changes to a contract

The server goes first, then the console and the SDK. A contract between two repositories is tested on both sides with shared examples, such as `hmac-vectors.json` of guardian-server.

## Text

- Short, plain English, in documents, screens, errors, logs, emails and commit messages.
- The same word for the same thing everywhere. The [specification](docs/specification.md) defines the words.
- A document says what is true now, and changes together with what it describes.
- Every command in a guide has been run exactly as it is written.

## Commits

A commit does one thing. Its message says what changed for the reader and why.
