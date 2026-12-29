# Put the site online

The site is only files, so any web host works. The log in is an extra part and needs PHP 8.2 or newer and MySQL. Nothing here is public until you do these steps.

## With the log in (Hostinger or a similar host)

`python3 build/make_package.py` writes a folder that is ready to upload: the site, the folder `api`, and `.htaccess`. The steps for Hostinger are in `docs/HOSTINGER.md`.

- `api/config.php` holds the passwords of the database and the mailbox. **Never put it in a public repository.** `.gitignore` leaves it out.
- The tables are created by themselves. Their text is in `server/api/schema.sql`.
- `https://YOUR-ADDRESS/api/?a=check` says what works and what does not. It never shows a password.
- The account with the address in `admin_email` approves comments and saves the newsletter list, on the page *Account*.

Test it on your computer with a test database and a test mail server: `node checks/check_login.js`.

## Without the log in (GitHub Pages and others)

Upload the folder `site`. Leave `api` empty in `site/js/config.js`. The site then says that accounts and comments are not open. Comments can also work with GitHub Discussions: fill in the four values of `giscus` from <https://giscus.app>.

On GitHub: in *Settings, Pages*, choose *GitHub Actions*. In *Actions*, run *Publish the site*. It never runs by itself.
