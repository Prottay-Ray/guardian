# Email

Guardian can send password links through any SMTP server. This is optional. Without it, everything works the same, except that administrators pass on the links themselves and people ask them when they forgot their password.

| Variable | Default | Purpose |
|---|---|---|
| `GUARDIAN_SMTP_ENABLED` | `false` | Turns email on |
| `GUARDIAN_SMTP_HOST`, `GUARDIAN_SMTP_PORT` | empty, `587` | Mail server |
| `GUARDIAN_SMTP_USERNAME`, `GUARDIAN_SMTP_PASSWORD` | empty | Leave empty when the server needs no sign-in |
| `GUARDIAN_SMTP_ENCRYPTION` | `STARTTLS` | `STARTTLS` (usually port 587), `TLS` (usually port 465) or `NONE` |
| `GUARDIAN_SMTP_FROM_ADDRESS`, `GUARDIAN_SMTP_FROM_NAME` | empty, `Guardian` | Sender; the mail server has to accept the address |
| `GUARDIAN_SMTP_SKIP_VERIFY` | `false` | Accepts any certificate. Only for testing |
| `GUARDIAN_SMTP_EHLO_IDENTITY` | host name | Name that the server uses to introduce itself |

- Email stays off while the host or the sender address is missing. The log says so at startup.
- `STARTTLS` never falls back to an unencrypted connection.
- The certificate of the mail server has to come from an authority that Java knows. There is no setting for your own one yet.
- A mail server that is down does not affect the health of Guardian. Administrators then receive the link to pass on. The reason of a failed email is in the log, without the address.
- The templates are in `src/main/resources/email`. They use the colours of the console, in light and dark. After a change, look at them in light, dark and on a narrow screen. Outlook for Windows has its own rules in comments that start with `[if mso]`.
- An email greets people by their name, but leaves it out when it contains an address or a number that an email program would turn into a link.
