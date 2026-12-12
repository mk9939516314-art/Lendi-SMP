# Lendi Panel (Vercel)
Minecraft-theme server panel: Overview, Console, Files(+editor), Players, Plugins, Mods, Modpacks (Modrinth), Worlds, Properties, Startup, Backups, Settings.
Header me live API / SSH / game-port status; jo feature API/SSH ke bina nahi chal sakta wo auto-disable hota hai. Files API se, fail hone par SFTP se.

## Deploy
1. vercel.com -> Add New Project -> repo `Lendi-SMP`, **Root Directory = `panel`**.
2. Environment Variables:
   - `PANEL_PASSWORD` (login password), `ADMIN_TOKEN` (random lamba token – Claude/GitHub Actions ke liye)
   - `PANEL_KEY` (Pterodactyl client API key), `SFTP_KEY` (private key, poora PEM)
   - optional: `SERVER_ID` (a8cf0a4a), `SFTP_HOST`, `SFTP_PORT`, `SFTP_USER`, `PANEL_URL`, `GAME_PORT`
3. Deploy. Phir GitHub repo me secrets `PANEL_URL_APP` (https://<tera-app>.vercel.app) aur `PANEL_ADMIN_TOKEN` (= ADMIN_TOKEN) daalo; `panelctl` workflow se Claude panel ko control karta hai.
