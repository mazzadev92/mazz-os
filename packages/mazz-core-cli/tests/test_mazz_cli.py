#!/usr/bin/env python3
"""Unit and real-sandbox tests for mazz CLI, mazz-hw-adapt, and MAZZ Labs (M3 SPROUT)."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
MAZZ_BIN = REPO_ROOT / "packages/mazz-core-cli/root/usr/local/bin/mazz"
HW_ADAPT_BIN = REPO_ROOT / "packages/mazz-core-cli/root/usr/local/sbin/mazz-hw-adapt"
LABS_DIR = REPO_ROOT / "labs"


def load_script_module(name: str, path: Path):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


mazz_mod = load_script_module("mazz_cli_mod", MAZZ_BIN)
hw_mod = load_script_module("mazz_hw_adapt_mod", HW_ADAPT_BIN)


class TestLabManifests(unittest.TestCase):
    EXPECTED_LABS = {"robotics", "physics", "bio-chem", "cyber"}
    FORBIDDEN_OFFENSIVE = ("metasploit", "sqlmap", "hydra", "exploitdb", "beef-xss")

    def test_all_four_labs_present_and_valid(self) -> None:
        labs = mazz_mod.load_labs(LABS_DIR)
        self.assertEqual(set(labs.keys()), self.EXPECTED_LABS)
        for lab_id, data in labs.items():
            self.assertEqual(data["id"], lab_id)
            self.assertTrue(data.get("image"), f"{lab_id} missing image")
            self.assertTrue(data.get("container_name", "").startswith("mazz-lab-"))
            self.assertEqual(data.get("isolation"), "rootless")
            self.assertIsInstance(data.get("init_packages"), list)
            self.assertGreater(len(data["init_packages"]), 0)
            raw_lower = yaml.safe_dump(data).lower()
            for bad in self.FORBIDDEN_OFFENSIVE:
                self.assertNotIn(bad, raw_lower, f"Forbidden offensive tool {bad} in {lab_id}")

    def test_robotics_uses_ubuntu_2404_and_cyber_is_isolated(self) -> None:
        labs = mazz_mod.load_labs(LABS_DIR)
        self.assertIn("ubuntu:24.04", labs["robotics"]["image"])
        self.assertEqual(labs["cyber"]["network"], "isolated")


class TestHardwareAdaptation(unittest.TestCase):
    def _create_fake_hardware(
        self,
        base: Path,
        mem_kb: int,
        gpu_vendor: str,
        rotational: str,
        dmi_product: str = "Standard PC",
    ) -> tuple[Path, Path, Path]:
        sys_root = base / "sys"
        proc_root = base / "proc"
        etc_root = base / "etc"
        (sys_root / "class/dmi/id").mkdir(parents=True)
        (sys_root / "class/dmi/id/product_name").write_text(dmi_product + "\n", encoding="utf-8")
        slot_name = "pci_0000_00_02.0" if os.name == "nt" else "0000:00:02.0"
        gpu_dev = sys_root / "bus/pci/devices" / slot_name
        gpu_dev.mkdir(parents=True)
        (gpu_dev / "class").write_text("0x030000\n", encoding="utf-8")
        (gpu_dev / "vendor").write_text(gpu_vendor + "\n", encoding="utf-8")
        (gpu_dev / "device").write_text("0x1912\n", encoding="utf-8")
        blk = sys_root / "block/sda/queue"
        blk.mkdir(parents=True)
        (blk / "rotational").write_text(rotational + "\n", encoding="utf-8")
        proc_root.mkdir(parents=True)
        (proc_root / "meminfo").write_text(f"MemTotal:       {mem_kb} kB\n", encoding="utf-8")
        etc_root.mkdir(parents=True)
        return sys_root, proc_root, etc_root

    def test_vm_profile_virtualbox_4gb(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            sys_r, proc_r, etc_r = self._create_fake_hardware(
                Path(td), mem_kb=4096 * 1024, gpu_vendor="0x15ad", rotational="0", dmi_product="VirtualBox"
            )
            out_json = Path(td) / "hw.json"
            rc = hw_mod.main([
                "--sys-root", str(sys_r),
                "--proc-root", str(proc_r),
                "--etc-root", str(etc_r),
                "--virt", "oracle",
                "--out", str(out_json),
            ])
            self.assertEqual(rc, 0)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["profile"], "vm")
            self.assertTrue(data["virtualized"])
            self.assertFalse(data["kwin_blur_enabled"])
            self.assertIn("blurEnabled=false", (etc_r / "xdg/mazz-hw-kwin.conf").read_text(encoding="utf-8"))

    def test_workstation_intel_16gb_ssd(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            sys_r, proc_r, etc_r = self._create_fake_hardware(
                Path(td), mem_kb=16384 * 1024, gpu_vendor="0x8086", rotational="0", dmi_product="OptiPlex 7040"
            )
            data = hw_mod.compute_hardware_profile(sys_root=sys_r, proc_root=proc_r, virt_override="none")
            self.assertEqual(data["profile"], "workstation")
            self.assertFalse(data["virtualized"])
            self.assertFalse(data["nvidia_detected"])
            self.assertTrue(data["kwin_blur_enabled"])
            self.assertEqual(data["storage"]["ssd"], ["sda"])

    def test_nvidia_detected_recommends_optional_pack(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            sys_r, proc_r, _ = self._create_fake_hardware(
                Path(td), mem_kb=32768 * 1024, gpu_vendor="0x10de", rotational="0", dmi_product="Precision"
            )
            data = hw_mod.compute_hardware_profile(sys_root=sys_r, proc_root=proc_r, virt_override="none")
            self.assertTrue(data["nvidia_detected"])
            self.assertTrue(any("mazz-gpu-nvidia" in r for r in data["recommendations"]))


class TestMazzCli(unittest.TestCase):
    def test_catalog_has_18_meta_packages(self) -> None:
        self.assertEqual(len(mazz_mod.PACK_CATALOG), 18)
        self.assertEqual(mazz_mod.normalize_pack_name("dev"), "mazz-dev")
        self.assertEqual(mazz_mod.normalize_pack_name("mazz-apps-gaming"), "mazz-apps-gaming")

    def test_list_and_lab_commands(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = mazz_mod.main(["list", "--no-dpkg", "--labs-dir", str(LABS_DIR)])
        self.assertEqual(rc, 0)
        out = buf.getvalue()
        self.assertIn("mazz-dev", out)
        self.assertIn("mazz-gpu-nvidia", out)
        self.assertIn("robotics", out)

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = mazz_mod.main(["lab", "create", "cyber", "--labs-dir", str(LABS_DIR), "--dry-run"])
        self.assertEqual(rc2, 0)
        self.assertIn("--network=none", buf2.getvalue())

    def test_install_rejects_unknown_and_accepts_known(self) -> None:
        self.assertEqual(mazz_mod.main(["install", "nonexistent-pack", "--dry-run"]), 2)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = mazz_mod.main(["install", "dev", "math-data", "--dry-run", "--no-snapshot"])
        self.assertEqual(rc, 0)
        self.assertIn("apt-get install -y mazz-dev mazz-math-data", buf.getvalue())

    def test_sandbox_argv_defaults_no_net_and_isolated_home(self) -> None:
        argv = mazz_mod.build_sandbox_argv(["/bin/true"])
        self.assertIn("--unshare-net", argv)
        self.assertIn("--tmpfs", argv)
        self.assertIn("/home", argv)
        self.assertIn("HOME", argv)
        self.assertIn("/home/sandbox", argv)
        # Never expose real $HOME
        real_home = str(Path.home())
        self.assertNotIn(real_home, argv)

    @unittest.skipUnless(
        os.name == "posix" and shutil.which("bwrap") is not None,
        "Requires Linux with bubblewrap (bwrap) installed",
    )
    def test_real_bwrap_sandbox_blocks_network_and_real_home(self) -> None:
        """Real execution proof: inside `mazz sandbox run`, real $HOME is invisible and network is down."""
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            fake_home = td_path / "real_home"
            fake_home.mkdir()
            canary = fake_home / "secret_canary.txt"
            canary.write_text("TOP_SECRET_CANARY", encoding="utf-8")

            ro_file = td_path / "sample.txt"
            ro_file.write_text("READ_ONLY_PAYLOAD", encoding="utf-8")

            env = os.environ.copy()
            env["HOME"] = str(fake_home)

            probe_py = (
                "import os, socket, sys\n"
                f"assert not os.path.exists({str(canary)!r}), 'LEAK: canary in real HOME readable!'\n"
                "assert os.environ.get('HOME') == '/home/sandbox', f'Bad HOME: {os.environ.get(\"HOME\")}'\n"
                "assert open('/work/sample.txt').read() == 'READ_ONLY_PAYLOAD'\n"
                "try:\n"
                "    open('/work/sample.txt', 'w').write('X')\n"
                "    raise AssertionError('LEAK: --ro file was writable!')\n"
                "except OSError:\n"
                "    pass\n"
                "try:\n"
                "    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)\n"
                "    s.connect(('1.1.1.1', 53))\n"
                "    s.send(b'ping')\n"
                "    raise AssertionError('LEAK: external network reachable!')\n"
                "except OSError:\n"
                "    pass\n"
                "print('SANDBOX_PROOF_OK')\n"
            )
            proc = subprocess.run(
                [
                    sys.executable,
                    str(MAZZ_BIN),
                    "sandbox",
                    "run",
                    "--ro",
                    str(ro_file),
                    "--",
                    "python3",
                    "-c",
                    probe_py,
                ],
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"bwrap failed (rc={proc.returncode}): stdout={proc.stdout!r} stderr={proc.stderr!r}",
            )
            self.assertIn("SANDBOX_PROOF_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
