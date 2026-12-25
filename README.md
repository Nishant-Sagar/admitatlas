# 🦊 AdmitAtlas

Admission guidance for Indian students. AdmitAtlas covers engineering, medical and MBA admissions in India, and study abroad planning for eight destinations, in a site styled like a retro desktop.

![AdmitAtlas home page](docs/screenshots/home.webp)

## Features

- **Study guides** for India and for the US, UK, Canada, Australia, Ireland, New Zealand, Germany and Dubai
- **Blog** with admission articles
- **Planning tools**: checklists, a budget planner and a currency calculator using European Central Bank rates
- **Enquiry forms** for counselling, application help, paid services and general contact
- **Free templates** (SOP, LOR, resume and more) and links to official admissions sources
- **Study break games**: five quizzes, three Sudoku puzzles, Pair finder and Number rush
- **Admin dashboard** at `/admin` for viewing enquiries
- **Search friendly**: server-rendered guide pages, a sitemap and structured data

## Screenshots

| Study abroad | Full guide |
|---|---|
| ![Study abroad planner](docs/screenshots/study-abroad.webp) | ![Study in Canada guide](docs/screenshots/full-guide.webp) |
| **Services** | **Templates and resources** |
| ![Admissions services](docs/screenshots/services.webp) | ![Templates and resources](docs/screenshots/resources.webp) |
| **Games** | **Sudoku** |
| ![Games menu](docs/screenshots/games.webp) | ![Sudoku puzzle](docs/screenshots/sudoku.webp) |

<details>
<summary>Mobile view</summary>

<img src="docs/screenshots/mobile.webp" alt="AdmitAtlas on a phone" width="300">

</details>

## How it works

| Part | Technology | Location |
|---|---|---|
| Frontend | HTML, CSS and JavaScript, with no build step | `frontend/` |
| Backend | Python and FastAPI | `backend/` |
| Database | SQLite, created when the first form is submitted | `backend/leads.sqlite3` by default |

FastAPI serves the frontend, so the whole site runs as **one service**.

## Make it live on your computer

Your computer acts as the server, so there is no hosting to pay for. You need Python 3.10 or newer and Git.

### 1. Set it up (first time only)

**macOS or Linux**

```bash
git clone https://github.com/Nishant-Sagar/admitatlas.git
cd admitatlas
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/Nishant-Sagar/admitatlas.git
cd admitatlas
py -m venv .venv
.venv\Scripts\python -m pip install -r backend/requirements.txt
```

### 2. Start the website

Run this from the `admitatlas` folder. Choose your own admin password.

**macOS or Linux**

```bash
source .venv/bin/activate
export ADMITATLAS_ADMIN_PASSWORD='choose-a-password'
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

**Windows (PowerShell)**

```powershell
$env:ADMITATLAS_ADMIN_PASSWORD='choose-a-password'
.venv\Scripts\python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

| Page | Address |
|---|---|
| Website | <http://localhost:8000> |
| Admin dashboard | <http://localhost:8000/admin> (sign in as `admin`) |

Keep the terminal open while the site is running. Press `Ctrl+C` to stop it.

### 3. Open it on a phone or another computer

Both devices must be on the **same Wi-Fi**.

1. Find your computer's IP address:
   - macOS: `ipconfig getifaddr en0`
   - Windows: run `ipconfig` and look for **IPv4 Address**
   - Linux: `hostname -I`
2. On the other device, open `http://YOUR-IP:8000`, for example `http://192.168.1.5:8000`.

If it doesn't open, allow Python through your computer's firewall. Only do this on a network you trust, because anyone on it can open the site. To keep the site on your computer only, leave out `--host 0.0.0.0`.

### 4. Share it on the internet (optional)

[Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/do-more-with-tunnels/trycloudflare/) gives your local site a temporary public link. Install `cloudflared` (on macOS: `brew install cloudflared`), keep the website running, and run this in a second terminal:

```bash
cloudflared tunnel --url http://localhost:8000
```

It prints a `trycloudflare.com` link that anyone can open. The link changes each time you run the command, so use it for demos rather than as a permanent address. Use a strong admin password, because `/admin` is public too.

The site is only available while your computer is on, awake and connected to the internet.

### Common problems

| Problem | Fix |
|---|---|
| `Address already in use` | Use another port, such as `--port 8080`, and open that port in the browser. |
| `No module named backend` | Run the command from the `admitatlas` folder, not from inside `backend/`. |
| `Admin password is not configured` | Set `ADMITATLAS_ADMIN_PASSWORD` in the same terminal, then start the site again. |

## Settings

| Variable | Purpose |
|---|---|
| `ADMITATLAS_ADMIN_PASSWORD` | Password for `/admin`. The dashboard stays locked until this is set. |
| `DATABASE_PATH` | Optional. Saves enquiries to a different file. The default is `backend/leads.sqlite3`. |

## Protecting student data

The database holds names, email addresses and phone numbers.

- Never commit the database or an admin password. Both default files are in `.gitignore`.
- Back up the database regularly and store the copies privately.
- Only share the admin password with people who handle enquiries.

## Project structure

```text
backend/
  main.py            App setup and guide data
  leads.py           Enquiry forms and database
  admin.py           Admin sign-in and dashboard
  seo.py             Page URLs, metadata and sitemap
  discovery.py       Full reading guides
  site_pages.py      About, contact, FAQ and policy pages
  blog.py            Blog pages
  articles.json      Blog articles
  rates.py           Currency rates
  india.py           India guide content
  destinations.json  Study abroad content
frontend/
  index.html         Main desktop and study planner
  games/             Quizzes, Sudoku and quick games
  blog/              Blog styles and search
  resources/         Templates and official links
  services/          Paid admissions services
docs/screenshots/    Images used in this README
Dockerfile           Optional container setup
```
