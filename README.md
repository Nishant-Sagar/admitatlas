# 🦊 AdmitAtlas

Admission guidance for Indian students. AdmitAtlas covers engineering, medical and MBA admissions in India, and study abroad planning for six countries, in a site styled like a retro desktop.

![AdmitAtlas home page](docs/screenshots/home.webp)

## Features

- **Study guides** for India and for the US, UK, Canada, Australia, Ireland and New Zealand
- **Planning tools**: checklists, a budget planner and a currency calculator using European Central Bank rates
- **Enquiry forms** for counselling, application help and paid services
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

## Run it locally

You need Python 3.10 or newer.

```bash
git clone https://github.com/Nishant-Sagar/admitatlas.git
cd admitatlas
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

Open <http://localhost:8000>.

To use the admin dashboard, set a password before starting the server. On macOS or Linux:

```bash
ADMITATLAS_ADMIN_PASSWORD='choose-a-password' uvicorn backend.main:app --reload
```

Then open <http://localhost:8000/admin> and sign in as `admin`.

## Settings

| Variable | Needed in production | Purpose |
|---|---|---|
| `ADMITATLAS_ADMIN_PASSWORD` | Yes | Password for `/admin`. Use a long, unique one. |
| `DATABASE_PATH` | Yes | Full path of the SQLite file, on storage that survives restarts. |
| `PORT` | Set by most hosts | Port used by the Docker container. Defaults to `8000`. |

## Make it live

These steps use [Railway](https://railway.com), whose Hobby plan starts at $5 a month (check the [current price](https://docs.railway.com/reference/pricing)). The `Dockerfile` also works on other hosts that run containers.

### 1. Create the service

1. Sign in to Railway with GitHub and create a project from this repository.
2. Railway should build it from the `Dockerfile`.
3. Choose the Singapore region, the closest one to India.
4. Keep it to **one replica**. SQLite and the admin sign-in both rely on a single running copy.

### 2. Keep the database safe

1. Attach a volume to the service with the mount path `/data`.
2. Add these variables:

   ```text
   DATABASE_PATH=/data/leads.sqlite3
   ADMITATLAS_ADMIN_PASSWORD=<a long, unique password>
   ```

3. Redeploy.

> **Without the volume, every enquiry is lost the next time the site is deployed.**

### 3. Test it

1. In the service's networking settings, generate a Railway domain and open it.
2. Submit a test enquiry and check that it appears in `/admin`.
3. Redeploy, sign in again, and check that the enquiry is **still there**.

### 4. Connect admitatlas.co.in

1. Add `admitatlas.co.in` as a custom domain in Railway. It will show a CNAME record and a TXT record.
2. In Hostinger, open the DNS settings for the domain and remove the parking record for `@`. Leave any email (MX) records alone.
3. Add the CNAME with the name `@`. Hostinger [displays it as ALIAS](https://www.hostinger.com/support/10085192-cname-vs-alias-records-at-hostinger/), which is expected.
4. Add the TXT record exactly as Railway shows it. The domain [won't work without it](https://docs.railway.com/networking/domains/working-with-domains).
5. Wait for Railway to verify the domain. DNS changes can take a few hours.

Using a different domain? Replace `admitatlas.co.in` throughout `backend/` and `frontend/`, or search engines will be pointed to the wrong site.

### 5. Get found on Google

1. Add the site to [Google Search Console](https://search.google.com/search-console).
2. Submit `https://admitatlas.co.in/sitemap.xml`.

### Using another host

- **Render:** use a paid web service with a persistent disk mounted at `/data`, and set the same variables. The free plan can't keep the database.
- **Your own server (VPS):** with Docker installed, run the commands below, then put a reverse proxy such as Caddy or Nginx in front to provide HTTPS.

  ```bash
  docker build -t admitatlas .
  docker run -d --restart unless-stopped --name admitatlas \
    -p 127.0.0.1:8000:8000 -v admitatlas-data:/data \
    -e DATABASE_PATH=/data/leads.sqlite3 \
    -e ADMITATLAS_ADMIN_PASSWORD='choose-a-password' \
    admitatlas
  ```

- **Vercel, Netlify and GitHub Pages:** not suitable, because they won't keep the SQLite database.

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
  rates.py           Currency rates
  india.py           India guide content
  destinations.json  Study abroad content
frontend/
  index.html         Main desktop and study planner
  games/             Quizzes, Sudoku and quick games
  resources/         Templates and official links
  services/          Paid admissions services
docs/screenshots/    Images used in this README
Dockerfile           Production container
```
