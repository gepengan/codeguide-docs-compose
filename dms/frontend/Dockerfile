# Multi-stage Dockerfile for Laravel Frontend with Filament v3
FROM debian:bookworm-slim as base

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC
ENV APACHE_RUN_USER=www-data
ENV APACHE_RUN_GROUP=www-data
ENV APACHE_LOG_DIR=/var/log/apache2

# Install system dependencies
RUN apt-get update && apt-get install -y \
    apache2 \
    libapache2-mod-php8.2 \
    php8.2 \
    php8.2-cli \
    php8.2-fpm \
    php8.2-pdo \
    php8.2-pgsql \
    php8.2-redis \
    php8.2-xml \
    php8.2-dom \
    php8.2-mbstring \
    php8.2-tokenizer \
    php8.2-bcmath \
    php8.2-curl \
    php8.2-zip \
    php8.2-gd \
    php8.2-intl \
    curl \
    wget \
    gnupg \
    ca-certificates \
    lsb-release \
    unzip \
    git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js 18.x
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Composer
RUN curl -sS https://getcomposer.org/installer | php -- --install-dir=/usr/local/bin --filename=composer

# Configure Apache
RUN a2enmod rewrite \
    && a2enmod headers \
    && a2enmod proxy \
    && a2enmod proxy_http \
    && a2enmod proxy_fcgi \
    && a2dissite 000-default.conf

# Create Apache configuration for Laravel
COPY <<EOF /etc/apache2/sites-available/laravel.conf
<VirtualHost *:8000>
    ServerName localhost
    DocumentRoot /var/www/html/public

    <Directory /var/www/html/public>
        Options -Indexes +FollowSymLinks
        AllowOverride All
        Require all granted
    </Directory>

    ErrorLog \${APACHE_LOG_DIR}/error.log
    CustomLog \${APACHE_LOG_DIR}/access.log combined

    # Proxy API requests to backend service
    ProxyPreserveHost On
    ProxyPass /api/ http://backend:8000/
    ProxyPassReverse /api/ http://backend:8000/
</VirtualHost>
EOF

# Enable Laravel site
RUN a2ensite laravel.conf

# Set working directory
WORKDIR /var/www/html

# Create www-data user home directory for Composer cache
RUN mkdir -p /var/www/.composer && chown -R www-data:www-data /var/www/.composer

# Set proper permissions
RUN chown -R www-data:www-data /var/www/html

# Switch to www-data user
USER www-data

# Copy Laravel application files (placeholder structure will be created later)
COPY --chown=www-data:www-data . /var/www/html

# Install Composer dependencies (when composer.json exists)
# RUN composer install --no-interaction --prefer-dist --optimize-autoloader

# Install Node.js dependencies (when package.json exists)
# RUN npm install
# RUN npm run build

# Set permissions for Laravel storage and cache
# RUN chmod -R 775 storage bootstrap/cache

# Expose port
EXPOSE 8000

# Start Apache in foreground
CMD ["apache2-foreground"]