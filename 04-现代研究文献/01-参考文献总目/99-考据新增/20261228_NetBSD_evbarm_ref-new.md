# NetBSD/evbarm（NetBSD ARM 移植页） 引用卡

- 性质：网页快照（正文文本，约 3803 字符）
- source_url：https://www.netbsd.org/ports/evbarm/
- 取回：2026-12-28，UTF-8；HTML 标签剥离与空白归一（段落以空行分隔）
- 用途：V53 补证批 w2g3-b050（2.4.5 节）；官方文档（NetBSD 官网移植页）

---

About NetBSD/evbarm NetBSD/evbarm is the port of NetBSD to various systems based on chips implementing the ARM architecture. The "evb" component is a reference to evaluation boards, the original target of the port.

However, the single GENERIC/GENERIC64 kernel now supports a range of machines including development boards, virtual machines, "ServerReady" (SBBR/SBSA) hardware, and laptops through both device tree and ACPI based booting.

About NetBSD/evbarm Release Info Mailing List Supported Hardware Bootable Install Images CPU types Board specific information (often including installation information) QEMU VMware Fusion Additional Info SSH configuration anita Release Info NetBSD/evbarm-earmv6hf 11.1 via download NetBSD/evbarm-earmv7hf 11.1 via download NetBSD/evbarm-earmv7hfeb 11.1 via download NetBSD/evbarm-aarch64 11.1 via download NetBSD/evbarm-aarch64eb 11.1 via download NetBSD/evbarm 11.1 INSTALL notes NetBSD/evbarm-earmv6hf 11.0 pre-built binary packages from pkgsrc NetBSD/evbarm-earmv7hf 11.0 pre-built binary packages from pkgsrc NetBSD/evbarm-aarch64 11.0 pre-built binary packages from pkgsrc NetBSD/evbarm-aarch64eb 11.0 pre-built binary packages from pkgsrc NetBSD/evbarm 11.0 changes NetBSD/evbarm 12.0 changes Mailing List The NetBSD/arm mailing list , covering NetBSD's port to arm machine: [ subscribe | archive ] Mail the NetBSD/arm port maintainer Supported Hardware Bootable Install Images We provide ready-to-install / boot images for many of the supported boards.

CPU types Various CPU variants are supported, e.g: earmv6hf - ARMv6-A with EABI and hardware floating point, e.g. the original Raspberry Pi. earmv7hf - ARMv7-A with EABI and hardware floating point, e.g. most recent and common 32-bit ARM boards.

earmv7hfeb - Same as the above, but with the CPU running in big endian mode. aarch64 - 64-bit ARMv8-A boards, e.g. all 64-bit hardware. Fully 64-bit kernel and userland. Running 32-bit binaries is supported with compat32 . aarch64eb - Same as the above, but with the CPU running in big endian mode.

evbarm variants are little endian unless otherwise stated. NetBSD provides big endian images primarily for testing purposes and to ensure that the code is endian-clean.

Board specific information (often including installation information) Most ARM boards (unless they have UEFI or Raspberry Pi firmware) require a board-specific U-Boot image alongside the generic NetBSD image to be written to their storage. In most cases board-specific U-Boot images can be built using pkgsrc .

Allwinner sunxi family SoCs Apple Silicon BeagleBone, BeagleBone Black, and PocketBeagle NVIDIA Tegra ODROID C1 and C1+ Raspberry Pi family RockChip SoCs Terasic DE0 Nano-SoC NOTE : This list is incomplete. For a full list of supported device tree based boards, please see the dtb list for the corresponding port.

QEMU See the NetBSD/evbarm under QEMU page for instructions on how to get started with QEMU. VMware Fusion See the NetBSD/evbarm under Fusion page for instructions on how to get started with Fusion.

Additional Info SSH configuration The default configuration will connect to the local network via DHCP and run an SSH server. In order to use the SSH server, we must configure users. This can be done by writing to the SD card's MS-DOS partition.

Create a creds.txt file and use: useradd user password See creds_msdos(8) for additional configuration options. anita anita can be used to test builds.

(In addition to anita, install qemu and dtb-arm-vexpress from pkgsrc.) The release subdirectory should follow the naming convention on the autobuild cluster, used below.

evbarm-earmv7hf uses 'qemu-system-arm -M vexpress-a15' evbarm-aarch64 uses 'qemu-system-aarch64 -M virt' Information on how to test emulated versions of other specific hardware is welcome.
