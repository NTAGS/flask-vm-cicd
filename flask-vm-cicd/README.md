# Flask VM-based CI/CD

This is a second deployment path for the Flask application. It uses GitHub → Jenkins → AWX → Ansible → Linux VM. It does not use Kubernetes, Docker, BuildKit, or Docker Hub.

## Flow

1. Developer pushes to `main`.
2. PR from `main` to `release` is reviewed and merged.
3. Jenkins Poll SCM checks `release` every two minutes.
4. Jenkins checks out the exact merged commit SHA.
5. Jenkins calls the AWX Job Template API and passes that full SHA.
6. AWX runs `ansible/deploy_vm.yaml`.
7. Ansible SSHes to the application VM, checks out the exact commit, installs Python dependencies, and configures a systemd service.
8. Ansible checks `http://127.0.0.1:8000/health`; Jenkins waits for the AWX job result.

## Package layout

```text
flask-vm-cicd/
├── app.py
├── requirements.txt
├── Jenkinsfile
├── ansible/
│   ├── deploy_vm.yaml
│   └── templates/flask-vm-app.service.j2
├── inventory/hosts.yml.example
└── docs/awx-template-checklist.md
```

## Required edits before first run

1. Put this package in a GitHub repository. Configure the Jenkins job to use that repository, branch `release`, and script path `Jenkinsfile`.
2. In `ansible/deploy_vm.yaml`, replace `source_repo` value `https://github.com/REPLACE_ORG/REPLACE_REPO.git` with the actual GitHub clone URL.
3. Choose the application target VM. The example inventory uses VM1 `192.168.56.5`, SSH user `admin`. Change the AWX inventory host if deploying to another VM.
4. The target must be Ubuntu/Debian, reachable from the AWX execution environment over SSH, able to sudo, and able to reach GitHub and Ubuntu package repositories.
5. Make TCP port 8000 reachable from your trusted lab network.

## AWX configuration

Use a **new** AWX Project, Inventory, and Job Template. Keep the existing Kubernetes Job Template (ID 12) unchanged.

### Project

- Name: `Flask-VM-CICD`
- SCM type: Git
- SCM URL: the actual VM CI/CD repository URL
- SCM branch: `main` (or the branch where `ansible/deploy_vm.yaml` exists)
- Enable Update Revision on Launch and sync the project.

The project supplies the playbook. The playbook separately checks out the exact source commit passed by Jenkins onto the target VM.

### Inventory

- Name: `Flask-VM-Inventory`
- Add a host named `vm-app`.
- Host variables (change IP if required):

```yaml
ansible_host: 192.168.56.5
ansible_user: admin
```

### Credential

Attach a Machine credential that can SSH to the selected target VM as `admin` and use privilege escalation (sudo). The existing `vmssh` credential can be reused only if it authenticates to the selected VM.

### Job Template

- Name: `flask-vm-deploy`
- Job Type: Run
- Inventory: `Flask-VM-Inventory`
- Project: `Flask-VM-CICD`
- Playbook: `ansible/deploy_vm.yaml`
- Execution Environment: `AWX EE (latest)` or another compatible EE
- Credentials: target VM Machine credential
- Privilege Escalation: enabled
- Prompt on Launch → Variables: enabled
- Save and record the new Job Template ID. Do not use the Kubernetes template ID.

## Jenkins configuration

Create a separate Pipeline job, for example `Flask_VM_CICD`.

- Definition: Pipeline script from SCM
- SCM: Git
- Repository URL: same VM CI/CD repository
- Branch: `*/release`
- Script path: `Jenkinsfile`
- Poll SCM: `H/2 * * * *` (also declared in the Jenkinsfile)
- For a public repository, Git credentials are not required.

Create or reuse Jenkins Secret Text credential:
- ID: `awx-api-token`
- Secret: AWX API token. Never commit the token to Git.

Edit the Jenkinsfile environment values:
```groovy
AWX_URL = 'http://192.168.56.6:30474'
AWX_VM_JOB_TEMPLATE_ID = 'THE_NEW_VM_TEMPLATE_ID'
```
The Jenkinsfile expects the `awx-api-token` credential and uses the AWX URL above based on the existing lab setup.

## Deployment URLs

With the example target VM1:
- App: `http://192.168.56.5:8000`
- Health: `http://192.168.56.5:8000/health`
- Status API: `http://192.168.56.5:8000/api/status`

If UFW is enabled, permit access only from the trusted lab subnet:
```bash
sudo ufw allow from 192.168.56.0/24 to any port 8000 proto tcp
sudo ufw status
```
Do not expose port 8000 to the public internet without appropriate controls.

## Verify on the target VM

```bash
sudo systemctl status flask-vm-app
sudo journalctl -u flask-vm-app -n 100 --no-pager
curl -i http://127.0.0.1:8000/health
```

## Manual AWX test

Before Jenkins integration, launch the AWX template manually with a real 40-character commit SHA from the configured repository:

```json
{
  "requested_source_commit": "PUT_REAL_40_CHARACTER_COMMIT_SHA_HERE",
  "requested_app_version": "manual-test",
  "requested_app_environment": "production",
  "requested_app_port": 8000
}
```

## Rollback

Launch the same AWX template with a previous full commit SHA. Ansible checks out that exact revision and restarts the systemd service.

## Troubleshooting

- **SSH failure:** verify target IP, SSH access, AWX Machine credential, and sudo/become.
- **Git failure:** verify `source_repo`, commit SHA, and target VM connectivity to GitHub.
- **APT failure:** check target VM time sync and `sudo apt-get update`.
- **Health check failure:** inspect `sudo journalctl -u flask-vm-app -n 150 --no-pager` and `sudo ss -lntp | grep 8000`.
- **Jenkins cannot launch AWX:** verify AWX URL, new template ID, token permissions, and Prompt on Launch → Variables.

This is intentionally isolated from the existing Kubernetes pipeline: it uses a separate Jenkins job, AWX Project, Inventory, and Job Template.
