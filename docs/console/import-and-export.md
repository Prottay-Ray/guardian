# Import and export

A flow can be a file, for example to keep it in the repository of your application, to test with it, or to move it to another installation.

## Export

In the tab **Versions**, choose **Export as a file** in the menu of a finalized version. Everybody who sees the flow can do this. The file has no IDs of your installation and no secret. The same version always gives the same file, so a pull request only shows real changes.

Use it for:

- **Tests.** [Test your application](../java-sdk/testing.md) with the flow that really runs, without guardian-server
- **Review.** Show a change of a flow beside the change of the code

## Import

Choose **Import** beside **New flow** for a new flow, or in the menu of a flow for its next version. Choose the file, or paste its text.

- **Nothing is saved yet.** The flow opens in the editor, and you decide.
- **Services with other names:** the dialog asks which service of the project takes the place of each one.
- **Mistakes** are listed with their place in the file, all at once.

[The flow file](../reference/flow-file.md) describes the format, to write one by hand or with a [coding agent](../agents/connect.md). The [recipes](../recipes/index.md) are such files.
