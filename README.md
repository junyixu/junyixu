<div align="center">

<img src="assets/banner.svg" width="100%" alt="Junyi Xu · Scientific computing for plasma physics"/>

<a href="https://blog.jyxu.tech"><img src="https://img.shields.io/badge/blog-blog.jyxu.tech-bd93f9?style=for-the-badge&logo=typst&logoColor=white" alt="Blog"/></a>
<a href="https://summerofcode.withgoogle.com/programs/2024/projects/MQRCkokT"><img src="https://img.shields.io/badge/GSoC_2024-Trixi.jl_×_Enzyme.jl-ffd166?style=for-the-badge&logo=google&logoColor=white" alt="GSoC 2024"/></a>
<a href="https://junyixu.github.io/TrixiReactantSlides/"><img src="https://img.shields.io/badge/slides-Trixi.jl_on_TPUs-8be9fd?style=for-the-badge&logo=googlecloud&logoColor=white" alt="Slides"/></a>
<a href="https://aur.archlinux.org/packages/linux-recall-git"><img src="https://img.shields.io/aur/version/linux-recall-git?style=for-the-badge&logo=archlinux&logoColor=white&label=AUR&color=ff79c6" alt="AUR"/></a>

</div>

### 👋 Hi, I'm Junyi

- Daily driver: [Yoga 9i](https://gist.github.com/junyixu/90742fec681f046ac5beed40f542f45d) (driving 4 displays and a Thunderbolt NVMe enclosure), Neovim ([my nvim-config](https://github.com/junyixu/nvim-config)), Kitty ([my kitty-config](https://gist.github.com/junyixu/4a7d699e113ef6d9ab63491f4a8ae677)). I write the tools I miss, like [linux_recall](https://github.com/junyixu/linux_recall), [fcitx.nvim](https://github.com/junyixu/fcitx.nvim) and [Mathematica2Julia.jl](https://github.com/junyixu/Mathematica2Julia.jl).
- I once wrote [partial](https://github.com/junyixu/partial) to preview single LaTeX formulas; now I write all my notes in Typst where I can ([my Typst workflow in Neovim](https://gist.github.com/junyixu/90742fec681f046ac5beed40f542f45d#2-typst-workflow-in-neovim)).

### 📌 Projects

#### [linux_recall](https://github.com/junyixu/linux_recall)

> **Windows Recall-style screen memory for KDE Plasma 6 on Wayland.**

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
| [TrixiReactant.jl](https://github.com/junyixu/TrixiReactant.jl) | Running [Trixi.jl](https://github.com/trixi-framework/Trixi.jl) on Google TPUs, from one chip to 16, through [Reactant.jl](https://github.com/EnzymeAD/Reactant.jl) / XLA, with fused Pallas and CUDA.jl kernels | Julia · XLA · Pallas |
| [CollisionOperators.jl](https://github.com/JuliaPlasma/CollisionOperators.jl) | Landau and Lenard–Bernstein particle collision solvers on CPU/GPU, with implicit solvers | Julia · CUDA.jl |
| [ParticleTracer.jl](https://github.com/junyixu/ParticleTracer.jl) | Relativistic volume-preserving charged-particle tracer; it computed the [orbits in the banner](tools/orbits.jl) | Julia · HDF5 |
| [MHS](https://github.com/junyixu/MHS) | Julia / FEEC reproduction of the MRX 3D MHD equilibrium solver | Julia · Mantis.jl |
| [TrixiDocker](https://github.com/junyixu/TrixiDocker) | Reproducible GPU/TPU images for the Trixi.jl experiments | Docker |
