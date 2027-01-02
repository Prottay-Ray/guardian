# Projects

A project keeps together what belongs to one team: flows, the services that these flows may use, and the people who work on them.

![The project Booking example with its tabs Flows, Services, People and Settings.](../images/project-light.webp)

The first project is called *Main*. With one team, you need no other one. Rename it under **Settings**.

## Create a project

Choose **Projects**, and then **New project**. Administrators can do this, and everybody who is a manager of another project. You become the manager of the new one. Afterwards:

1. Open the tab **Services**, and assign the services that its flows may use. Only administrators can, because a flow can block every request of a service.
2. Open the tab **People**, and [add the people](people.md#give-access) who work on it.

Several projects can use the same service. Its page lists all flows that check it.

## Move a flow to another project

On the page of the flow, open **Settings**, and choose the other project under **Move to another project**. The people of the other project get access, and those of this one lose it. The other project needs all services of the flow.

## Take a service away

While a running flow needs the service, Guardian names the flow and asks once more. Switch the flow off or publish a version without the service first. **Remove anyway** is for a service that is gone for good.

## Archive or delete

- **A flow** that you no longer need can be archived under its **Settings**, when it is off everywhere. It can then only be read, and you can restore it at any time.
- **A project** can be deleted when it has no flows any more, so move them first. One project always stays.
