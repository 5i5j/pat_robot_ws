#!/bin/bash
# 1. 赋予 I2C 权限
sudo chmod 666 /dev/i2c-7
# 2. 启动容器
docker compose -f docker/docker-compose.yml up -d