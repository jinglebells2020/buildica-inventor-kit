# Using the repository

This is the complete Buildica CAD project on the `main` branch. The project uses ordinary Git objects. No Git LFS download or submodule initialization is needed. The editable sources and exported files are both included.

## GitHub Desktop

If you received **Buildica-GitHub-Desktop.zip**, extract it completely. The inner `buildica-inventor-kit` folder includes a hidden `.git` directory. Keep that directory in place.

1. In GitHub Desktop choose **File → Add Local Repository**. Select the extracted `buildica-inventor-kit` folder containing this README.
2. Choose **Publish repository**. Confirm the owner and repository name. Keep **Keep this code private** selected for the unreleased design.
3. After publishing, use **View on GitHub** and check that `assemblies/Buildica.FCStd` and `components/step/P01.step` are present.

If the intended GitHub repository already exists, use that remote instead of creating another repository. Preserve existing history. Do not force-push over an existing project.

## Git bundle

The bundle is a portable copy of the committed history. In the folder containing **Buildica-CAD.bundle**, run

```sh
git clone Buildica-CAD.bundle buildica-inventor-kit
cd buildica-inventor-kit
git remote rename origin archive
python tools/verify.py
```

To create a new private repository using an authenticated GitHub CLI account with repository creation rights, confirm your active account with `gh auth status`. Then run

```sh
gh repo create buildica-inventor-kit --private --source=. --remote=origin --push
```

For an existing empty repository, replace OWNER in the URL with your GitHub owner and run the following instead

```sh
git remote add origin https://github.com/OWNER/buildica-inventor-kit.git
git push -u origin main
```

## File-only ZIP

**Buildica-CAD.zip** contains the same tracked files in a normal folder. Open the [loaded kit](../assemblies/Buildica.FCStd) directly or use the [component shelf](../components/Browse.html) offline. Choose the Desktop ZIP or bundle to retain Git commit history.
