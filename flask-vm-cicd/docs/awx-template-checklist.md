# AWX VM Job Template checklist

- Project: `Flask-VM-CICD`, synced from the VM CI/CD Git repository
- Inventory: `Flask-VM-Inventory`
- Inventory host group: `vm_app`
- Host: `vm-app`, with target VM IP and SSH user
- Machine credential: SSH access to the target VM; privilege escalation enabled
- Job Template: `flask-vm-deploy`
- Job Type: Run
- Playbook: `ansible/deploy_vm.yaml`
- Execution Environment: `AWX EE (latest)` or a compatible Ansible EE
- Prompt on Launch: enable Variables
- Record the new Job Template ID; do not reuse the Kubernetes template ID
