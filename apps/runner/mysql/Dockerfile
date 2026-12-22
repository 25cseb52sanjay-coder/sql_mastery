FROM mysql:8.4

COPY my.cnf /etc/mysql/conf.d/sandbox.cnf
RUN chmod 644 /etc/mysql/conf.d/sandbox.cnf

# Ensure the container runs as the unprivileged mysql user
USER mysql
