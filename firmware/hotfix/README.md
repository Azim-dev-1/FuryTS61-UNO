# Stage 2 Hotfix

The original Stage 2 reset when enabling custom mode. The startup routine at 0x08000618 reset the stack using a literal at 0x08000394. Unicorn emulation showed SP remained 0x20000bc0 rather than the expected 0x20000bb8. The hotfix corrects the second reference and recalculates CRC; the startup emulation then left SP at 0x20000bb8.

Only page 0x08000200 changes. Reference CRC: 09d78929. The final hotfix booted and per-key RGB visibly worked on the maintainer's reference keyboard. Other hardware is not certified.

Before writing, the installer reads and checks live flash, displays the changed page and target SHA-256, and requires `APLICAR CORRECCION` followed by that hash. The installer checks flash readback; `--restore` returns to original Stage 2 while DFU remains accessible. No physical recovery method is confirmed.

Follow the [main firmware guide](../README.md) for prerequisites, exact backup checks, installation and recovery limitations.
