# Recipes

Flows for processes that many applications have. Each recipe has the problem, the flow, the code it needs, and a file that you can import.

| Recipe | Stops somebody who |
|---|---|
| [Checkout](checkout.md) | Pays less than the price, or ships without paying |
| [Webhook of a payment provider](webhook.md) | Sends a message twice, or for another payment |
| [Sign-up with a code](sign-up.md) | Guesses codes, or skips the code |
| [Approval by a second person](approval.md) | Pays out what nobody approved, or changes the amount afterwards |
| [Refund, only once](refund.md) | Gets their money back twice, or more than they paid |
| [A price that expires](quote.md) | Uses yesterday's price, or one of their own |

## Use a recipe

1. Copy the flow file from the recipe.
2. In the console, choose **Import** beside **New flow**, and paste it.
3. Choose the project, and say which of your services take the places of those in the file.
4. Change the paths and names of fields to yours, and [try it out](../tutorials/4-try-it-out.md).
5. [Publish it in *Monitor* first](../tutorials/5-publish.md).

Importing saves nothing. You see the flow in the editor and decide there.

## Design your own

Ask these questions, in this order:

1. **Which request starts it?** It must be one that every user of the process sends.
2. **What must have happened before each later request?** These are the connectors.
3. **Which values must stay the same on the way?** IDs, amounts and people. Store them where they are created, and check them where somebody sends them again.
4. **What must never happen twice?** Use server-side storage there.
5. **Who else calls?** A webhook or a colleague has no cookie of the user, and needs a lookup.
6. **How long may a user think?** That is the time of each stage.

Guardian fits processes of requests that take up to 30 days. What has to be remembered for longer belongs into the database of your application. [Does Guardian fit?](../start/does-it-fit.md) has more.
