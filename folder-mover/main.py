"""Gabungkan satu folder ke folder lain tanpa menimpa file."""
from __future__ import annotations

import argparse
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence, Set

IGNORED_FILE = ".DS_Store"


@dataclass(frozen=True)
class MoveConfig:
    """Lokasi sumber, tujuan, dan mode simulasi."""

    source: Path
    destination: Path
    dry_run: bool = False


@dataclass
class MoveStats:
    """Jumlah item yang diproses."""

    moved: int = 0
    skipped: int = 0
    failed: int = 0
    removed: int = 0


class FolderMover:
    """Pindahkan file baru ke tujuan, lalu hapus subfolder sumber yang kosong."""

    def __init__(self, config: MoveConfig) -> None:
        self.config = config
        self.stats = MoveStats()
        self._planned: Set[str] = set()  # hanya dipakai saat dry run

    def validate(self) -> None:
        """Tolak lokasi yang tidak ada atau saling tumpang tindih."""
        source, destination = self.config.source, self.config.destination
        if not source.is_dir():
            raise ValueError(f"Folder sumber '{source}' tidak ditemukan.")
        if os.path.lexists(destination) and not destination.is_dir():
            raise ValueError(f"Tujuan '{destination}' bukan folder.")
        if self._contains(source, destination) or self._contains(destination, source):
            raise ValueError(
                "Folder sumber dan tujuan tidak boleh sama atau saling berada di dalam.")

    @staticmethod
    def _contains(parent: Path, child: Path) -> bool:
        """Cek apakah child sama dengan parent atau berada di dalamnya."""
        if not parent.exists():
            return False
        resolved = child.resolve()
        # samefile juga menangani filesystem yang tidak membedakan huruf besar/kecil
        return any(p.exists() and os.path.samefile(p, parent)
                   for p in (resolved, *resolved.parents))

    def run(self) -> MoveStats:
        self.validate()
        print("TAHAP 1: Memindahkan file baru...")
        self.merge()
        print("\nTAHAP 2: Membersihkan folder sumber yang sudah kosong...")
        self.cleanup()
        return self.stats

    def merge(self) -> None:
        for root, dirs, files in os.walk(self.config.source):
            relative = os.path.relpath(root, self.config.source)
            target = self.config.destination / relative
            if not self._prepare_directory(target, relative):
                dirs[:] = []
                continue
            for name in files:
                if name != IGNORED_FILE:
                    self._move_file(os.path.join(root, name), target / name,
                                    os.path.normpath(os.path.join(relative, name)))

    def _prepare_directory(self, target: Path, relative: str) -> bool:
        try:
            if os.path.lexists(target) and not target.is_dir():
                raise NotADirectoryError("sudah ada file dengan nama yang sama di tujuan")
            if not self.config.dry_run:
                target.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print(f"❌ Gagal membuat folder {relative}: {exc}")
            self.stats.failed += 1
            return False
        return True

    def _move_file(self, source_file: str, target: Path, label: str) -> None:
        # lexists: symlink rusak di tujuan juga tidak boleh ditimpa
        if os.path.lexists(target):
            print(f"⏭️ Dilewati (Sudah ada): {label}")
            self.stats.skipped += 1
            return
        if self.config.dry_run:
            print(f"[dry-run] Akan dipindah: {label}")
            self._planned.add(source_file)
        else:
            try:
                shutil.move(source_file, str(target))
            except OSError as exc:
                print(f"❌ Gagal memindah {label}: {exc}")
                self.stats.failed += 1
                return
            print(f"✅ Dipindah: {label}")
        self.stats.moved += 1

    def cleanup(self) -> None:
        source = str(self.config.source)
        for root, dirs, _files in os.walk(source, topdown=False):
            for name in dirs:
                self._remove_if_empty(os.path.join(root, name))

    def _remove_if_empty(self, path: str) -> None:
        if os.path.islink(path):
            return
        try:
            entries = os.listdir(path)
            if any(e != IGNORED_FILE and os.path.join(path, e) not in self._planned
                   for e in entries):
                return
            label = os.path.relpath(path, self.config.source)
            if self.config.dry_run:
                print(f"[dry-run] Akan dihapus (kosong): {label}")
                self._planned.add(path)
            else:
                if IGNORED_FILE in entries:
                    os.remove(os.path.join(path, IGNORED_FILE))
                os.rmdir(path)  # gagal jika folder ternyata tidak kosong
                print(f"🗑️ Dihapus (kosong): {label}")
        except OSError as exc:
            print(f"❌ Gagal menghapus {path}: {exc}")
            self.stats.failed += 1
            return
        self.stats.removed += 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gabungkan folder sumber ke folder tujuan tanpa menimpa file.")
    parser.add_argument("source", type=Path, help="folder sumber")
    parser.add_argument("destination", type=Path, help="folder tujuan")
    parser.add_argument("--dry-run", action="store_true",
                        help="tampilkan rencana tanpa mengubah apa pun")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    config = MoveConfig(args.source.expanduser(), args.destination.expanduser(),
                        args.dry_run)
    try:
        stats = FolderMover(config).run()
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1
    mode = " (dry run, tidak ada yang diubah)" if config.dry_run else ""
    print(f"\nSelesai{mode}. Dipindah: {stats.moved}, dilewati: {stats.skipped}, "
          f"folder dihapus: {stats.removed}, gagal: {stats.failed}")
    return 1 if stats.failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
