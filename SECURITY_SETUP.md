# Security Setup Guide - Running Docker as Non-Root User

This guide explains how to securely set up and run The Chara RAG Project on Digital Ocean using a non-root user instead of logging in as root.

## Table of Contents

1. [Why Non-Root?](#why-non-root)
2. [Initial Setup (One-Time)](#initial-setup-one-time)
3. [Deployment as Non-Root User](#deployment-as-non-root-user)
4. [File Permissions](#file-permissions)
5. [Security Best Practices](#security-best-practices)
6. [Troubleshooting](#troubleshooting)

## Why Non-Root?

Running as root on your droplet is dangerous because:

- **Unlimited Access**: Any compromised process has full system access
- **Accidental Damage**: Easy to accidentally delete/modify system files
- **Security Principle**: Least privilege - only grant minimum necessary permissions
- **Compliance**: Many security standards require non-root operations

Our Docker container already runs as `appuser` (non-root) inside the container, but you should also use a non-root user on the droplet itself.

## Initial Setup (One-Time)

### Step 1: Create a Non-Root User on Your Droplet

SSH into your droplet as root (last time!):

```bash
ssh root@your_droplet_ip
```

Create a new user (replace `deploy` with your preferred username):

```bash
# Create new user with home directory
adduser deploy

# You'll be prompted to set a password and optionally add user details
# Choose a strong password!
```

### Step 2: Grant Sudo Privileges

Add the user to the sudo group for administrative tasks:

```bash
# Add user to sudo group
usermod -aG sudo deploy

# Verify sudo access
sudo -l -U deploy
```

### Step 3: Add Docker Group Permissions

Allow the user to run Docker without sudo:

```bash
# Add user to docker group (if docker is already installed)
usermod -aG docker deploy

# If docker isn't installed yet, install it first:
# Follow the Docker installation steps from DEPLOYMENT.md
# Then add the user to the docker group
```

### Step 4: Set Up SSH Key Authentication (Recommended)

**Option A: Copy root's authorized keys** (if you're already using SSH keys as root):

```bash
# Create .ssh directory for new user
mkdir -p /home/deploy/.ssh

# Copy authorized keys from root
cp /root/.ssh/authorized_keys /home/deploy/.ssh/authorized_keys

# Set proper ownership and permissions
chown -R deploy:deploy /home/deploy/.ssh
chmod 700 /home/deploy/.ssh
chmod 600 /home/deploy/.ssh/authorized_keys
```

**Option B: Add a new SSH key** (from your local machine):

On your local machine:

```bash
# Generate SSH key if you don't have one
ssh-keygen -t ed25519 -C "your_email@example.com"

# Copy your public key to the droplet
ssh-copy-id deploy@your_droplet_ip

# Or manually: copy the contents of ~/.ssh/id_ed25519.pub
cat ~/.ssh/id_ed25519.pub
# Then paste it into /home/deploy/.ssh/authorized_keys on the droplet
```

### Step 5: Test New User Access

**IMPORTANT**: Before disabling root login, test that you can access the droplet as the new user!

Open a NEW terminal window (keep the root session open):

```bash
# Test SSH access as new user
ssh deploy@your_droplet_ip

# Test sudo access (should prompt for password)
sudo whoami
# Should output: root

# Test docker access (if docker is installed)
docker ps
# Should work without sudo

# If everything works, you can proceed
exit
```

### Step 6: Disable Root SSH Login (Optional but Recommended)

Once you've verified the new user works:

```bash
# Edit SSH configuration
sudo nano /etc/ssh/sshd_config

# Find and change these lines:
PermitRootLogin no
PasswordAuthentication no  # Force SSH key authentication only
PubkeyAuthentication yes

# Save and exit (Ctrl+X, Y, Enter)

# Restart SSH service
sudo systemctl restart sshd
```

**WARNING**: Make sure you can SSH as the non-root user BEFORE doing this, or you'll lock yourself out!

### Step 7: Install Docker (If Not Already Installed)

As your new user:

```bash
# Update package index
sudo apt update

# Install prerequisites
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common

# Add Docker GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add your user to docker group (if not already done)
sudo usermod -aG docker $USER

# Apply group changes (logout/login or use newgrp)
newgrp docker

# Verify installation
docker --version
docker compose version
docker ps
```

## Deployment as Non-Root User

### Step 1: Create Application Directory

```bash
# Create directory in user's home or /opt
sudo mkdir -p /opt/chara-rag-project

# Set ownership to your user
sudo chown -R $USER:$USER /opt/chara-rag-project

# Navigate to directory
cd /opt/chara-rag-project
```

### Step 2: Deploy Application Files

**Option A: Using Git**

```bash
# Clone repository
git clone https://github.com/larsgson/chara-project.git .

# Or if using SSH keys with GitHub
git clone git@github.com:larsgson/chara-project.git .
```

**Option B: Using rsync from local machine**

From your local machine:

```bash
# Sync files to droplet (replace 'deploy' with your username)
rsync -avz --exclude '.git' \
           --exclude '__pycache__' \
           --exclude 'chara_vector_db' \
           --exclude 'venv' \
           /home/lgunnars/dev/bw/chara-project/ \
           deploy@your_droplet_ip:/opt/chara-rag-project/

# Verify files transferred
ssh deploy@your_droplet_ip "ls -la /opt/chara-rag-project"
```

### Step 3: Set Up Python Environment (for setup_rag.py)

```bash
cd /opt/chara-rag-project

# Install Python and pip if needed
sudo apt install -y python3 python3-pip python3-venv

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

```bash
# Create .env file
cat > .env <<EOF
PORT=8000
HOST=0.0.0.0
OPENAI_API_KEY=your-openai-api-key-here
EOF

# Secure the .env file (only you can read/write)
chmod 600 .env

# Verify permissions
ls -la .env
# Should show: -rw------- 1 deploy deploy
```

### Step 5: Build Vector Database

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run setup script to build vector database
python setup_rag.py

# Verify database was created
ls -la chara_vector_db/
```

### Step 6: Deploy with Docker

```bash
# Build and start containers (no sudo needed!)
docker compose up -d --build

# Verify containers are running
docker compose ps

# Check logs
docker compose logs

# Test health endpoint
curl http://localhost:8000/health
```

### Step 7: Verify Everything Works

```bash
# Check container status
docker compose ps

# View logs in real-time
docker compose logs -f

# Check resource usage
docker stats

# Test from outside (from your local machine)
curl http://your_droplet_ip:8000/health
```

## File Permissions

### Proper Ownership

All files should be owned by your non-root user:

```bash
# Check current ownership
ls -la /opt/chara-rag-project

# Fix ownership if needed
sudo chown -R $USER:$USER /opt/chara-rag-project

# Verify
stat /opt/chara-rag-project
```

### Recommended Permissions

```bash
cd /opt/chara-rag-project

# Sensitive files (only you can read)
chmod 600 .env

# Scripts (you can read/execute)
chmod 755 *.sh

# Python files (you can read/write)
chmod 644 *.py

# Directories (you can access)
chmod 755 chara_vector_db data logs

# Docker files (readable by docker group)
chmod 644 Dockerfile docker-compose.yml
```

### Docker Socket Permissions

The Docker socket should be accessible to the docker group:

```bash
# Check docker socket permissions
ls -la /var/run/docker.sock
# Should show: srw-rw---- 1 root docker

# If not, fix it
sudo chmod 660 /var/run/docker.sock
sudo chown root:docker /var/run/docker.sock
```

## Security Best Practices

### 1. Keep System Updated

```bash
# Update regularly
sudo apt update
sudo apt upgrade -y

# Enable automatic security updates (optional)
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

### 2. Configure Firewall

```bash
# Install and configure UFW
sudo apt install -y ufw

# Allow SSH (IMPORTANT: Do this first!)
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow your application port
sudo ufw allow 8000/tcp

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status
```

### 3. Secure Environment Variables

```bash
# Never commit .env to git
echo ".env" >> .gitignore

# Always set restrictive permissions
chmod 600 .env

# Use secrets management for production (optional)
# Consider Docker secrets or HashiCorp Vault
```

### 4. Regular Backups

```bash
# Create backup script
cat > ~/backup_chara.sh <<'EOF'
#!/bin/bash
BACKUP_DIR="/home/$USER/backups"
DATE=$(date +%Y%m%d_%H%M%S)
APP_DIR="/opt/chara-rag-project"

mkdir -p $BACKUP_DIR

# Backup vector database
tar -czf $BACKUP_DIR/chara_db_$DATE.tar.gz \
    -C $APP_DIR chara_vector_db/

# Backup environment variables (encrypted)
gpg -c $APP_DIR/.env -o $BACKUP_DIR/env_$DATE.env.gpg

# Keep only last 7 days of backups
find $BACKUP_DIR -type f -mtime +7 -delete

echo "Backup completed: $DATE"
EOF

# Make executable
chmod 755 ~/backup_chara.sh

# Add to crontab (daily at 2 AM)
crontab -e
# Add line: 0 2 * * * /home/deploy/backup_chara.sh
```

### 5. Monitor Logs

```bash
# View application logs
docker compose logs -f

# View system logs
sudo journalctl -f

# View Docker daemon logs
sudo journalctl -u docker -f

# Check for suspicious SSH attempts
sudo grep "Failed password" /var/log/auth.log
```

### 6. Limit Resource Usage

The docker-compose.yml already includes resource limits:

```yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 4G
    reservations:
      memory: 1G
```

This prevents a compromised container from consuming all system resources.

### 7. Network Security

```bash
# Optionally, bind Docker to localhost only and use Nginx reverse proxy
# Edit .env file:
HOST=127.0.0.1  # Instead of 0.0.0.0

# Then set up Nginx as reverse proxy
# See DEPLOYMENT.md for Nginx configuration
```

### 8. Regular Security Audits

```bash
# Check for security updates
sudo apt list --upgradable

# Check Docker security
docker scan chara-rag-app:latest

# List all Docker containers
docker ps -a

# List all Docker images
docker images

# Remove unused containers/images
docker system prune -a
```

## Troubleshooting

### Permission Denied When Running Docker

**Problem**: `Got permission denied while trying to connect to the Docker daemon socket`

**Solution**:

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Logout and login again, or use:
newgrp docker

# Verify
docker ps
```

### Cannot Write to Volume

**Problem**: Container can't write to mounted volumes

**Solution**:

```bash
# Check ownership of mounted directories
ls -la chara_vector_db/

# Fix ownership (UID 1000 matches appuser in container)
sudo chown -R 1000:1000 chara_vector_db/

# Or match your user
sudo chown -R $USER:$USER chara_vector_db/
```

### Port 8000 Already in Use

**Problem**: `Port is already allocated`

**Solution**:

```bash
# Find what's using the port
sudo lsof -i :8000

# Kill the process
sudo kill -9 <PID>

# Or change PORT in .env file
echo "PORT=8001" >> .env
docker compose up -d
```

### Locked Out After Disabling Root Login

**Prevention**: Always test non-root access BEFORE disabling root login!

**Recovery** (requires console access via Digital Ocean dashboard):

1. Log into Digital Ocean dashboard
2. Access droplet console
3. Re-enable root login or fix user SSH access

### Docker Compose Command Not Found

**Problem**: `docker-compose: command not found`

**Solution**:

```bash
# Modern Docker includes compose as plugin
# Use: docker compose (not docker-compose)

# Or install standalone docker-compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### Environment Variables Not Loading

**Problem**: Container doesn't see environment variables

**Solution**:

```bash
# Verify .env file exists and is readable
cat .env

# Restart containers
docker compose down
docker compose up -d

# Check environment inside container
docker compose exec web env | grep OPENAI
```

## Summary Checklist

Use this checklist when setting up a new droplet:

- [ ] Create non-root user (`adduser deploy`)
- [ ] Add user to sudo group (`usermod -aG sudo deploy`)
- [ ] Set up SSH key authentication
- [ ] Test SSH access as non-root user
- [ ] Install Docker
- [ ] Add user to docker group (`usermod -aG docker deploy`)
- [ ] Test Docker access without sudo
- [ ] Disable root SSH login (optional)
- [ ] Configure firewall (UFW)
- [ ] Create application directory with proper ownership
- [ ] Deploy application files
- [ ] Create and secure .env file (chmod 600)
- [ ] Build vector database
- [ ] Deploy with Docker Compose
- [ ] Verify application is running
- [ ] Set up automated backups
- [ ] Configure monitoring

## Quick Reference Commands

```bash
# SSH as non-root user
ssh deploy@your_droplet_ip

# Deploy application
cd /opt/chara-rag-project
docker compose up -d --build

# View logs
docker compose logs -f

# Restart application
docker compose restart

# Update application
git pull origin main
docker compose up -d --build

# Check permissions
ls -la /opt/chara-rag-project

# Fix ownership
sudo chown -R $USER:$USER /opt/chara-rag-project

# Backup database
tar -czf chara_db_backup.tar.gz chara_vector_db/

# Check firewall
sudo ufw status

# Check resource usage
docker stats
htop
```

## Additional Resources

- [Docker Security Best Practices](https://docs.docker.com/engine/security/)
- [Digital Ocean Security Hardening](https://www.digitalocean.com/community/tutorials/an-introduction-to-securing-your-linux-vps)
- [UFW Essentials](https://www.digitalocean.com/community/tutorials/ufw-essentials-common-firewall-rules-and-commands)
- [SSH Key Authentication](https://www.digitalocean.com/community/tutorials/how-to-set-up-ssh-keys-on-ubuntu-20-04)

## Support

If you encounter issues:

1. Check this guide's troubleshooting section
2. Review Docker logs: `docker compose logs`
3. Check system logs: `sudo journalctl -f`
4. Verify file permissions: `ls -la`
5. Test as root (temporarily) to isolate permission issues

## License

This project is licensed under the MIT License - see the LICENSE file for details.
