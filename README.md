<div align="center">

<img src="assets/banner.svg" width="100%" alt="Junyi Xu · Scientific computing for plasma physics"/>

<a href="https://blog.jyxu.tech"><img src="https://img.shields.io/badge/blog-blog.jyxu.tech-bd93f9?style=for-the-badge&logo=typst&logoColor=white" alt="Blog"/></a>
<a href="https://summerofcode.withgoogle.com/programs/2024/projects/MQRCkokT"><img src="https://img.shields.io/badge/GSoC_2024-Trixi.jl_×_Enzyme.jl-ffd166?style=for-the-badge&logo=google&logoColor=white" alt="GSoC 2024"/></a>
<a href="https://junyixu.github.io/TrixiReactantSlides/"><img src="https://img.shields.io/badge/slides-Trixi.jl_on_TPUs-8be9fd?style=for-the-badge&logo=googlecloud&logoColor=white" alt="Slides"/></a>
<a href="https://aur.archlinux.org/packages/linux-recall-git"><img src="https://img.shields.io/aur/version/linux-recall-git?style=for-the-badge&logo=archlinux&logoColor=white&label=AUR&color=ff79c6" alt="AUR"/></a>

</div>

### 👋 Hi, I'm Junyi

I do scientific computing for plasma physics, mostly in Julia, on CPUs, GPUs and TPUs.

- 🔭 Running [Trixi.jl](https://github.com/trixi-framework/Trixi.jl) on Google TPUs through [Reactant.jl](https://github.com/EnzymeAD/Reactant.jl) / XLA, with fused Pallas (TPU) and CUDA.jl (GPU) kernels.
- ⚛️ Writing particle codes: CPU/GPU solvers for the Landau and Lenard–Bernstein collision operators, and a relativistic charged-particle tracer for tokamak fields.
- 🌱 Google Summer of Code 2024 with Trixi.jl: forward- and reverse-mode AD through its solvers with Enzyme.jl.
- 🐧 Daily driver: Arch Linux, KDE Plasma 6 on Wayland, Neovim, kitty. I write the tools I miss, like [linux_recall](https://github.com/junyixu/linux_recall) and [fcitx.nvim](https://github.com/junyixu/fcitx.nvim).
- 📝 Notes on physics and computing: [blog.jyxu.tech](https://blog.jyxu.tech)

### 📌 Projects

#### [linux_recall](https://github.com/junyixu/linux_recall)

> **Windows Recall-style screen memory for KDE Plasma 6 on Wayland.**
> Every minute, or on a hotkey, it screenshots the active window and records what was on it: the browser URL, the PDF page in Zotero, the Anki card under review, the file and line in Neovim, the last shell command. The text is OCR'd and searchable with fzf, and one key takes you back to the source.

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"/>
<img src="https://img.shields.io/badge/KDE_Plasma_6-1D99F3?style=flat-square&logo=kde&logoColor=white" alt="KDE Plasma 6"/>
<img src="https://img.shields.io/badge/Wayland-FFBC00?style=flat-square&logo=wayland&logoColor=black" alt="Wayland"/>
<img src="https://img.shields.io/badge/kitty-784421?style=flat-square&logo=kitty&logoColor=white" alt="kitty"/>
<a href="https://aur.archlinux.org/packages/linux-recall-git"><img src="https://img.shields.io/badge/AUR-linux--recall--git-1793D1?style=flat-square&logo=archlinux&logoColor=white" alt="AUR"/></a>
</p>

#### Research code

| Project | What it does | Stack |
|---|---|---|
| [TrixiReactant.jl](https://github.com/junyixu/TrixiReactant.jl) | Trixi.jl's solvers on Google TPUs through Reactant.jl / XLA, with fused Pallas and CUDA.jl kernels | Julia · XLA · Pallas |
| [CollisionOperators.jl](https://github.com/JuliaPlasma/CollisionOperators.jl) | Landau and Lenard–Bernstein particle collision solvers on CPU/GPU, with implicit solvers | Julia · CUDA.jl |
| [ParticleTracer.jl](https://github.com/junyixu/ParticleTracer.jl) | Relativistic volume-preserving charged-particle tracer | Julia · CUDA.jl |
| [MHS](https://github.com/junyixu/MHS) | Julia / FEEC reproduction of the MRX 3D MHD equilibrium solver | Julia · Mantis.jl |
| [TrixiDocker](https://github.com/junyixu/TrixiDocker) | Reproducible GPU/TPU images for the Trixi.jl experiments | Docker |

### 🧰 Tools

<p align="center">
<img src="https://skillicons.dev/icons?i=julia,py,cpp,c,fortran,bash,lua,latex&perline=8" alt="Julia, Python, C++, C, Fortran, Bash, Lua, LaTeX"/>
<br/>
<img src="https://skillicons.dev/icons?i=linux,arch,neovim,vim,docker,gcp,githubactions,pytorch&perline=8" alt="Linux, Arch, Neovim, Vim, Docker, Google Cloud, GitHub Actions, PyTorch"/>
</p>

<p align="center">
<img src="https://img.shields.io/badge/CUDA-76B900?style=for-the-badge&logo=nvidia&logoColor=white" alt="CUDA"/>
<img src="https://img.shields.io/badge/Reactant.jl_/_XLA-4063D8?style=for-the-badge&logo=julia&logoColor=white" alt="Reactant.jl / XLA"/>
<img src="https://img.shields.io/badge/JAX_Pallas-8be9fd?style=for-the-badge&logo=google&logoColor=black" alt="JAX Pallas"/>
<img src="https://img.shields.io/badge/Typst-239DAD?style=for-the-badge&logo=typst&logoColor=white" alt="Typst"/>
<img src="https://img.shields.io/badge/Mathematica-DD1100?style=for-the-badge&logo=wolframmathematica&logoColor=white" alt="Mathematica"/>
<img src="https://img.shields.io/badge/KDE_Plasma-1D99F3?style=for-the-badge&logo=kde&logoColor=white" alt="KDE Plasma"/>
</p>

### 📊 GitHub

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github-readme-stats.vercel.app/api?username=junyixu&show_icons=true&hide_rank=true&hide_border=true&bg_color=00000000&title_color=bd93f9&icon_color=8be9fd&text_color=c9d1d9"/>
  <img height="165" alt="GitHub stats" src="https://github-readme-stats.vercel.app/api?username=junyixu&show_icons=true&hide_rank=true&hide_border=true&bg_color=00000000&title_color=7b2cbf&icon_color=0a9396&text_color=24292f"/>
</picture>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github-readme-stats.vercel.app/api/top-langs/?username=junyixu&layout=compact&langs_count=8&exclude_repo=nvim-config,yazi-config-public,zsh-config-public,kitty-config&hide_border=true&bg_color=00000000&title_color=bd93f9&text_color=c9d1d9"/>
  <img height="165" alt="Most used languages" src="https://github-readme-stats.vercel.app/api/top-langs/?username=junyixu&layout=compact&langs_count=8&exclude_repo=nvim-config,yazi-config-public,zsh-config-public,kitty-config&hide_border=true&bg_color=00000000&title_color=7b2cbf&text_color=24292f"/>
</picture>
</p>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/junyixu/junyixu/output/snake-dark.svg"/>
  <img alt="Contribution graph eaten by a snake" src="https://raw.githubusercontent.com/junyixu/junyixu/output/snake.svg"/>
</picture>
</p>

<img src="assets/footer.svg" width="100%" alt=""/>

<p align="center"><sub>Banner: a fast ion on a banana orbit, a passing ion and an electron in a tokamak, each drawn with its gyration. Generated by <a href="tools/make_banner.py">tools/make_banner.py</a>.</sub></p>
