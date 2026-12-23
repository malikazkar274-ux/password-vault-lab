# Password Vault

An interactive Information Security Lab demonstration. The original Python vault runs behind a Streamlit interface. The examples are fictional, and the vault lasts for one browser session. No account registration or personal password is required.

## Deploy on Streamlit Community Cloud

1. Extract the deployment ZIP on your computer. Open [GitHub's new repository page](https://github.com/new), name the repository `password-vault-lab`, select **Public**, and leave the initialization options unchecked. Choose **Create repository**. A public repository makes all of these files visible to anyone.
2. On the empty repository page, choose **uploading an existing file**. On an existing repository, use **Add file → Upload files**. Drag the eight files and the `password_manager` folder together from the extracted directory. Commit to the main branch. The repository should show `app.py` immediately without requiring a click into another folder.
3. Open [Streamlit Community Cloud](https://share.streamlit.io/). Sign in and connect the GitHub account that owns the repository. Select **Create app** and **Yup, I have an app**.
4. Select your `password-vault-lab` repository, the branch that contains your files (usually `main`), and `app.py` as the entrypoint. Under **Advanced settings**, select **Python 3.13**. Leave secrets empty. Save the settings and select **Deploy**.
5. When the app opens, select **Run security checks**. On Linux, look for **6 of 6 checks passed**. Copy the HTTPS address ending in `.streamlit.app`. Open it in a signed-out or private browser window. Confirm that the app opens and that you can run the checks there. If access is restricted, review the app’s Share settings.
6. For the classroom submission, paste the verified app link into `Deployment_URL.txt`. Keep the original three folders and the text file at the top level of the submission ZIP. Keep this deployment code out of the submission ZIP.

Only upload the contents of this deployment package. Keep personal vaults, credentials, API tokens, private keys, screenshots, student records and the virtual environment on your computer. No secrets or additional services are needed for this demo.

### Repository contents

| Name | Purpose |
| --- | --- |
| `app.py` | Streamlit entrypoint |
| `lab.py` | Session handling and verification on a scratch copy |
| `password_manager/` | Five original Python library modules |
| `requirements.txt` | Python packages |
| `safe.png` and `style.css` | Artwork and layout |
| `test_lab.py` | Six local unit tests for the demonstration |
| `LICENSE` and `README.md` | License, credits and instructions |

If an import fails, confirm that the `password_manager` folder sits beside `app.py` and contains `__init__.py`, `constants.py`, `crypto.py`, `generator.py` and `vault.py`. If the repository contains only a ZIP, extract the files locally and upload the contents. If you see a dependency error, check that the Python version is 3.13 and that the supplied `requirements.txt` is at the repository root.

The free service can sleep after 12 hours without visitors. Open the app before a demonstration and allow it to wake up. Test the public link again before submission.

## Classroom walkthrough

- **Saved accounts** starts with two fictional logins. Show and hide a generated password, add a sample, then delete only the new entry.
- **Lock** hides the account list. Select **Try wrong password** and then **Unlock demo**. These buttons supply program-generated values. The display lock simulates access to the sample vault. It provides no authentication for real users.
- **Encrypted file** shows the JSON settings and encrypted bytes of the current sample. Add an account, return here and compare the nonce.
- **Run security checks** works on a disposable copy. It checks wrong-password rejection, a change of salt and nonce, rejection of the old password, recovery of the same records, deletion and, on Linux, owner-only file mode. If the sample is empty, the checks add one test record to the copy. These six checks are separate from the original project's 69 automated tests.
- **Reset demo** creates a new session vault. A page refresh can also reset the sample.

The server keeps the generated demo master password and encrypted bytes in per-session memory. The Python library works on a private temporary file for each operation. The app never opens the default vault on your computer. It accepts no vault uploads, free-text credentials or real account logins. Use it exclusively for classroom demonstrations.

## Optional local run on Kali Linux

The following commands assume Python 3.13 and uv are installed. Run them in this extracted directory.

```bash
uv venv --python 3.13
uv pip install -r requirements.txt
.venv/bin/python -m unittest -v test_lab
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

Use the localhost address printed by Streamlit for your own testing. Only the deployed HTTPS link belongs in the classroom text file.

## Credits and license

The five modules under `password_manager/` come unchanged from [CarterPerez-dev's Password Manager, revision f34a6c17ac84](https://github.com/CarterPerez-dev/Cybersecurity-Projects/tree/f34a6c17ac84bca8cb515e979d7080bc8851e565/PROJECTS/foundations/password-manager). The original copyright notices remain in the source. The Streamlit interface, demo logic, stylesheet and demonstration tests are additions to the command-line project. The program is distributed under the GNU Affero General Public License version 3 or later. See LICENSE. The safe illustration was created with OpenAI ImageGen.

[GitHub file uploads](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository) · [Streamlit deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [Sharing a public app](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app) · [App hibernation](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)
