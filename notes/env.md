# Environment — 2026-12-05

## Python
- Version: 3.14.4

## PyTorch (XPU build)
```
python -c "import torch; print(torch.__version__, torch.xpu.is_available()); print('XPU device count:', torch.xpu.device_count()); print('XPU device name:', torch.xpu.get_device_name(0))"
2.15.0+xpu True
XPU device count: 1
XPU device name: Intel(R) Arc(TM) A750 Graphics
```

Installed via: `pip install torch==2.15.0+xpu torchvision torchaudio --index-url https://download.pytorch.org/whl/xpu --force-reinstall`
The +xpu wheel bundles the Intel SYCL/oneAPI runtime (intel-sycl-rt, dpcpp-cpp-rt, mkl, etc.) — no separate oneAPI install needed.

## GPU
- Intel Arc A750 (driver 32.0.101.6557) — XPU confirmed available
- AMD Radeon RX Vega 11 (integrated) — not used for training

## Notes
- Initial install was `torch 2.15.0+cpu` from PyPI; replaced with `+xpu` build from https://download.pytorch.org/whl/xpu
- intel-extension-for-pytorch (IPEX) has no Python 3.14 wheel; not needed — built-in XPU support in PyTorch 2.x is sufficient
