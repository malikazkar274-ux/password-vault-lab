"""A disposable classroom demonstration of Password Vault. AGPL-3.0-or-later.

Only the server creates credentials. Each browser session holds its own Lab
object. No user input can select a path, set a KDF parameter, or supply a secret.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import json
import os
from pathlib import Path
import secrets
import stat
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore

from password_manager import Entry, EntryNotFoundError, UnlockedVault, WrongPasswordError
from password_manager.generator import generate_password

ACCOUNTS = {
    "campus": ("Campus portal", "demo_student"),
    "library": ("Digital library", "guest_reader"),
    "mail": ("Student email", "mail_demo"),
    "research": ("Research lab", "lab_assistant"),
    "studio": ("Design studio", "demo_designer"),
}
# Limit simultaneous memory-intensive work in this process.
_slots = BoundedSemaphore(2)


@contextmanager
def _file(blob=None):
    """Make a private one-operation file for the original Python library."""
    with _slots, TemporaryDirectory(prefix="vault-class-") as root:
        path = Path(root) / "sample.json"
        if blob is not None:
            with path.open("xb") as dest:
                dest.write(blob)
            path.chmod(0o600)
        yield path


def _add(vault, key):
    _, user = ACCOUNTS[key]
    vault.add_entry(key, Entry(username=user, password=generate_password(24)))


def _denied(path, attempt):
    try:
        with UnlockedVault.unlock(path, attempt):
            return False
    except WrongPasswordError:
        return True


@dataclass(frozen=True)
class Lab:
    blob: bytes
    master: str
    mode: int

    @classmethod
    def start(cls):
        master = secrets.token_urlsafe(24)
        with _file() as p:
            with UnlockedVault.create(p, master) as vault:
                _add(vault, "campus")
                _add(vault, "library")
                vault.save()
            return cls(p.read_bytes(), master, stat.S_IMODE(p.stat().st_mode))

    def view(self, revealed=None):
        """Only return a generated password when the presenter asks to see it."""
        with _file(self.blob) as p, UnlockedVault.unlock(p, self.master) as vault:
            return [
                (key, ACCOUNTS[key][0], vault.get_entry(key).username,
                 vault.get_entry(key).password if key == revealed else None)
                for key in vault.names()
            ]

    def edit(self, key, delete=False):
        if key not in ACCOUNTS:
            raise ValueError("Select a preset account.")
        with _file(self.blob) as p, UnlockedVault.unlock(p, self.master) as vault:
            if delete:
                vault.delete_entry(key)
            else:
                _add(vault, key)
            vault.save()
            return Lab(p.read_bytes(), self.master, stat.S_IMODE(p.stat().st_mode))

    def try_incorrect(self):
        with _file(self.blob) as p:
            return _denied(p, secrets.token_urlsafe(22))

    def check_copy(self):
        """Exercise the actual vault on a scratch copy. Never change the session vault."""
        with _file(self.blob) as path:
            # Always include a record, even after the visitor deleted all samples.
            with UnlockedVault.unlock(path, self.master) as vault:
                if not vault.names():
                    _add(vault, "campus")
                    vault.save()
                before = {name: vault.get_entry(name) for name in vault.names()}
            old = json.loads(path.read_bytes())
            denied = _denied(path, secrets.token_urlsafe(22))
            new_master = secrets.token_urlsafe(28)
            with UnlockedVault.unlock(path, self.master) as vault:
                vault.change_master_password(new_master)
                vault.save()
            current = json.loads(path.read_bytes())
            changed = (old["kdf"]["salt"] != current["kdf"]["salt"]
                       and old["cipher"]["nonce"] != current["cipher"]["nonce"])
            rejected = _denied(path, self.master)
            with UnlockedVault.unlock(path, new_master) as vault:
                recovered = {name: vault.get_entry(name) for name in vault.names()}
                identical = before == recovered
                victim = next(iter(before))
                vault.delete_entry(victim)
                vault.save()
            with UnlockedVault.unlock(path, new_master) as vault:
                gone = False
                try:
                    vault.get_entry(victim)
                except EntryNotFoundError:
                    gone = victim not in vault.names()
                intact = set(vault.names()) == set(before) - {victim}
            mode = stat.S_IMODE(path.stat().st_mode)
        total = len(before)
        label = "record" if total == 1 else "records"
        checks = [
            ("Wrong password", denied,
             "The vault refused an incorrect master password."),
            ("Master password change", changed,
             "The new save used a different salt and nonce."),
            ("Previous password", rejected,
             "The old master password could no longer open the updated copy."),
            ("Account recovery", identical,
             f"The new master password recovered {total} {label} with all fields unchanged."),
            ("Deletion", gone and intact,
             "The selected entry was missing after the test copy reopened. Other entries stayed in place."),
        ]
        if os.name == "posix":
            checks.append(("File permissions", mode == 0o600,
                           f"After the save, the file permissions were {mode:04o}. The expected mode is 0600."))
        return checks
