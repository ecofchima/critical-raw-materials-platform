# Upload to Hostinger, step by step

About 20 minutes. The names in *italics* are the ones in the Spanish panel. They can differ a little.

## 1. The address

In *Dominios*, press *Agregar subdominio*, write `crm` and save. Hostinger makes a folder for it, normally `public_html/crm`. The files of data204.com stay as they are.

## 2. The database

In *Bases de datos*, create a database with a user and a new password. Keep the full names that Hostinger shows, for example `u123456789_crmp`, and the password.

## 3. The mailbox

In *Correos*, check that the mailbox in the settings exists. The site sends its messages from it. If you use another mailbox, change `mail_user`, `contact` and `admin_email` in step 5.

## 4. The files

1. Open *Archivos*, then *Administrador de archivos*, and go into the folder of step 1. **Do not upload into `public_html` itself**, because your current site is there.
2. Upload the zip of the site. Click it with the right button and choose *Extraer*. Hostinger makes a new folder with the name of the zip.
3. Open that new folder, select everything in it, choose *Mover*, and move it to the folder `crm`. The hidden file `.htaccess` must go too.
4. You should see `index.html`, `api` and `js` directly in the folder `crm`. Then delete the empty folder and the zip.

## 5. Four values to fill in

Open the folder `api`, then the file `config.php`. Four lines are marked with `<<<`:

| Line | What to write between the quotes |
|---|---|
| `db_name` | the full name of the database |
| `db_user` | the full name of its user |
| `db_password` | the password of the database |
| `mail_password` | the password of the mailbox |

Save. This file holds your passwords. Do not send it to anybody and do not put it on GitHub.

If you use a folder instead of a subdomain, change `site` to `https://data204.com/crm`, without a slash at the end.

## 6. Test

1. Open `https://crm.data204.com/api/?a=check`. PHP, database and email should say "works", and settings "complete".
2. Open the site and press *Log in*, then *Create an account*, with the address in `admin_email`. The message arrives in that mailbox, so this also shows that it sends and receives.
3. After you confirm, the page *Account* shows the comments that wait for your approval.

A new subdomain can need up to a few hours before its address and its certificate work.

## Later

- **New version of the site:** upload the new files, but keep your own `api/config.php`.
- **Limits:** the plan sends at most 100 emails a day. The site stops at 90 and tells the reader to try again the next day.
- **Newsletter:** the page *Account* saves the list of people who asked for it. Send it with a mailing service, not from the mailbox.
- **Privacy notice:** it describes what the program does. A lawyer has not reviewed it.
