# Single sign-on

People can sign in with the account of their company. Guardian works with every provider of OpenID Connect that lists its addresses at `/.well-known/openid-configuration`, such as Keycloak, Microsoft Entra ID, Okta or Google. The tests use Keycloak.

| Variable | Default | Purpose |
|---|---|---|
| `GUARDIAN_SSO_ENABLED` | `false` | Turns it on |
| `GUARDIAN_SSO_ISSUER` | required | The address of the provider, exactly as it calls itself, for example `https://login.example.com/realms/company` |
| `GUARDIAN_SSO_CLIENT_ID`, `GUARDIAN_SSO_CLIENT_SECRET` | required | From the registration of Guardian at the provider |
| `GUARDIAN_SSO_NAME` | `Company account` | What the console calls it |
| `GUARDIAN_SSO_SCOPES` | `openid,email,profile` | What Guardian asks for, separated by commas. Some providers need another one for groups |
| `GUARDIAN_SSO_TRUST_EMAILS` | `false` | Set to `true` when the provider does not say that it verified addresses, as Entra ID, and only administrators can change them there |
| `GUARDIAN_SSO_CREATE_ACCOUNTS` | `false` | Gives everybody whom the provider lets in an account, as a member without projects. Not possible with Google |
| `GUARDIAN_SSO_ADMIN_GROUP` | empty | Whoever is in this group is an administrator, and nobody else. It is checked at every sign-in |
| `GUARDIAN_SSO_GROUPS_CLAIM` | `groups` | Where the provider lists the groups |

To set it up:

1. Register Guardian at the provider as a confidential web application with the redirect address `<console>/api/v1/auth/sso/callback`. If the provider supports back-channel logout, give it `<console>/api/v1/auth/sso/backchannel-logout`.
2. Set the variables and restart Guardian. Administrators can still sign in with their password.
3. Sign in with the password of an administrator, mark this account as emergency account in the console, and keep its password in a safe place. The console only offers this once single sign-on is on. It is the only account with a password later, for the time when the provider is down. It cannot sign in through the provider, so do not use the address of somebody who wants to.

| Provider | What to look out for |
|---|---|
| Microsoft Entra ID | Use the issuer of your own tenant, `https://login.microsoftonline.com/<tenant>/v2.0`. Add the optional claim `auth_time` to the ID token. Groups have to be turned on in the registration, and are IDs, not names. Beyond 200 groups, a person's groups are left out. Addresses are not marked as verified, see `GUARDIAN_SSO_TRUST_EMAILS` |
| Google | Limit the registration to your organisation. Otherwise everybody with a Google account gets as far as Guardian. Google does not offer to ask for the password again, so sensitive changes need the emergency account |
| Keycloak | Add a mapper for groups, and turn off "Full group path" or use the whole path in `GUARDIAN_SSO_ADMIN_GROUP` |

The certificate of the provider has to come from an authority that Java knows. There is no setting for your own one yet.

Only Keycloak is tested. The hints for the others follow their documentation.

What happens then:

- Whoever signs in for the first time gets the account with the same verified email address. From then on the ID at the provider counts, not the address. When the address changes there, it changes in Guardian too, and administrators cannot change it in Guardian.
- The password of an account ends with its first sign-in through the provider. Without an emergency account, administrators keep their passwords, and cannot use single sign-on yet.
- People without an account are refused, unless `GUARDIAN_SSO_CREATE_ACCOUNTS` is on. So invite them first. No email is sent, because they do not need a password.
- A new colleague who gets the address of somebody who left does not get their account. They are refused until the person who had it signs in with a new address, or somebody uses another address for the new colleague.
- Before sensitive changes, the provider asks for the password again. It has to send `auth_time`, as OpenID Connect demands. With a provider that does not, only an emergency account can make these changes.
- With `GUARDIAN_SSO_ADMIN_GROUP`, roles cannot be changed in Guardian. A provider that leaves out the groups of people who have many of them makes these people members, so let it send only the groups that Guardian needs.

When somebody leaves, deactivate them at the provider. They cannot sign in any more, and:

- With back-channel logout, their sessions end at once. `GUARDIAN_CONSOLE_NETWORKS` has to contain the address of the provider. Without back-channel logout, a session lasts up to 24 hours, or 30 minutes without a request.
- Their coding agents stop 7 days after their last sign-in.
- To end everything at once, deactivate the account in Guardian too.

If nobody can sign in any more, set `GUARDIAN_EMERGENCY_ADMIN_EMAIL` to an address without an account and `GUARDIAN_EMERGENCY_ADMIN_PASSWORD` to at least 12 characters, and restart. This creates another emergency account. Remove both variables afterwards. Otherwise, the next start creates one more when somebody has changed the address of this one.
