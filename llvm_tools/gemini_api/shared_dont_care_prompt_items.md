- AMDGPU-specific: Paths with `/Target/AMDGPU/` or `/amdgpu/`, or generic
  files where changes only affect AMDGPU (e.g., guarded by AMDGPU checks or
  AMDGPU intrinsics). Target-specific subdirectories within non-exempt top-level
  directories (e.g., `libc/.../amdgpu/`) are fully exempt.
- Flang-specific: Paths with `flang/`, or generic files where changes only
  affect Flang.
- CUDA/NVPTX-specific: Paths with `/Target/NVPTX/`, `/NVPTX/`, or paths related
  to CUDA offload or CUDA support (e.g., CUDA runtime, headers, or
  CUDA-specific codegen). Target-specific subdirectories within non-exempt
  top-level directories (e.g., `libc/.../cuda/` or `libc/.../nvptx/`) are fully
  exempt.
- LoongArch-specific: Paths with `/Target/LoongArch/` or `/LoongArch/`, or
  generic files where changes only affect LoongArch.
- libclc-specific: Paths with `libclc/`, or generic files where changes only
  affect libclc.
- COFF/DirectX/HLSL-specific: Paths with `/Target/DirectX/`, `/DirectX/`,
  `/HLSL/`, `HLSL`, or COFF/DirectX/HLSL-specific files, or generic files where
  changes only affect COFF, DirectX, or HLSL.
- MLIR-specific: Paths with `mlir/`, or other files (such as build or test
  tooling configs) where changes only affect or are made to support MLIR.
- MIPS-specific: Paths with `/Target/Mips/` or `/Mips/`, or generic files where
  changes only affect MIPS.
- Fuchsia-specific: Fuchsia-specific files or paths (e.g., paths containing
  `Fuchsia` or `fuchsia`, such as `clang/cmake/caches/Fuchsia*.cmake`,
  Fuchsia driver/toolchain/runtime files, or `clang-tidy/fuchsia/`), or generic
  files where changes only affect Fuchsia (e.g., guarded by Fuchsia checks).
  Note that generic changes merely reverted due to Fuchsia CI/buildbot failures,
  as well as non-Fuchsia baremetal or shared driver code (e.g.,
  `clang/lib/Driver/ToolChains/BareMetal.*` or shared `clang/lib/Driver/`
  files), are NOT Fuchsia-specific.
- OpenCL-specific: OpenCL-specific files or paths (e.g., paths containing
  `OpenCL` or `opencl`, such as `clang/lib/Headers/opencl-c*.h`,
  `clang/lib/Sema/OpenCLBuiltins.td`, `clang/include/clang/Basic/OpenCL*`,
  `clang/lib/CodeGen/CGOpenCLRuntime.*`, or OpenCL tests), or generic files
  where changes only affect OpenCL (e.g., guarded by OpenCL checks or
  OpenCL-only helpers). Note that generic changes merely reverted due to OpenCL
  test/buildbot failures, as well as changes to shared code that also affect
  non-OpenCL languages (such as C/C++), are NOT OpenCL-specific.
- DEC Alpha-specific: Files or paths specific to the DEC Alpha CPU architecture
  (e.g., `compiler-rt/lib/sanitizer_common/sanitizer_syscall_linux_alpha.inc`),
  or generic files where changes only affect the DEC Alpha architecture (e.g.,
  guarded by `SANITIZER_ALPHA` or `__alpha__`, or Alpha-only target/build
  entries). Note that generic changes merely reverted due to Alpha CI/buildbot
  failures, changes to shared code affecting other targets, and unrelated uses
  of "alpha" (such as Clang Static Analyzer `alpha.*` checkers, alpha channels,
  or alpha-renaming) are NOT DEC Alpha-specific.
- Incidental supporting changes for another exempt category: Small supporting
  edits in shared headers, driver/frontend plumbing, build configs, helpers, or
  tests (e.g., target-specific enums, diagnostics, options, or constraint codes;
  pass-through virtual hooks with default implementations; minor assertion
  tweaks; or refactoring/reverting shared helpers or tests only meaningfully
  used by that exempt category) that do not meaningfully change behavior for
  non-exempt targets, unlike substantive changes to shared passes/analyses or
  non-exempt targets' non-test code.
