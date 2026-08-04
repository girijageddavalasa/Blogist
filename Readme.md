![Blogist banner](images/banner.png)

# Blogist

A modern Markdown blogging platform built with React, async FastAPI, and MongoDB Atlas.

## Screenshots

| Home | Login |
| --- | --- |
| ![Blogist home page](images/page1.png) | ![Blogist login page](images/login.png) |

## Run locally

Create `backend/.env` from `backend/.env.example` and add your MongoDB Atlas connection string and JWT secret.

**Backend**

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
```

Open [http://127.0.0.1:8080](http://127.0.0.1:8080).

For frontend development with hot reload:

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

## API

All endpoints use the `/api/v1` prefix.

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/auth/register` | Register a user |
| `POST` | `/auth/login` | Log in |
| `GET` | `/auth/me` | Get current user |
| `GET` | `/auth/logout` | Log out |
| `GET` | `/blog` | List public blogs |
| `GET` | `/blog/my-blogs` | List the current user's blogs |
| `GET` | `/blog/{slug}` | Get a blog |
| `POST` | `/blog/create` | Create a blog |
| `PUT` | `/blog/{slug}` | Update an owned blog |
| `DELETE` | `/blog/{slug}` | Delete an owned blog |

Interactive API documentation is available at `/docs`.

## License

[MIT](LICENSE)
