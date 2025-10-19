# SSL Configuration

Para habilitar HTTPS em produção:

## 1. Obter Certificados SSL

### Opção 1: Let's Encrypt (Recomendado)
```bash
# Instalar certbot
sudo apt install certbot python3-certbot-nginx

# Obter certificado
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Copiar certificados
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ./cert.pem
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ./key.pem
```

### Opção 2: Certificados Próprios (Desenvolvimento)
```bash
# Gerar certificado self-signed
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes
```

## 2. Configurar Nginx

1. Coloque os certificados neste diretório:
   - `cert.pem` (certificado)
   - `key.pem` (chave privada)

2. Descomente a configuração HTTPS no arquivo `docker/nginx/conf.d/default.conf`

3. Atualize as variáveis no `.env.production`:
   ```
   SECURE_SSL_REDIRECT=True
   SESSION_COOKIE_SECURE=True
   CSRF_COOKIE_SECURE=True
   ```

## 3. Renovação Automática (Let's Encrypt)

Adicione ao crontab:
```bash
0 12 * * * /usr/bin/certbot renew --quiet
```

## Estrutura de Arquivos
```
docker/nginx/ssl/
├── README.md (este arquivo)
├── cert.pem (certificado SSL)
└── key.pem (chave privada)
```

⚠️ **IMPORTANTE**: Nunca commit certificados SSL no repositório!