# Deployment Guide - The Chara RAG Project

This guide explains how to deploy The Chara RAG Project to Digital Ocean or other cloud platforms using Docker, with maximum local testing capability.

## Strategy: Identical Local and Production Environments

The deployment uses Docker Compose to ensure your local environment matches production exactly, minimizing cloud debugging needs.

## Prerequisites

- Digital Ocean account (or other cloud provider)
- A Digital Ocean Droplet (Ubuntu 22.04 or later recommended)
- SSH access to your droplet
- Domain name (optional, but recommended)
- OpenAI API key (optional, for enhanced answers)

## Local Testing (Before Deployment)

### 1. Test the complete setup locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set up the RAG system (scrape content and build vector database)
python setup_rag.py

# Test the web interface
python start_web.py

# Access at http://localhost:8000
```

### 2. Test with Docker Compose locally

```bash
# Build and run
docker-compose up --build

# Access at http://localhost:8000
```

### 3. Test production port configuration

```bash
# Create .env file for port 80 (production-like)
echo "PORT=80" > .env
echo "HOST=0.0.0.0" >> .env

# Run with elevated privileges (port 80)
sudo docker-compose up --build

# Access at http://localhost
```

If everything works locally on port 80, it will work on Digital Ocean.

## Digital Ocean Deployment

### Step 1: Create a Droplet

1. Log into Digital Ocean
2. Create a new Droplet:
   - **OS**: Ubuntu 22.04 LTS
   - **Plan**: Basic ($12-24/month recommended for RAG workloads)
   - **Region**: Choose closest to your users
   - **Authentication**: SSH key (recommended)
   - **Note**: RAG systems need more resources than simple web apps due to vector database and embeddings

### Step 2: Install Docker on Droplet

SSH into your droplet:

```bash
ssh root@your_droplet_ip
```

Install Docker and Docker Compose:

```bash
# Update package index
apt update

# Install prerequisites
apt install -y apt-transport-https ca-certificates curl software-properties-common

# Add Docker GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Verify installation
docker --version
docker compose version
```

### Step 3: Deploy Application

```bash
# Create application directory
mkdir -p /opt/chara-rag-project
cd /opt/chara-rag-project

# Clone your repository (or use scp/rsync to copy files)
# Option A: Using git
git clone https://github.com/yourusername/chara-project.git .

# Option B: Using rsync from local machine (run from your local machine)
# rsync -avz --exclude '.git' --exclude '__pycache__' --exclude 'chara_vector_db' /home/lgunnars/dev/bw/chara-project/ root@your_droplet_ip:/opt/chara-rag-project/
```

### Step 4: Configure for Production

```bash
# Create .env file for production
cat > .env <<EOF
PORT=8000
HOST=0.0.0.0
OPENAI_API_KEY=your-openai-api-key-here
EOF

# Set proper permissions
chmod 600 .env

# Run the setup script to build the vector database
python setup_rag.py

# Build and start the application
docker compose up -d --build

# Verify it's running
docker compose ps
docker compose logs
```

### Step 5: Verify Deployment

```bash
# Check if container is running
docker compose ps

# View logs
docker compose logs -f

# Test locally on droplet
curl http://localhost:8000/health

# Test from your machine
curl http://your_droplet_ip:8000/health
```

## Updates and Redeployment

When you make changes locally and test them:

```bash
# On your local machine: Test thoroughly
docker-compose up --build

# Once verified, push to git or sync files
git push origin main

# On Digital Ocean droplet
cd /opt/chara-rag-project
git pull origin main  # or rsync from local

# Rebuild and restart
docker compose up -d --build

# Verify
docker compose logs -f
```

### Updating Content Only

To refresh The Chara Project content without redeploying:

```bash
cd /opt/chara-rag-project
python update_content.py
docker compose restart
```

## Useful Commands on Digital Ocean

### View logs
```bash
docker compose logs -f web
```

### Restart application
```bash
docker compose restart
```

### Stop application
```bash
docker compose down
```

### Rebuild and restart
```bash
docker compose up -d --build
```

### View resource usage
```bash
docker stats
```

### Clean up old images
```bash
docker system prune -a
```

### Check database size
```bash
du -sh chara_vector_db/
```

## Firewall Configuration

Configure UFW firewall on Digital Ocean:

```bash
# Allow SSH (important!)
ufw allow 22/tcp

# Allow HTTP
ufw allow 80/tcp

# Allow HTTPS (for future SSL setup)
ufw allow 443/tcp

# Allow custom port if not using reverse proxy
ufw allow 8000/tcp

# Enable firewall
ufw enable

# Check status
ufw status
```

## Optional: Set Up Domain Name

### Configure DNS
1. Add an A record pointing to your droplet IP
   - Host: `@` (or subdomain like `rag`)
   - Value: `your_droplet_ip`

### Set Up Reverse Proxy with Nginx (Recommended)

For production with SSL/HTTPS, add Nginx reverse proxy:

```bash
# Install nginx
apt install -y nginx

# Create nginx config
cat > /etc/nginx/sites-available/chara-rag <<'EOF'
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    # Increase timeouts for RAG queries
    proxy_connect_timeout 300;
    proxy_send_timeout 300;
    proxy_read_timeout 300;
    send_timeout 300;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support (if needed in future)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
EOF

# Enable site
ln -s /etc/nginx/sites-available/chara-rag /etc/nginx/sites-enabled/
rm /etc/nginx/sites-enabled/default

# Test and reload
nginx -t
systemctl reload nginx

# Update .env to bind to localhost only (behind nginx)
echo "PORT=8000" > /opt/chara-rag-project/.env
echo "HOST=127.0.0.1" >> /opt/chara-rag-project/.env
echo "OPENAI_API_KEY=your-key-here" >> /opt/chara-rag-project/.env
cd /opt/chara-rag-project
docker compose up -d
```

### Add SSL with Let's Encrypt

```bash
# Install certbot
apt install -y certbot python3-certbot-nginx

# Get certificate
certbot --nginx -d your-domain.com -d www.your-domain.com

# Auto-renewal is configured automatically
# Test renewal
certbot renew --dry-run
```

## Environment Variables

The application supports the following environment variables:

- `PORT`: Port to run the web server on (default: 8000)
- `HOST`: Host to bind to (default: 127.0.0.1, use 0.0.0.0 for cloud)
- `OPENAI_API_KEY`: OpenAI API key for GPT-3.5 (optional)

Example `.env` file:

```bash
PORT=8000
HOST=0.0.0.0
OPENAI_API_KEY=sk-...your-key-here...
```

## Monitoring and Maintenance

### Set up automatic restarts
The `restart: unless-stopped` policy in docker-compose.yml ensures the container restarts automatically after:
- Container crashes
- Droplet reboots
- Docker daemon restarts

### Monitor logs
```bash
# Follow logs
docker compose logs -f

# Last 100 lines
docker compose logs --tail=100

# Search logs for errors
docker compose logs | grep ERROR
```

### Health checks
The application includes built-in health checks. Monitor with:
```bash
# Check container health
docker inspect chara-rag-app | grep -A 10 Health

# Test health endpoint
curl http://localhost:8000/health

# Test status endpoint
curl http://localhost:8000/status
```

### Monitor resource usage
```bash
# Real-time stats
docker stats

# Check disk usage
df -h
du -sh /opt/chara-rag-project/chara_vector_db/

# Check memory
free -h
```

### Database maintenance
```bash
# Backup vector database
cd /opt/chara-rag-project
tar -czf chara_vector_db_backup_$(date +%Y%m%d).tar.gz chara_vector_db/

# Restore from backup
tar -xzf chara_vector_db_backup_YYYYMMDD.tar.gz
```

## Troubleshooting

### Container won't start
```bash
# Check logs
docker compose logs

# Rebuild from scratch
docker compose down
docker compose up --build
```

### Port already in use
```bash
# Find what's using the port
lsof -i :8000

# Kill the process or change PORT in .env
```

### Can't connect from browser
```bash
# Check firewall
ufw status

# Check container is running
docker compose ps

# Check nginx (if using)
systemctl status nginx
nginx -t

# Check if port is open
netstat -tlnp | grep 8000
```

### High memory usage
```bash
# Check stats
docker stats

# The vector database loads embeddings into memory
# Consider upgrading droplet if needed
# Or optimize n_results in queries
```

### OpenAI API errors
```bash
# Check if API key is set
docker compose exec web env | grep OPENAI

# Test API key manually
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# The app works without OpenAI (uses templates)
```

### Vector database corruption
```bash
# Rebuild the database
cd /opt/chara-rag-project
rm -rf chara_vector_db/
python setup_rag.py
docker compose restart
```

## Performance Optimization

### For better performance:

1. **Use SSD storage** for the vector database
2. **Increase droplet memory** (4GB+ recommended)
3. **Enable Docker resource limits** in docker-compose.yml
4. **Cache embeddings** (already implemented)
5. **Use Redis** for session caching (future enhancement)

### Docker resource limits (optional)

Add to docker-compose.yml under the `web` service:

```yaml
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          memory: 2G
```

## Best Practices

1. **Always test locally first** with the same Docker Compose setup
2. **Use version control** (git) to track all changes
3. **Test with production port** (80) locally before deploying
4. **Keep backups** of your .env, content, and vector database
5. **Monitor logs** regularly after deployment
6. **Update dependencies** periodically for security
7. **Set up monitoring alerts** (optional: using Digital Ocean monitoring)
8. **Document custom configurations** in this file

## Cost Optimization

- **Basic Droplet ($12-24/month)** is recommended for RAG workloads
- **4GB RAM minimum** for comfortable operation with embeddings
- **Enable monitoring** in Digital Ocean dashboard (free)
- **Set up billing alerts** to avoid surprises
- **Use floating IPs** if you need to migrate droplets without DNS changes
- **Consider managed databases** for scaling (future)

## Alternative Deployment Platforms

This application can also be deployed to:

### Railway
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

### Render
- Connect your GitHub repository
- Set environment variables in dashboard
- Deploy automatically on push

### AWS, Google Cloud, Azure
- Use the Dockerfile for container deployment
- Configure environment variables in the platform
- Set up load balancing if needed

## Security Recommendations

1. **Use environment variables** for sensitive data
2. **Enable firewall** (UFW on Ubuntu)
3. **Keep Docker updated** regularly
4. **Use SSL/TLS** (Let's Encrypt)
5. **Restrict SSH access** (key-based only)
6. **Regular backups** of data and configurations
7. **Monitor logs** for suspicious activity
8. **Rate limiting** (can be added with Nginx)

## Next Steps

1. Test thoroughly locally with `docker-compose up`
2. Create Digital Ocean droplet
3. Deploy using the steps above
4. Set up domain and SSL (optional but recommended)
5. Configure monitoring and backups
6. Test the RAG system with various queries
7. Monitor performance and optimize as needed
8. Document any custom configurations in this file

## Support

For issues and questions:
- Check the logs: `docker compose logs -f`
- Review the troubleshooting section above
- Check the main README.md for usage information
- Review The Chara Project documentation

## License

This project is licensed under the MIT License - see the LICENSE file for details.