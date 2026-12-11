FROM oven/bun:1-alpine
WORKDIR /app
COPY server.ts ./
COPY dist ./dist
ENV PORT=8080
EXPOSE 8080
CMD ["bun", "server.ts"]
