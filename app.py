"""Public Streamlit teaching demo. AGPL-3.0-or-later. No personal data input."""
from html import escape
from io import BytesIO
import json
from pathlib import Path
import zipfile
import streamlit as st

from lab import ACCOUNTS, Lab

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Password Vault | Information Security Lab",
                   page_icon=":material/lock:", layout="wide")
st.html(ROOT / "style.css")
s = st.session_state
HOME, CHECKS, FILE = "Saved accounts", "Security checks", "Encrypted file"


@st.cache_data(show_spinner=False)
def source_archive():
    """Only package the public source files, never runtime state or generic directories."""
    files = ["app.py", "lab.py", "style.css", "safe.png", "requirements.txt",
             "LICENSE", "README.md", "test_lab.py"]
    files.extend("password_manager/" + name + ".py" for name in
                 ("__init__", "constants", "crypto", "vault", "generator"))
    stream = BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(ROOT / name, name)
    return stream.getvalue()


def reset():
    s.lab = Lab.start()
    s.locked = False
    s.revealed = s.confirming = s.report = s.message = None
    s.tab = HOME


def check():
    s.confirming = s.revealed = s.message = None
    s.report = s.lab.check_copy()
    s.tab = CHECKS


def edit(key, delete=False):
    s.lab = s.lab.edit(key, delete)
    s.revealed = s.confirming = s.report = None
    s.message = ("Removed " if delete else "Added ") + ACCOUNTS[key][0] + "."


def reveal(key):
    s.revealed = None if s.revealed == key else key
    s.confirming = s.message = None


def confirm(key):
    s.confirming = key
    s.revealed = s.message = None


def lock():
    s.locked = True
    s.revealed = s.confirming = s.message = None


def unlock():
    # The next view() call authenticates with the session's generated master password.
    s.locked = False
    s.message = "The sample master password opened the vault."


def wrong():
    s.message = ("Access denied. The vault rejected the incorrect password."
                 if s.lab.try_incorrect() else "Unexpected result. Reset the demo and try again.")


def change_tab():
    s.revealed = s.confirming = s.message = None


if "lab" not in s:
    reset()

with st.container(key="hero", gap=None):
    left, art = st.columns([2.45, 1], gap="small", vertical_alignment="center", wrap=False)
    with left:
        st.html("""
        <div class="intro">
          <div class="eyebrow">Information Security Lab</div>
          <h1>Password Vault</h1>
          <p>Explore a working vault with fictional accounts. Try a master password change on a copy, or inspect the encrypted file.</p>
        </div>""")
        with st.container(horizontal=True, gap="small", key="hero_actions"):
            st.button("Run security checks", type="primary", icon=":material/verified_user:",
                      key="run", on_click=check)
            st.button("Reset demo", icon=":material/restart_alt:", key="reset", on_click=reset)
    with art:
        st.image(str(ROOT / "safe.png"), width="stretch", alt="Metal vault with four password keys")

tab1, tab2, tab3 = st.tabs([HOME, CHECKS, FILE], key="tab", on_change=change_tab)
if tab1.open:
    with tab1:
        if s.locked:
            with st.container(key="locked", border=True):
                st.subheader("Vault locked")
                st.write("Try the wrong password first. Then unlock the vault with the demo password. The app supplies both.")
                with st.container(horizontal=True):
                    st.button("Try wrong password", on_click=wrong, icon=":material/key_off:")
                    st.button("Unlock demo", type="primary", on_click=unlock, icon=":material/lock_open:")
                if s.message:
                    st.info(s.message)
        else:
            rows = s.lab.view(s.revealed)
            used = {entry[0] for entry in rows}
            available = [item for item in ACCOUNTS if item not in used]
            with st.container(key="account_tools", horizontal=True, vertical_alignment="center"):
                n = len(rows)
                st.html(f'<div class="count">{n} sample account{"s" if n != 1 else ""}</div>')
                st.button("Add sample", key="add", icon=":material/add:",
                          on_click=edit, args=(available[0] if available else None,),
                          disabled=not available, help="Add a fictional login with a generated 24-character password.")
                st.button("Lock", icon=":material/lock:", key="lock", on_click=lock)
            if s.message:
                st.html('<div class="notice" role="status">' + escape(s.message) + '</div>')
            if not rows:
                st.info("Your sample vault is empty. Select Add sample to create an entry.")
            for key, title, user, password in rows:
                with st.container(key=f"entry_{key}", gap="small"):
                    a,b,c = st.columns([1, 1.33, 1.02], vertical_alignment="center", gap="small")
                    with a:
                        st.html(f'<div class="record"><strong>{escape(title)}</strong><span>{escape(user)}</span></div>')
                    with b:
                        if password is None:
                            st.html('<span class="masked" aria-label="Password hidden">••••••••••••</span>')
                        else:
                            st.html(f'<code class="secret">{escape(password)}</code>')
                    with c:
                        with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
                            st.button("Hide" if password else "Show", key=f"show_{key}",
                                      icon=":material/visibility_off:" if password else ":material/visibility:",
                                      on_click=reveal, args=(key,))
                            st.button("Delete", key=f"delete_{key}", icon=":material/delete_outline:",
                                      type="tertiary", on_click=confirm, args=(key,))
                    if s.confirming == key:
                        with st.container(horizontal=True, vertical_alignment="center", key=f"confirm_{key}"):
                            st.write(f"Delete {title} from this demo?")
                            st.button("Cancel", key="cancel", on_click=confirm, args=(None,))
                            st.button("Confirm deletion", key="remove", type="primary",
                                      on_click=edit, args=(key,True))
            st.caption("Each new sample gets a generated 24-character password. Refreshing starts a fresh demo.")
if tab2.open:
    with tab2:
        if s.report is None:
            st.subheader("Test a disposable copy")
            st.write("Select **Run security checks** above to try a wrong password, change the master password and verify that the accounts survive. The checks leave your sample vault unchanged.")
        else:
            count = sum(bool(passed) for _, passed, _ in s.report)
            st.html(f'<div class="summary">{count} of {len(s.report)} checks passed</div>'
                    '<div class="muted">These results come from a temporary copy. Your sample accounts are unchanged.</div>')
            details = []
            for title, ok, note in s.report:
                state = "Passed" if ok else "Failed"
                explanation = note if ok else "Unexpected result. Reset the demo and run the checks again."
                details.append(f'<div class="result"><div><b>{escape(title)}</b><p>{escape(explanation)}</p></div>'
                               f'<span class="{state.lower()}">{state}</span></div>')
            st.html('<div class="report">' + ''.join(details) + '</div>')
if tab3.open:
    with tab3:
        record = json.loads(s.lab.blob)
        st.subheader("Inside the vault file")
        st.write("Argon2id derives a 256-bit key from the demo master password. AES-256-GCM uses that key to encrypt the accounts and authenticate the data. The file stores the settings alongside the ciphertext.")
        st.caption(f"Encrypted sample file  /  {len(s.lab.blob):,} bytes  /  File mode {s.lab.mode:04o}")
        # Wrap only the on-screen text for a legible, accurate preview.
        st.code(json.dumps(record, indent=2), language="json", wrap_lines=True)
        st.caption("Add a sample and compare the nonce before and after the save. The salt changes when the master password changes.")

with st.container(key="footer", horizontal=True, vertical_alignment="center"):
    st.html("""<div class="credits">Classroom demo only. Each session uses temporary data.<br>
    Python vault by <a href="https://github.com/CarterPerez-dev/Cybersecurity-Projects/tree/f34a6c17ac84bca8cb515e979d7080bc8851e565/PROJECTS/foundations/password-manager" target="_blank" rel="noopener noreferrer">CarterPerez-dev</a> under AGPL-3.0-or-later.</div>""")
    st.download_button("Download source", data=source_archive(), file_name="Password-Vault-Demo.zip",
                       mime="application/zip", on_click="ignore", type="tertiary", icon=":material/download:")
