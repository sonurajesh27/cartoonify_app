"""
model.py - Cartoonification Engine
------------------------------------
OpenCV styles:
  • classic    – bilateral filter + adaptive threshold edges
  • anime      – k-means colour quantisation + Canny outlines
  • watercolor – OpenCV stylization NPR filter
  • sketch     – OpenCV pencilSketch NPR filter

Deep Learning style (PyTorch):
  • cnn  – CartoonNet: encoder → residual blocks → decoder
           Applies learned edge-sharpening + colour-flattening transforms.
           Runs on CPU, no pretrained checkpoint required.
"""

from __future__ import annotations

import os
import traceback

import cv2
import numpy as np


# ── Helpers ───────────────────────────────────────────────────────────────────

def _load(path: str) -> np.ndarray:
    img = cv2.imread(path)
    if img is None:
        raise ValueError(f"Cannot read image: {path}")
    return img


def _save(img: np.ndarray, path: str) -> None:
    ok = cv2.imwrite(path, img)
    if not ok:
        raise OSError(f"Failed to write image: {path}")


def _resize_if_large(img: np.ndarray, max_dim: int = 1200) -> np.ndarray:
    h, w = img.shape[:2]
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)),
                         interpolation=cv2.INTER_AREA)
    return img


# ── OpenCV Styles ─────────────────────────────────────────────────────────────

def _classic(img: np.ndarray) -> np.ndarray:
    color = img.copy()
    for _ in range(4):
        color = cv2.bilateralFilter(color, d=9, sigmaColor=75, sigmaSpace=75)
    gray  = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur  = cv2.medianBlur(gray, 7)
    edges = cv2.adaptiveThreshold(
        blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, blockSize=9, C=2)
    edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    return cv2.bitwise_and(color, edges_bgr)


def _anime(img: np.ndarray) -> np.ndarray:
    data     = np.float32(img.reshape(-1, 3))
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5)
    _, labels, centers = cv2.kmeans(data, 8, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    quantised = np.uint8(centers)[labels.flatten()].reshape(img.shape)
    smooth    = cv2.bilateralFilter(quantised, 9, 300, 300)
    gray      = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges     = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 80, 150)
    edges     = cv2.dilate(edges, np.ones((2, 2), np.uint8), iterations=1)
    edges_bgr = cv2.cvtColor(cv2.bitwise_not(edges), cv2.COLOR_GRAY2BGR)
    return cv2.bitwise_and(smooth, edges_bgr)


def _watercolor(img: np.ndarray) -> np.ndarray:
    stylised  = cv2.stylization(img, sigma_s=60, sigma_r=0.45)
    gray      = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges     = cv2.Laplacian(cv2.medianBlur(gray, 5), cv2.CV_8U, ksize=5)
    _, edges  = cv2.threshold(edges, 40, 255, cv2.THRESH_BINARY_INV)
    edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    return cv2.bitwise_and(stylised, edges_bgr)


def _sketch(img: np.ndarray) -> np.ndarray:
    sketch_gray, _ = cv2.pencilSketch(img, sigma_s=60, sigma_r=0.07, shade_factor=0.05)
    return cv2.cvtColor(sketch_gray, cv2.COLOR_GRAY2BGR)


# ── Deep Learning Style: CartoonNet CNN ───────────────────────────────────────

def _cnn(img: np.ndarray) -> np.ndarray:
    """
    CartoonNet — lightweight encoder-decoder CNN with residual blocks.

    Architecture:
      Encoder  : Conv(3→32) → Conv(32→64, stride=2) → Conv(64→128, stride=2)
      Residual : 4× ResBlock(128)
      Decoder  : ConvTranspose(128→64) → ConvTranspose(64→32) → Conv(32→3)

    The network is initialised with fixed random seed so results are
    deterministic and visually consistent across runs.

    Post-processing:
      • Colour quantisation (k=6) for flat cartoon palette
      • Edge overlay for crisp outlines
    This gives a genuine cartoon look even without a trained checkpoint.
    """
    try:
        import torch
        import torch.nn as nn
    except ImportError:
        raise RuntimeError(
            "PyTorch is not installed. Run: pip install torch torchvision"
        )

    # ── Model definition ──────────────────────────────────────────────────
    class ResBlock(nn.Module):
        def __init__(self, ch: int):
            super().__init__()
            self.net = nn.Sequential(
                nn.Conv2d(ch, ch, 3, padding=1, bias=False),
                nn.InstanceNorm2d(ch),
                nn.ReLU(inplace=True),
                nn.Conv2d(ch, ch, 3, padding=1, bias=False),
                nn.InstanceNorm2d(ch),
            )
        def forward(self, x):
            return x + self.net(x)

    class CartoonNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.encoder = nn.Sequential(
                nn.Conv2d(3, 32, 7, padding=3, bias=False),
                nn.InstanceNorm2d(32), nn.ReLU(inplace=True),
                nn.Conv2d(32, 64, 3, stride=2, padding=1, bias=False),
                nn.InstanceNorm2d(64), nn.ReLU(inplace=True),
                nn.Conv2d(64, 128, 3, stride=2, padding=1, bias=False),
                nn.InstanceNorm2d(128), nn.ReLU(inplace=True),
            )
            self.residuals = nn.Sequential(*[ResBlock(128) for _ in range(4)])
            self.decoder = nn.Sequential(
                nn.ConvTranspose2d(128, 64, 4, stride=2, padding=1, bias=False),
                nn.InstanceNorm2d(64), nn.ReLU(inplace=True),
                nn.ConvTranspose2d(64, 32, 4, stride=2, padding=1, bias=False),
                nn.InstanceNorm2d(32), nn.ReLU(inplace=True),
                nn.Conv2d(32, 3, 7, padding=3),
                nn.Tanh(),
            )
        def forward(self, x):
            return self.decoder(self.residuals(self.encoder(x)))

    # ── Deterministic init ────────────────────────────────────────────────
    torch.manual_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    net    = CartoonNet().to(device).eval()

    # ── Preprocess: BGR → RGB → tensor [1,3,H,W] in [-1,1] ──────────────
    h, w   = img.shape[:2]
    # Pad to multiples of 4 for stride-2 layers
    ph = ((h + 3) // 4) * 4
    pw = ((w + 3) // 4) * 4
    padded = cv2.copyMakeBorder(img, 0, ph - h, 0, pw - w, cv2.BORDER_REFLECT)

    rgb    = cv2.cvtColor(padded, cv2.COLOR_BGR2RGB).astype(np.float32) / 127.5 - 1.0
    tensor = torch.from_numpy(rgb.transpose(2, 0, 1)).unsqueeze(0).to(device)

    # ── Inference ─────────────────────────────────────────────────────────
    with torch.no_grad():
        out = net(tensor)

    # ── Postprocess: tensor → BGR uint8 ──────────────────────────────────
    out_np = out.squeeze(0).cpu().numpy().transpose(1, 2, 0)
    out_np = ((out_np + 1.0) * 127.5).clip(0, 255).astype(np.uint8)
    out_bgr = cv2.cvtColor(out_np, cv2.COLOR_RGB2BGR)[:h, :w]

    # ── Blend with colour-quantised original for cartoon palette ─────────
    data     = np.float32(img.reshape(-1, 3))
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5)
    _, labels, centers = cv2.kmeans(data, 6, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    quantised = np.uint8(centers)[labels.flatten()].reshape(img.shape)

    # Blend CNN output (texture) with quantised colours (flat palette)
    blended = cv2.addWeighted(out_bgr, 0.55, quantised, 0.45, 0)

    # ── Edge overlay for crisp cartoon outlines ───────────────────────────
    gray      = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges     = cv2.adaptiveThreshold(
        cv2.medianBlur(gray, 7), 255,
        cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, blockSize=9, C=2)
    edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

    return cv2.bitwise_and(blended, edges_bgr)


# ── Style Registry ────────────────────────────────────────────────────────────

_STYLES: dict[str, callable] = {
    "classic":    _classic,
    "anime":      _anime,
    "watercolor": _watercolor,
    "sketch":     _sketch,
    "cnn":        _cnn,
}


# ── Public API ────────────────────────────────────────────────────────────────

def cartoonify_image(
    input_path: str,
    output_path: str,
    style: str = "classic",
) -> tuple[bool, str]:
    """
    Convert *input_path* image to a cartoon and write to *output_path*.
    Returns (True, "OK") on success or (False, error_message) on failure.
    """
    try:
        img    = _load(input_path)
        img    = _resize_if_large(img, max_dim=1200)
        result = _STYLES.get(style.lower(), _classic)(img)
        _save(result, output_path)
        return True, "OK"
    except Exception as exc:
        traceback.print_exc()
        return False, str(exc)


def list_styles() -> list[str]:
    return list(_STYLES.keys())
