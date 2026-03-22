# 🎨 Cartoonify — AI Image Cartoonification Web App

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/Flask-3.0-black?style=for-the-badge&logo=flask" />
  <img src="https://img.shields.io/badge/OpenCV-4.10-green?style=for-the-badge&logo=opencv" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" />
</p>

> Transform any photo into stunning cartoon artwork instantly — powered by OpenCV computer-vision algorithms with an optional PyTorch CNN backbone.

---

## 📸 Screenshots

| Upload Page | Result — Classic Style |
|-------------|----------------------|
| *(add screenshot here)* | *(add screenshot here)* |

| Result — Anime | Interactive Slider |
|----------------|--------------------|
| *(add screenshot here)* | *(add screenshot here)* |

---

## ✨ Features

- **4 Cartoon Styles** — Classic, Anime, Watercolor, Pencil Sketch
- **Drag & Drop Upload** — or click-to-browse; up to 10 MB
- **Live Image Preview** — see your photo before processing
- **Side-by-Side Comparison** — original vs cartoon on the result page
- **Interactive Slider** — drag to blend between original and cartoon
- **One-Click Download** — save your cartoon as the original file format
- **Error Handling** — friendly toasts for bad file types, oversized images, etc.
- **Responsive UI** — works on desktop and mobile
- **Optional CNN Model** — plug in a PyTorch model for deep-learning cartoonification

---

## 🧠 AI / CV Logic

Each style is implemented as a composable OpenCV pipeline:

| Style | Pipeline |
|-------|----------|
| **Classic** | Bilateral filter ×4 → Adaptive threshold edges → Bitwise AND |
| **Anime** | k-Means colour quantisation → Bilateral smooth → Canny outlines |
| **Watercolor** | `cv2.stylization` NPR filter → Laplacian soft edges |
| **Sketch** | `cv2.pencilSketch` NPR filter → Grayscale output |

An optional `CartoonCNN` class in `model.py` provides a skeleton U-Net style architecture for future deep-learning integration.

---

## 🗂️ Project Structure

```
cartoonify_app/
├── app.py              # Flask application & routes
├── model.py            # OpenCV cartoonification engine + optional CNN
├── utils.py            # Helper utilities
├── requirements.txt    # Python dependencies
├── README.md
├── .gitignore
├── uploads/            # Runtime upload dir (git-ignored)
├── static/
│   ├── css/
│   ├── js/
│   └── img/
└── templates/
    ├── index.html      # Upload / landing page
    └── result.html     # Before/after result page
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, Flask 3.0 |
| Image Processing | OpenCV 4.10, NumPy |
| Frontend | HTML5, CSS3 (CSS Variables, Grid), Vanilla JS |
| Optional DL | PyTorch 2.x, torchvision |
| Fonts | Bebas Neue, DM Sans (Google Fonts) |

---

## 🚀 Installation & Setup

### Prerequisites

- Python 3.10 or higher
- `pip` package manager
- Git

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/cartoonify_app.git
cd cartoonify_app

# 2. (Recommended) Create a virtual environment
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open your browser at **http://127.0.0.1:5000** 🎉

### Environment Variables (optional)

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `cartoonify-secret-key-2024` | Flask session secret |
| `PORT` | `5000` | Port to listen on |
| `FLASK_DEBUG` | `true` | Enable debug mode |

Create a `.env` file and set them before running:

```bash
SECRET_KEY=my-super-secret
PORT=8080
FLASK_DEBUG=false
```

---

## 🔌 API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| `GET` | `/` | Upload / landing page |
| `POST` | `/cartoonify` | Process uploaded image |
| `GET` | `/uploads/<filename>` | Serve processed files |
| `GET` | `/download/<filename>` | Force-download cartoon |

### POST `/cartoonify`

**Form fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `image` | file | ✅ | Image file (PNG/JPG/WEBP/BMP, max 10 MB) |
| `style` | string | ❌ | `classic` (default) \| `anime` \| `watercolor` \| `sketch` |

---

## 🔮 Future Improvements

- [ ] **Deep Learning Backend** — integrate a trained CartoonGAN / AnimeGAN2 model
- [ ] **Batch Processing** — upload multiple images at once
- [ ] **API Mode** — JSON responses for headless / programmatic use
- [ ] **Cloud Storage** — store outputs in AWS S3 / GCS instead of local disk
- [ ] **User Accounts** — save cartoon history per user
- [ ] **Custom Styles** — let users tweak parameters via sliders
- [ ] **Video Cartoonification** — frame-by-frame processing for short clips
- [ ] **Docker Support** — `Dockerfile` + `docker-compose.yml` for easy deployment
- [ ] **Automated Cleanup** — cron / APScheduler to purge old uploads

---

## 📦 GitHub — Push to Remote

```bash
git init
git add .
git commit -m "Initial commit - AI Cartoonification Web App"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/cartoonify_app.git
git push -u origin main
```

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [OpenCV](https://opencv.org/) — computer-vision algorithms
- [Flask](https://flask.palletsprojects.com/) — lightweight Python web framework
- [Google Fonts](https://fonts.google.com/) — Bebas Neue & DM Sans typefaces

---

<p align="center">Made with ❤️ and a lot of ☕</p>
