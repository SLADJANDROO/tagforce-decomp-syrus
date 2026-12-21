# PSP header dependencies — 5G10.78

The SDK build tracked profile changes through the existing configuration stamp,
but did not generate transitive header dependency files. Adding a field or
changing an inline helper could leave existing objects compiled against old
headers. This is independent of the correctness of a clean source build.

Reproduced on disposable built77 extraction: tests/test_psp_header_dependencies.py
fails before touching files because src/tf1_registry.d is absent. Failure log:
build/evidence/5g10_78/header-deps-before.log. No primary header was touched.

Makefile.psp now adds -MMD/-MP to compiler/assembler driver flags, includes
$(OBJS:.o=.d), and cleans selected dependency files through a clean prerequisite.
Configuration stamp marker HEADER_DEPENDENCIES=1 forces one rebuild of existing
objects so dependencies are generated even from an old workspace. Generated .d
files are ignored and excluded by the source ZIP allowlist. Host Python staging
and plain make all remain the entry point. No toolchain installation/change.

Actual disposable-extraction regression:

```
python3 tests/test_psp_header_dependencies.py build/clean-79-source
```

Requires an already built source extraction separate from the primary project.
It checks that registry.d tracks include/tf1_lua_native.h, touches that copied
header, runs plain make all, checks registry.o timestamp advanced and resulting
PRX SHA256 stayed identical, then restores header timestamps. It never edits
primary source contents. Build output saved inside the disposable build folder.
This is an actual PSPDEV/container build check, not a source-text assertion.
