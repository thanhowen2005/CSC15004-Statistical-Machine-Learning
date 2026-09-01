# PPE Gate Source

PPE Gate is a web prototype for personal protective equipment screening. It uses a trained YOLOv8 model to detect required PPE items in an uploaded image, computes a safety score, and stores each screening result for later review.

The application is split into three parts:

- `backend/`: FastAPI service for image validation, YOLO inference, Cloudinary upload, MongoDB persistence, and screening history APIs.
- `frontend/`: React, TypeScript, and Vite interface for the Screening page and Screening Log page.
- `model/`: trained YOLO model weights used by the backend.

## Feature Summary

- Upload an image for PPE screening.
- View the uploaded image in raw mode or detection mode with bounding boxes.
- Detect required PPE classes: `Coverall`, `Face_Shield`, `Gloves`, `Goggles`, and `Mask`.
- Count detections whose displayed confidence percentage is at least `60%`.
- Compute a safety score from accepted required PPE items.
- Approve a screening record when the safety score is at least `60%`.
- Save screening records to MongoDB.
- Review saved records with search, date range filtering, and Pass/Missing filtering.

## Project Structure

```txt
source/
  README.md
  .gitignore
  backend/
    .env.example
    .gitignore
    main.py
    requirements.txt
    app/
      main.py
      api/
        routes/
          health.py
          model.py
          predict.py
          records.py
      core/
        config.py
        ppe.py
      db/
        mongo.py
      repositories/
        prediction_repository.py
      services/
        cloudinary_service.py
        model_service.py
        ppe_service.py
        prediction_service.py
  frontend/
    .gitignore
    index.html
    package.json
    package-lock.json
    tsconfig.json
    vite.config.ts
    src/
      App.tsx
      api.ts
      main.tsx
      styles.css
      types.ts
      components/
        AnnotatedPreview.tsx
        Header.tsx
        ResultSummary.tsx
      pages/
        TrackingPage.tsx
        UploadPage.tsx
  model/
    best.pt
```

## Backend

The backend exposes the API under `/api` and loads configuration from `backend/.env`.

Main endpoints:

- `GET /api/health`: health check.
- `GET /api/model`: model/runtime status.
- `POST /api/predict`: upload an image and create a screening record.
- `GET /api/records`: list screening records with pagination and filters.

Setup:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload --port 8000
```

Required services:

- MongoDB for record storage.
- Cloudinary for uploaded image storage.
- YOLO model weights at the path configured by `MODEL_PATH`.

## Frontend

The frontend is a Vite application. During development, Vite proxies `/api` to `http://127.0.0.1:8000`.

Setup:

```bash
cd frontend
npm install
npm run dev
```

Open:

```txt
http://127.0.0.1:5173
```

Useful commands:

```bash
npm run dev
npm run build
npm run preview
```

## Environment Variables

Use `backend/.env.example` as the template:

```env
APP_NAME=PPE Gate API
ENVIRONMENT=development

FRONTEND_URL=http://localhost:5173
FRONTEND_URLS=http://localhost:5173,http://127.0.0.1:5173

MODEL_PATH=../model/best.pt

MONGO_URI=mongodb://localhost:27017
MONGO_DB=htk
MONGO_COLLECTION=tracking

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
CLOUDINARY_URL=cloudinary://your_api_key:your_api_secret@your_cloud_name
CLOUDINARY_FOLDER=htk/tracking
```

Do not commit real `.env` files.

## Model File

The expected model file is:

```txt
model/best.pt
```

Model weight files such as `*.pt`, `*.pth`, and `*.onnx` are ignored by Git by default because they are usually large artifacts. If the model must be stored in GitHub, use Git LFS or remove the model ignore rule intentionally.

## Git Notes

The included `.gitignore` files are prepared to keep private and generated files out of Git:

- `.env` and other local environment files.
- Python virtual environments and caches.
- Node dependencies and Vite build output.
- local logs, temporary files, and local database files.
- trained model artifacts.

Files intended to be committed include the source code, `package-lock.json`, `requirements.txt`, and `.env.example`.
